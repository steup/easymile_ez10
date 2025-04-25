#!/usr/bin/python3

import rospy
from nav_msgs.msg import Odometry

vehicle_id = None


def fix_odom(msg):
    msg.header.frame_id = vehicle_id + "/odom"
    msg.child_frame_id = vehicle_id + "/base_footprint"
    pub.publish(msg)


rospy.init_node("odom_fixer")

vehicle_id = rospy.get_param("vehicle_id", "vehicle_1")

pub = rospy.Publisher("odom", Odometry, queue_size=1)
sub = rospy.Subscriber("odom_temp", Odometry, fix_odom)

rospy.spin()
