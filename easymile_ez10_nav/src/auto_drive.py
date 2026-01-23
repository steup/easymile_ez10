#!/usr/bin/env python3

import numpy as np

import rospy
import actionlib

import tf2_ros
from tf.transformations import quaternion_from_euler

from geometry_msgs.msg import PoseStamped
from visualization_msgs.msg import Marker, MarkerArray
from std_srvs.srv import Empty, EmptyResponse

class Auto_Drive:
    def __init__(self):
        rospy.loginfo("Automatic Drive initializing")
        self.timer = rospy.Timer(rospy.Duration(1/10), self.update)
        # Waypoints for the outer testfield loop through shallow curbs
        outer = [np.array(x) for x in (
                 (10.436, 17.355, -1.596),
                 (38.846,  7.328,  0.001),
                 (72.536, 22.961, 1.512),
                 (51.661, 38.475, 3.129),
                 (10.436, 17.355, -1.596)
                )]
        eight = [np.array(x) for x in (
                 (10.436, 17.355, -1.596),
                 (35.389, 20.264, 0.746),
                 (72.505, 20.767, -1.710),
                 (35.787, 20.432, 2.316),
                 (10.436, 17.355, -1.596)
                )]
        
        # TODO: service to toggle the index
        self.waypoints = [outer, eight][0]
        self.i = -1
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

        self.service = rospy.Service('start', Empty, self.handle_start)

    def handle_start(self, _):
        self.i = 0
        response = EmptyResponse()
        return response

    def update(self, _):
        rospy.logdebug("Update")
        if self.i == -1:
            rospy.logdebug("Not yet activated")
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
                self.i %= len(self.waypoints)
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
            # if self.i == len(self.waypoints):
            #     self.i = 0
            #     return
        except (tf2_ros.LookupException, tf2_ros.ConnectivityException, tf2_ros.ExtrapolationException):
            rospy.logerr("Error getting current position of vehicle_1")


if __name__ == "__main__":
    rospy.init_node('auto_drive', log_level=rospy.DEBUG)
    driver = Auto_Drive()
    rospy.spin()
