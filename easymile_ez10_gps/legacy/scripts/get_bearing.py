#!/usr/bin/env python3


import rospy
from sensor_msgs.msg import NavSatFix
from sensor_msgs.msg import Imu
from geometry_msgs.msg import QuaternionStamped
from geographiclib.geodesic import Geodesic
from datetime import datetime
import time
import math
import numpy as np


lat_front = 52.1460705
lon_front = 11.6615811
alt_front = 94.392
lat_rear = 52.1460866
lon_rear = 11.6615495
alt_rear = 93.998


def gps1_callback(msg):

    global lat_front, lon_front, alt_front
    lat_front = msg.latitude
    lon_front = msg.longitude
    alt_front = msg.altitude
    # print("Latitude1x:", lat_front)
    # print("Longitude1x:", lon_front)
    # print("Altitude1:", alt_front)
    # get_bearing(lat_rear, lat_front, lon_rear, lon_front)


def gps2_callback(msg):

    global lat_rear, lon_rear, alt_rear
    lat_rear = msg.latitude
    lon_rear = msg.longitude
    alt_rear = msg.altitude
    # print("Latitude2:", lat_rear)
    # print("Longitude2:", lon_rear)
    # print("Altitude2:", alt_rear)
    # get_bearing(lat_rear, lat_front, lon_rear, lon_front)


def get_bearing(lat1, lat2, long1, long2):
    brng = Geodesic.WGS84.Inverse(lat1, long1, lat2, long2)["azi1"]
    # if brng<0:
    #   brng = 360 + brng
    brng = (brng + 360) % 360
    # brng += 4.46
    # print("Heading is: ", brng)
    # print("Latitude2:", lat_rear)
    # print("Longitude2:", lon_rear)
    # print("Latitude1:", lat_front)
    # print("Longitude1:", lon_front)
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


print("Receiving from GPS has Started")

# rospy.spin()


if __name__ == "__main__":
    try:
        rospy.init_node("gps_heading", anonymous=True)
        pub = rospy.Publisher("gps/heading", Imu, queue_size=10)
        pub_quat = rospy.Publisher(
            "gps/heading/quaternion", QuaternionStamped, queue_size=10
        )
        rospy.Subscriber("gps/fix", NavSatFix, gps1_callback)
        rospy.Subscriber("gps2/fix", NavSatFix, gps2_callback)
        vehicle_id = rospy.get_param("~vehicle_id", "")
        rate = rospy.Rate(50)
        msg = Imu()
        msg_quat = QuaternionStamped()
        msg.header.frame_id = vehicle_id + "/heading_link"
        msg_quat.header.frame_id = vehicle_id + "/heading_link"
        while not rospy.is_shutdown():
            bearing_angle = get_bearing(lat_rear, lat_front, lon_rear, lon_front)
            print("Heading is: ", bearing_angle)
            # Convert bearing angle to quaternion
            quaternion = bearing_to_quaternion(bearing_angle)
            print("Quaternion:", quaternion)
            msg.header.stamp = rospy.get_rostime()
            msg_quat.header.stamp = rospy.get_rostime()
            msg.orientation.w = -quaternion[0]
            msg.orientation.x = quaternion[1]
            msg.orientation.y = quaternion[2]
            msg.orientation.z = quaternion[3]
            msg.orientation_covariance = [
                0.08,
                0.0,
                0.0,
                0.0,
                0.08,
                0.0,
                0.0,
                0.0,
                0.08,
            ]
            msg_quat.quaternion.w = -quaternion[0]
            msg_quat.quaternion.x = quaternion[1]
            msg_quat.quaternion.y = quaternion[2]
            msg_quat.quaternion.z = quaternion[3]
            pub.publish(msg)
            pub_quat.publish(msg_quat)
            rate.sleep()

    except rospy.ROSInterruptException:
        pass
