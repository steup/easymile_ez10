#!/usr/bin/env python3

import math

from enum import Enum

import numpy as np

import rospy
import actionlib

import tf2_ros
from tf.transformations import quaternion_from_euler

from geometry_msgs.msg import PoseStamped

class Auto_Drive:
    def __init__(self):
        rospy.loginfo("Automatic Drive initializing")
        self.timer = rospy.Timer(rospy.Duration(1/10), self.update)
        self.waypoints = [(0, 0, 0),
                          (0, 1, -math.pi/2),
                          (-1, 2, math.pi),
                          (-1, 1, -math.pi/2)]
        self.i = 0
        self.pub_goal = rospy.Publisher("move_base_simple/goal", PoseStamped, queue_size=1)
        self.buffer = tf2_ros.Buffer()
        self.listener = tf2_ros.TransformListener(self.buffer)
        self.dist_threshold = 10


    def update(self, _):
        rospy.logdebug("Update")
        try:
            trans = self.buffer.lookup_transform("vehicle_1/base_footprint", "map", rospy.Time())
            if self.i != 0:
                curr_pos = trans.transform.translation
                next_pos = self.waypoints[self.i]
                dist = np.linalg.norm(np.array(curr_pos.x, curr_pos.y), np.array(next_pos.x, next_pos.y))
                rospy.logdebug(f"Distance to next waypoint {dist}")
            if self.i == 0 or dist < self.dist_threshold:
                msg = PoseStamped()
                msg.header.frame_id = "map"
                msg.pose.position.x = self.waypoints[self.i][0]
                msg.pose.position.y = self.waypoints[self.i][1]
                q = quaternion_from_euler(0, 0, self.waypoints[self.i][2])
                msg.pose.orientation.x = q[0]
                msg.pose.orientation.y = q[1]
                msg.pose.orientation.z = q[2]
                msg.pose.orientation.w = q[3]
                self.pub_goal.publish(msg)
                self.i += 1
                return
            if self.i == len(self.waypoints):
                return
        except (tf2_ros.LookupException, tf2_ros.ConnectivityException, tf2_ros.ExtrapolationException):
            rospy.logerr("Error getting current position of vehicle_1")

if __name__ == "__main__":
    rospy.init_node('auto_drive')
    driver = Auto_Drive()
    rospy.spin()
