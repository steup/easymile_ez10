#!/usr/bin/env python3

import rospy
from sensor_msgs.msg import NavSatFix
from std_srvs.srv import Empty, EmptyResponse
from enum import Enum
import time
import copy


class MuxState(Enum):
    CONST = 1
    SHUTTLE = 2
    OFF = 3


CONST_COV = (1, 1, 1, 1, 1, 1, 1, 1, 1)


class GpsMuxNode:

    def __init__(self):
        self.mux_state = MuxState.CONST

        rospy.init_node("gps_mux", anonymous=True)
        # Publisher
        self.pub_gps = []
        self.pub_gps.append(rospy.Publisher("gps_front/fix", NavSatFix, queue_size=10))
        self.pub_gps.append(rospy.Publisher("gps_back/fix", NavSatFix, queue_size=10))
        self.pub_gps_const = rospy.Publisher("gps_const", NavSatFix, queue_size=10)

        # Subscriber
        self.sub_gps = []
        self.sub_gps.append(
            rospy.Subscriber(
                "gps_front_shuttle/fix",
                NavSatFix,
                lambda msg: self.callback_gps(msg, 0),
            )
        )
        self.sub_gps.append(
            rospy.Subscriber(
                "gps_back_shuttle/fix", NavSatFix, lambda msg: self.callback_gps(msg, 1)
            )
        )

        # Service Server for Switching
        self.srv_switch_const = rospy.Service(
            "set_mux_const",
            Empty,
            lambda req: self.callback_switch_srv(req, MuxState.CONST),
        )
        self.srv_switch_shuttle = rospy.Service(
            "set_mux_shuttle",
            Empty,
            lambda req: self.callback_switch_srv(req, MuxState.SHUTTLE),
        )
        self.srv_switch_off = rospy.Service(
            "set_mux_off",
            Empty,
            lambda req: self.callback_switch_srv(req, MuxState.OFF),
        )

        # Constant Coordinates of Charging Station
        self.lat = []
        self.lon = []
        self.alt = []

        # gps1:

        # self.lat.append(52.1466339)
        # self.lon.append(11.661446399999999)
        # self.alt.append(0)

        # original vals
        # self.lat.append(52.1466332)
        # self.lon.append(11.6614471)
        # self.alt.append(0)

        # ------------------ Values from 14.08.24 ---------------------
        # gps1:
        # lat_front = 52.1466345
        # long_front = 11.6614462

        # gps2:
        # lat_back = 52.1466243
        # long_back = 11.6614369
        # ------------------ Values from 14.08.24 ---------------------

        self.lat.append((52.1466345 + 52.1466243) / 2)
        self.lon.append((11.6614462 + 11.6614369) / 2)
        self.alt.append(0)

        # gps2:

        # self.lat.append(52.146623899999994)
        # self.lon.append(11.6614369)
        self.lat.append(52.1466243)
        self.lon.append(11.6614369)
        self.alt.append(0)

        self.rate = rospy.Rate(10)  # 10hz

    def callback_gps(self, msg: NavSatFix, number):
        if self.mux_state == MuxState.SHUTTLE:
            send_msg = copy.deepcopy(msg)
            self.pub_gps[number].publish(send_msg)
        elif self.mux_state == MuxState.CONST:
            send_msg = copy.deepcopy(msg)
            send_msg.latitude = self.lat[number]
            send_msg.longitude = self.lon[number]
            send_msg.altitude = self.alt[number]
            send_msg.position_covariance = CONST_COV
            self.pub_gps[number].publish(send_msg)

        elif self.mux_state == MuxState.OFF:
            pass

        const_send_msg = copy.deepcopy(msg)
        const_send_msg.latitude = self.lat[0]
        const_send_msg.longitude = self.lon[0]
        const_send_msg.altitude = self.alt[0]
        self.pub_gps_const.publish(const_send_msg)

    def callback_switch_srv(self, req, mode):
        self.mux_state = mode
        return EmptyResponse()


if __name__ == "__main__":
    obj = GpsMuxNode()
    try:
        while not rospy.is_shutdown():
            print("Alive")
            time.sleep(1)
    except rospy.ROSInterruptException:
        pass
