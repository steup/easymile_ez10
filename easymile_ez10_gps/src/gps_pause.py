#!/usr/bin/env python3 
import rospy
from sensor_msgs.msg import NavSatFix
from std_srvs.srv import SetBool, SetBoolResponse

class GpsPause:
    def __init__(self):
        self.pause_enabled = False

        self.pub_front = rospy.Publisher("/vehicle_1/gps_front/fix", NavSatFix, queue_size=10)
        self.sub_front = rospy.Subscriber("/vehicle_1/gps_front/fix_source", NavSatFix, self.gps_front_callback)
        
        self.pub_rear = rospy.Publisher("/vehicle_1/gps_rear/fix", NavSatFix, queue_size=10)
        self.sub_rear = rospy.Subscriber("/vehicle_1/gps_rear/fix_source", NavSatFix, self.gps_rear_callback)

        self.srv = rospy.Service("~enable", SetBool, self.toggle_service)
        rospy.loginfo("GPS Pause Script initialized. Enabled = True")

    def toggle_service(self, req):
        self.pause_enabled = req.data
        rospy.loginfo("GPS Pause Script set to: {}".format(self.pause_enabled))
        return SetBoolResponse(success=True, message="GPS Pause Script now {}".format(self.pause_enabled))

    def gps_front_callback(self, msg):
        if not self.pause_enabled:
            self.pub_front.publish(msg)
    
    def gps_rear_callback(self, msg):
        if not self.pause_enabled:
            self.pub_rear.publish(msg)        

if __name__ == "__main__":
    rospy.init_node("gps_pause")
    GpsPause()
    rospy.spin()
