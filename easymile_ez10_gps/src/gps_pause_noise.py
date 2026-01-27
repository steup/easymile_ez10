#!/usr/bin/env python3
import rospy
import random
from sensor_msgs.msg import NavSatFix
from std_srvs.srv import SetBool, SetBoolResponse
from std_msgs.msg import Float64

class GpsPause:
    def __init__(self):
        self.pause_enabled = False
        self.noise_enabled = False

        # Noise magnitudes (degrees for lat/lon, meters for altitude)
        self.noise_lat_std = rospy.get_param("~noise_lat_std", 0.0)
        self.noise_lon_std = rospy.get_param("~noise_lon_std", 0.0)
        self.noise_alt_std = rospy.get_param("~noise_alt_std", 0.0)

        # Publishers / Subscribers
        self.pub_front = rospy.Publisher("gps_front/fix", NavSatFix, queue_size=10)
        self.sub_front = rospy.Subscriber("gps_front/fix_source", NavSatFix, self.gps_front_callback)
        
        self.pub_rear = rospy.Publisher("gps_rear/fix", NavSatFix, queue_size=10)
        self.sub_rear = rospy.Subscriber("gps_rear/fix_source", NavSatFix, self.gps_rear_callback)

        # GPS pause toggle
        self.srv_pause = rospy.Service("~pause", SetBool, self.toggle_pause)

        # GPS noise toggle
        self.srv_noise = rospy.Service("~noise", SetBool, self.toggle_noise)

        rospy.loginfo("GPS Pause/Noise Script initialized. Pause = False, Noise = False")

    # --------------------------
    # Service callbacks
    # --------------------------
    def toggle_pause(self, req):
        self.pause_enabled = req.data
        rospy.loginfo("GPS pause set to: {}".format(self.pause_enabled))
        return SetBoolResponse(success=True, message="Pause={}".format(self.pause_enabled))

    def toggle_noise(self, req):
        self.noise_enabled = req.data
        rospy.loginfo("GPS noise set to: {}".format(self.noise_enabled))
        return SetBoolResponse(success=True, message="Noise={}".format(self.noise_enabled))

    # --------------------------
    # GPS callbacks
    # --------------------------
    def apply_noise(self, msg):
        """Return a new NavSatFix message with Gaussian noise applied."""
        noisy = NavSatFix()
        noisy = msg  # copy except for values modified below

        if self.noise_enabled:
            noisy.latitude  += random.gauss(0, self.noise_lat_std)
            noisy.longitude += random.gauss(0, self.noise_lon_std)
            noisy.altitude  += random.gauss(0, self.noise_alt_std)

        return noisy

    def gps_front_callback(self, msg):
        if not self.pause_enabled:
            msg.header.frame_id = msg.header.frame_id[1:]
            self.pub_front.publish(self.apply_noise(msg))

    def gps_rear_callback(self, msg):
        if not self.pause_enabled:
            msg.header.frame_id = msg.header.frame_id[1:]
            self.pub_rear.publish(self.apply_noise(msg))



if __name__ == "__main__":
    rospy.init_node("gps_pause_noise")
    GpsPause()
    rospy.spin()

