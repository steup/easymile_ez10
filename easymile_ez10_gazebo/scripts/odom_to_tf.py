#!/usr/bin/env python3
import rospy

from tf2_ros import TransformBroadcaster
from nav_msgs.msg import Odometry
from geometry_msgs.msg import TransformStamped


class OdomConverter:
    def __init__(self):
        self.tf_broadcaster = TransformBroadcaster()
        self.sub = rospy.Subscriber("odom", Odometry, self.handle_odom)

    def handle_odom(self, msg):
        transform = TransformStamped()
        transform.transform.translation = msg.pose.pose.position
        transform.transform.rotation = msg.pose.pose.orientation
        transform.header = msg.header
        transform.header.frame_id = rospy.get_namespace() + "odom"
        transform.header.stamp = msg.header.stamp
        transform.child_frame_id = rospy.get_namespace() + "base_footprint"
        self.tf_broadcaster.sendTransform( transform )

if __name__=="__main__":
    rospy.init_node("odom_to_tf")
    converter = OdomConverter()
    rospy.spin()
