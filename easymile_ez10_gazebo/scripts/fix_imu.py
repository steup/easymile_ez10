#!/usr/bin/python3

import rospy
from sensor_msgs.msg import Imu

vehicle_id = None


def fix_imu(msg):
    msg.header.frame_id = vehicle_id + "/" + msg.header.frame_id.split("/")[-1]
    pub.publish(msg)


rospy.init_node("imu_fixer")

vehicle_id = rospy.get_param("vehicle_id", "vehicle_1")

pub = rospy.Publisher("imu/data", Imu, queue_size=1)
sub = rospy.Subscriber("/imu/data", Imu, fix_imu)

rospy.spin()
