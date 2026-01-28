#!/usr/bin/env python3
"""ROS Node to automatically switch waypoints before reaching too allow fluid motion."""

import numpy as np

import rospy

import tf2_ros
from tf.transformations import quaternion_from_euler

from geometry_msgs.msg import PoseStamped
from visualization_msgs.msg import Marker, MarkerArray
from std_srvs.srv import Trigger, TriggerResponse, SetBool, SetBoolResponse


class AutoDrive:
    """Class to automatically switch waypoints of the Nav Stack.

    Handles two routes:
        outer following the outer perimeter of the test field
        eight: going through the center of the test field and forming an 8
    """
    DIST_THRESHOLD = 10.0

    def __init__(self):
        rospy.loginfo("Automatic Drive initializing")
        # Waypoints for the outer testfield loop through shallow curbs
        outer = [np.array(x) for x in (
                 (10.436, 17.355, -1.596),
                 (38.846,  7.328,  0.001),
                 (72.536, 22.961, 1.512),
                 (51.661, 38.475, 3.129),
                 (10.436, 17.355, -1.596))]
        eight = [np.array(x) for x in (
                 (10.436, 17.355, -1.596),
                 (35.389, 20.264, 0.746),
                 (52.124, 37.701, 0.273),
                 (72.505, 20.767, -1.710),
                 (47.536, 8.311,  2.299),
                 (24.481, 32.166, 2.396),
                 (35.787, 20.432, 2.316),
                 (10.436, 17.355, -1.596))]

        rospy.loginfo("Initializing route \"Outer\"")
        self.route = 0
        self.routes = [outer, eight]
        self.i = -1
        self.tf_buffer = tf2_ros.Buffer()
        self.goal_pub = rospy.Publisher("move_base_simple/goal", PoseStamped, queue_size=1)
        self.marker_pub = rospy.Publisher("waypoints", MarkerArray, queue_size=1)

        self.ros_stuff = [
            tf2_ros.TransformListener(self.tf_buffer),
            rospy.Service('start', Trigger, self.handle_start),
            rospy.Service('auto_drive/switch', SetBool, self.handle_switch),
            rospy.Timer(rospy.Duration(1/10), self.update)
        ]

    def handle_start(self, _):
        """Handle start request.

        Starts the exeution of the navgation
        """
        response = TriggerResponse()
        response.success = True
        if self.i == -1:
            self.i = 0
            response.message = "Everything good!"
        else:
            self.i = -1
            response.message = "Stopping!"
        rospy.loginfo(response.message)
        return response

    def handle_switch(self, request):
        """Handle route switching request.

        Switches between routes and resets waypoint index to 0
        """
        response = SetBoolResponse()
        if self.i != -1:
            self.i = 0
        if request.data:
            self.route = 1
            response.success = True
            response.message = "Switching to \"8\"!"
        else:
            self.route = 0
            response.success = False
            response.message = "Switching to \"Outer\"!"
        rospy.loginfo(response.message)
        return response

    def update(self, _):
        """Periodic update function.

        Check for reaching of waypoints by comparing against dist_threshold and updates markers
        and navigation goals.
        """
        rospy.logdebug("Update")

        waypoints = self.routes[self.route]
        markers = MarkerArray()
        for j, wp in enumerate(waypoints):
            marker = Marker()
            marker.header.frame_id = "map"
            marker.header.stamp = rospy.Time()
            marker.ns = "waypoints"
            marker.id = j
            marker.type = Marker.ARROW
            marker.action = Marker.ADD
            marker.pose.position.x = wp[0]
            marker.pose.position.y = wp[1]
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
            markers.markers.append(marker)
        self.marker_pub.publish(markers)

        if self.i == -1:
            rospy.logdebug("Not yet activated")
            return
        try:
            trans = self.tf_buffer.lookup_transform("map", "vehicle_1/base_footprint", rospy.Time())
            if self.i != 0:
                curr_pos = trans.transform.translation
                next_pos = waypoints[self.i][:2]
                dist = np.linalg.norm((np.array((curr_pos.x, curr_pos.y))-next_pos))
                rospy.logdebug(f"Current position: {curr_pos}, Distance to next waypoint {dist}")
            if self.i == 0 or dist < self.DIST_THRESHOLD:
                self.i += 1
                self.i %= len(waypoints)
                msg = PoseStamped()
                msg.header.frame_id = "map"
                msg.pose.position.x = waypoints[self.i][0]
                msg.pose.position.y = waypoints[self.i][1]
                q = quaternion_from_euler(0, 0, waypoints[self.i][2])
                msg.pose.orientation.x = q[0]
                msg.pose.orientation.y = q[1]
                msg.pose.orientation.z = q[2]
                msg.pose.orientation.w = q[3]
                self.goal_pub.publish(msg)
        except (tf2_ros.LookupException, tf2_ros.ConnectivityException,
                tf2_ros.ExtrapolationException):
            rospy.logerr("Error getting current position of vehicle_1")


if __name__ == "__main__":
    rospy.init_node('auto_drive', log_level=rospy.DEBUG)
    driver = AutoDrive()
    rospy.spin()
