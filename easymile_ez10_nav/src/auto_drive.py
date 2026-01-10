#!/usr/bin/env python3

import numpy as np

import rospy
import actionlib

import tf2_ros
from tf.transformations import quaternion_from_euler

from geometry_msgs.msg import PoseStamped
from visualization_msgs.msg import Marker, MarkerArray

class Auto_Drive:
    def __init__(self):
        rospy.loginfo("Automatic Drive initializing")
        self.timer = rospy.Timer(rospy.Duration(1/10), self.update)
        self.waypoints = [np.array(x) for x in (
                          (  0,   0,        0),
                          ( 10,  20, np.pi/2),
                          (  0,  40,  np.pi),
                          (-10,  30,-np.pi/2))]
        self.i = 0
        self.pub_goal = rospy.Publisher("move_base_simple/goal", PoseStamped, queue_size=1)
        self.marker_pub = rospy.Publisher("waypoints", MarkerArray, queue_size=1)
        self.buffer = tf2_ros.Buffer()
        self.listener = tf2_ros.TransformListener(self.buffer)
        self.dist_threshold = 10
        self.markers = MarkerArray()
        for j, wp in enumerate(self.waypoints):
            marker = Marker()
            marker.header.frame_id = "map"
            marker.header.stamp = rospy.Time()
            marker.ns = "waypoints"
            marker.id = j
            marker.type = Marker.ARROW
            marker.action = Marker.ADD
            marker.pose.position.x = wp[0]
            marker.pose.position.y = wp[1]
            marker.pose.position.z = 0
            q = quaternion_from_euler(0, 0, wp[2])
            marker.pose.orientation.x = q[0]
            marker.pose.orientation.y = q[1]
            marker.pose.orientation.z = q[2]
            marker.pose.orientation.w = q[3]
            marker.scale.x = 3
            marker.scale.y = 0.5
            marker.scale.z = 0.5
            marker.color.a = 1.0
            marker.color.r = 1.0 if j < self.i else 0.0
            marker.color.g = 1.0 if j == self.i else 0.0
            marker.color.b = 1.0 if j > self.i else 0.0
            self.markers.markers.append(marker)

    def update(self, _):
        rospy.logdebug("Update")
        for j, marker in enumerate(self.markers.markers):
            marker.color.r = 1.0 if j < self.i else 0.0
            marker.color.g = 1.0 if j == self.i else 0.0
            marker.color.b = 1.0 if j > self.i else 0.0
        self.marker_pub.publish(self.markers)
        try:
            trans = self.buffer.lookup_transform("map", "vehicle_1/base_footprint", rospy.Time())
            if self.i != 0:
                curr_pos = trans.transform.translation
                next_pos = self.waypoints[self.i][:2]
                dist = np.linalg.norm((np.array((curr_pos.x, curr_pos.y))-next_pos))
                rospy.logdebug(f"Current position: {curr_pos}, Distance to next waypoint {dist}")
            if self.i == 0 or dist < self.dist_threshold:
                self.i += 1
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
                return
            if self.i == len(self.waypoints):
                return
        except (tf2_ros.LookupException, tf2_ros.ConnectivityException, tf2_ros.ExtrapolationException):
            rospy.logerr("Error getting current position of vehicle_1")


if __name__ == "__main__":
    rospy.init_node('auto_drive', log_level=rospy.DEBUG)
    driver = Auto_Drive()
    rospy.spin()
