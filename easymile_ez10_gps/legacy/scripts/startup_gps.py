#!/usr/bin/env python3

import rospy
import os
from sensor_msgs.msg import NavSatFix
from std_srvs.srv import Empty, EmptyResponse
from enum import Enum
import subprocess
import signal
import sys
from typing import List
import time
import tf2_ros
from geometry_msgs.msg import PoseWithCovarianceStamped, Point, Quaternion
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Imu


GPS_WAIT_TIME = 30
AMCL_SERVICE_DEBOUNCE = 10


NAMESPACE = "vehicle_1"
CONST_MUX_SERVICE = NAMESPACE + "/set_mux_const"


class StartupStage(Enum):
    START_EZ10_PC = 0
    START_GPS = 1
    START_EKF = 2
    START_SHUTTLE = 3
    INIT_AMCL_POS = 4
    START_FINISHED = 5


class StartupGps:
    # Member Variables
    state: StartupStage
    state_changed: bool

    def __init__(self):
        # Init Statemachine
        self.state = StartupStage.START_EZ10_PC
        self.state_changed = True
        self.state_start_time = time.time()

        self.processes: List[subprocess.Popen[bytes]] = []

        # Start Roscore for System
        # self.roscore_process = subprocess.Popen("roscore", shell=True)
        # self.roscore_process
        # self.processes: List[subprocess.Popen[bytes]] = []
        # self.processes.append(self.roscore_process)

        # Connect to ROS
        rospy.init_node("easymile_gps_startup_gps", anonymous=True)

        # Handle Parameters
        self.handle_params()

        # Adjust Commands to parameters
        self.cmd_ez10_pc = "sshpass ssh -tt ifak@ez10 'source ~/.bashrc && ROS_MASTER_URI=http://ez10-nav-pc:11311 ROS_IP=192.168.5.199 cd ~/easymile_ws_FINAL/ && . devel/setup.bash && roslaunch easymile_ez10_description easymile_ez10_mab_rviz.launch';"
        self.cmd_start_gps = "roslaunch easymile_gps gps_start.launch"
        self.cmd_start_ekf = "roslaunch easymile_gps ekf_start.launch"
        self.cmd_start_shuttle = f"roslaunch easymile_gps shuttle_start.launch vehicle_id:={self.vehicle_id} topic_velodyne_front:={self.topic_velodyne_front} topic_velodyne_rear:={self.topic_velodyne_rear} transform_points:={str(self.transform_points).lower()}"

        # ROS Variables
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer)

        # self.odom_gps_sub = rospy.Subscriber(
        #     NAMESPACE + "/odometry/gps", Odometry, self.odometry_gps_callback
        # )

        self.gps_heading_sub = rospy.Subscriber(
            NAMESPACE + "/latlong_to_utm",
            PoseWithCovarianceStamped,
            self.gps_heading_callback,
        )

    def update(self):

        if self.state == StartupStage.START_EZ10_PC:
            self.start_ez10_pc()
        elif self.state == StartupStage.START_GPS:
            self.start_gps()
        elif self.state == StartupStage.START_EKF:
            self.start_ekf()
        elif self.state == StartupStage.START_SHUTTLE:
            self.start_shuttle()
        elif self.state == StartupStage.INIT_AMCL_POS:
            self.init_amcl_pose()

    def exit(self, sig=None, frame=None):
        for process in self.processes:
            process.kill()

        sys.exit(0)

    # State Functions
    def start_ez10_pc(self):
        # State Entry Function
        if self.state_changed:
            self.state_changed = False
            print("Starting EZ10 PC")
            self.ez10_pc_process = subprocess.Popen(self.cmd_ez10_pc, shell=True)
            self.processes.append(self.ez10_pc_process)

        # State Transition
        self.change_state(StartupStage.START_GPS)

    def start_gps(self):
        if self.state_changed:
            self.state_changed = False
            print("Starting Local GPS")
            self.gps_process = subprocess.Popen(self.cmd_start_gps, shell=True)
            self.processes.append(self.gps_process)

        # Switch GPS via muxer
        try:
            srv = rospy.ServiceProxy(CONST_MUX_SERVICE, Empty)
            resp = srv()
        except rospy.ServiceException as e:
            rospy.logwarn(f"Mux Service failed: %s" % e)
            return

        # State Transition
        if time.time() - self.state_start_time > GPS_WAIT_TIME:
            self.change_state(StartupStage.START_EKF)

    def start_ekf(self):
        if self.state_changed:
            self.state_changed = False
            print("Starting EKF")
            self.ekf_process = subprocess.Popen(self.cmd_start_ekf, shell=True)
            self.processes.append(self.ekf_process)

        # State Transition
        # try:
        #    self.tf_buffer.lookup_transform(
        #        NAMESPACE + "/map", NAMESPACE + "/base_footprint", rospy.Time()
        #    )
        # except (
        #    tf2_ros.LookupException,
        #    tf2_ros.ConnectivityException,
        #    tf2_ros.ExtrapolationException,
        # ):
        #    rospy.logwarn("Map to base Footprint not available yet. Waiting.")
        #    return
        try:
            rospy.wait_for_service(NAMESPACE + "/set_pose", 0.1)
        except rospy.ROSException as ex:
            rospy.logwarn("EKF not ready waiting")
            return

        # if transform is alive then state can be changed
        self.change_state(StartupStage.START_SHUTTLE)

    def start_shuttle(self):
        if self.state_changed:
            self.state_changed = False
            print("Starting Shuttle")
            self.shuttle_process = subprocess.Popen(self.cmd_start_shuttle, shell=True)
            self.processes.append(self.shuttle_process)

            mux_succ = False
            while not mux_succ:
                try:
                    srv = rospy.ServiceProxy(
                        "/" + NAMESPACE + "/set_mux_shuttle", Empty
                    )
                    res = srv()
                    mux_succ = True
                except rospy.ServiceException as e:
                    rospy.logwarn("Error Switching to Shuttle GPS: %s" % e)

        # State Transition
        # /vehicle_1/global_localization

        # Try to call amcl global localization service
        try:
            srv = rospy.ServiceProxy("/" + NAMESPACE + "/global_localization", Empty)
            resp = srv()
        except rospy.ServiceException as e:
            rospy.logwarn(f"AMCL Service failed: %s" % e)
            return

        self.change_state(StartupStage.INIT_AMCL_POS)

    def init_amcl_pose(self):
        if self.state_changed:
            self.state_changed = False
            self.amcl_pose_pub = rospy.Publisher(
                "/" + NAMESPACE + "/initialpose",
                PoseWithCovarianceStamped,
                queue_size=10,
            )

        # Debounce AMCL Service from Last state to ensure that initial pose comes after global localization
        if not ((time.time() - self.state_start_time) > AMCL_SERVICE_DEBOUNCE):
            return

        # Find current Position from EKF and feed it into amcl
        # try:
        #    transform = self.tf_buffer.lookup_transform(
        #        NAMESPACE + "/map", NAMESPACE + "/base_footprint", rospy.Time()
        #    )
        # except Exception as ex:
        #    rospy.logwarn(
        #        "Couldn't obtain transformation from map to base_footprint. Retrying. %s"
        #        % ex
        #    )
        #    return

        amcl_msg = PoseWithCovarianceStamped()
        # amcl_msg.pose.pose.position = Point(
        #    transform.transform.translation.x,
        #    transform.transform.translation.y,
        #    transform.transform.translation.z,
        # )
        # amcl_msg.pose.pose.orientation = Quaternion(
        #    transform.transform.rotation.x,
        #    transform.transform.rotation.y,
        #    transform.transform.rotation.z,
        #    transform.transform.rotation.w,
        # )

        amcl_msg.pose.pose.position = self.gps_heading_msg.pose.pose.position
        amcl_msg.pose.pose.orientation = self.gps_heading_msg.pose.pose.orientation

        amcl_msg.pose.covariance = [
            0.25,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.25,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.0,
            0.06853892326654787,
        ]

        # amcl_msg.header = transform.header
        amcl_msg.header = self.gps_heading_msg.header

        rospy.logerr(amcl_msg)
        self.amcl_pose_pub.publish(amcl_msg)

        self.change_state(StartupStage.START_FINISHED)

    # Helper Functions for State Machine like behaviour
    def change_state(self, target_state: StartupStage):
        self.state = target_state
        self.state_changed = True
        self.state_start_time = time.time()

    # Callback functions
    # def odometry_gps_callback(self, msg: Odometry):
    #     self.odom_gps_msg = msg

    def gps_heading_callback(self, msg: PoseWithCovarianceStamped):
        self.gps_heading_msg = msg

    # Helper functions
    def handle_params(self):
        rospy.logerr("Startup GPS: Handling parameters")

        self.vehicle_id = rospy.get_param("~vehicle_id", "vehicle_1")
        self.topic_velodyne_front = rospy.get_param(
            "~topic_velodyne_front", "velodyne_points_front"
        )
        self.topic_velodyne_rear = rospy.get_param(
            "~topic_velodyne_rear", "velodyne_points_rear"
        )
        self.transform_points = rospy.get_param("~transform_points", "true")

        rospy.logerr(
            f"Got Parameters: {self.vehicle_id} {self.topic_velodyne_front} {self.topic_velodyne_rear} {self.transform_points}"
        )


if __name__ == "__main__":
    prog = StartupGps()
    signal.signal(signal.SIGINT, prog.exit)
    rate = rospy.Rate(1)

    while not rospy.is_shutdown():
        prog.update()
        rate.sleep()
