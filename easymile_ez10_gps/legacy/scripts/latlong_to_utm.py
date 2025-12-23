import rospy
import utm
import math
import numpy as np
from sensor_msgs.msg import NavSatFix
from geometry_msgs.msg import PoseWithCovarianceStamped
from geographiclib.geodesic import Geodesic

# initial values for utm information and covariances
north_front: float = 0.0
east_front: float = 0.0
zone_front = ""
cov_front = [0] * 9
north_back: float = 0.0
east_back: float = 0.0
zone_back = ""
cov_back = [0] * 9

# initial values for gps lat/long sensor information
gps_now = [0.0, 0.0, 0.0, 0.0]  # lat front, long front, lat back, long back

# gps1 reference point on GA
lat_front = 52.1466345
long_front = 11.6614462

# gps2 reference point on GA
lat_back = 52.1466243
long_back = 11.6614369

# middle reference point (between both ref points on GA)
lat: float = (lat_front + lat_back) / 2
long: float = (long_front + long_back) / 2

# references in utm (on GA)
x_ref = utm.from_latlon(lat, long)


def gps1_callback(msg):

    global north_front, east_front, zone_front, cov_front, gps_now

    gps_now[0] = msg.latitude
    gps_now[1] = msg.longitude
    x = utm.from_latlon(msg.latitude, msg.longitude)

    north_front = x[1]
    east_front = x[0]
    zone_front = str(x[2]) + x[3]
    cov_front = msg.position_covariance


def gps2_callback(msg):

    global north_back, east_back, zone_back, cov_back, gps_now

    gps_now[2] = msg.latitude
    gps_now[3] = msg.longitude
    y = utm.from_latlon(msg.latitude, msg.longitude)

    north_back = y[1]
    east_back = y[0]
    zone_back = str(y[2]) + y[3]
    cov_back = msg.position_covariance


def get_bearing(lat1, lat2, long1, long2):
    brng = Geodesic.WGS84.Inverse(lat1, long1, lat2, long2)["azi1"]
    brng = (brng + 360) % 360
    return brng


def bearing_to_quaternion(bearing_angle):
    # Convert bearing angle to radians
    bearing_rad = math.radians(bearing_angle)

    bearing_rad -= math.pi / 2

    # Calculate quaternion components
    w = math.cos(bearing_rad / 2)
    x = 0
    y = 0
    z = math.sin(bearing_rad / 2)

    return np.array([w, x, y, z])


print("Lat/Long to UTM Conversion has started!")

if __name__ == "__main__":
    try:
        rospy.init_node("latlong_to_utm_node", anonymous=True)

        pub = rospy.Publisher("out", PoseWithCovarianceStamped, queue_size=10)
        pub1 = rospy.Publisher("out_debug1", PoseWithCovarianceStamped, queue_size=10)
        pub2 = rospy.Publisher("out_debug2", PoseWithCovarianceStamped, queue_size=10)

        sub1 = rospy.Subscriber("in1", NavSatFix, gps1_callback)
        sub2 = rospy.Subscriber("in2", NavSatFix, gps2_callback)

        rate = rospy.Rate(10)

        while not rospy.is_shutdown():

            msg = PoseWithCovarianceStamped()
            utm1 = PoseWithCovarianceStamped()
            utm2 = PoseWithCovarianceStamped()

            msg.header.frame_id = utm1.header.frame_id = utm2.header.frame_id = (
                "vehicle_1/map"
            )

            # calculate difference to reference point in m (local frame "map")
            utm1_x = east_front - x_ref[0]
            utm1_y = north_front - x_ref[1]

            # DEBUG: Provide pose of "utm1" in separate message
            utm1.pose.pose.position.x = utm1_x
            utm1.pose.pose.position.y = utm1_y

            # calculate difference to reference point in m (local frame "map")
            utm2_x = east_back - x_ref[0]
            utm2_y = north_back - x_ref[1]

            # DEBUG: Provide pose of "utm1" in separate message
            utm2.pose.pose.position.x = utm2_x
            utm2.pose.pose.position.y = utm2_y

            # calculate position between "local utm" points from both antennas
            msg.pose.pose.position.x = (utm1_x + utm2_x) / 2
            msg.pose.pose.position.y = (utm1_y + utm2_y) / 2

            # calculate bearing and quaternion orientation from both lat/long messages
            bearing_angle = get_bearing(
                gps_now[2], gps_now[0], gps_now[3], gps_now[1]
            )  # lat_back, lat_front, long_rear, long_front
            quaternion = bearing_to_quaternion(bearing_angle)

            # copy quaternion orientation to message
            msg.pose.pose.orientation.w = -quaternion[0]
            msg.pose.pose.orientation.x = quaternion[1]
            msg.pose.pose.orientation.y = quaternion[2]
            msg.pose.pose.orientation.z = quaternion[3]

            # copy covariances for position to the correct fields in the different message type
            msg.pose.covariance[0] = cov_front[0]
            msg.pose.covariance[7] = cov_front[4]
            msg.pose.covariance[14] = cov_front[8]
            utm1.pose.covariance = utm2.pose.covariance = msg.pose.covariance
            # add covariances for orientation to fields in the new message type
            msg.pose.covariance[21] = 0.04
            msg.pose.covariance[28] = 0.04
            msg.pose.covariance[35] = 0.04

            # Add ROS Time to header stamp
            msg.header.stamp = utm1.header.stamp = utm2.header.stamp = (
                rospy.get_rostime()
            )

            # calculate length of vector between the antennas: if too long, second antenna produced garbage
            length = math.sqrt((utm1_x - utm2_x) ** 2 + (utm1_y - utm2_y) ** 2)

            # only publish, when calculated length does not exceed real length between antennas (~1.3m +- 0.2m tolerance)
            if length > 1.5 or length < 1.1:
                rospy.logerr_throttle_identical(
                    1.0,
                    "latlong_to_utm: Length between both antenna points exceeded limit, one antenna may be off! No message was published!",
                )
            else:
                pub.publish(msg)

            # Publish DEBUG messages with poses of utm front and back
            pub1.publish(utm1)
            pub2.publish(utm2)

            rate.sleep()

    except rospy.ROSInterruptException:
        pass
