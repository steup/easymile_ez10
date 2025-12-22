#!/usr/bin/env python3
import base64
import socket
import serial
import time
import signal
import sys
import rospy
from rtcm_msgs.msg import Message
from base64 import b64encode
from threading import Timer, Lock


dummyNMEA = "$GNGGA,074827.00,5208.54218,N,01139.46715,E,2,12,2.61,58.0,M,44.5,M,1.0,4095*58\r\n"

username = "TEST_IFAK"  # username for RTCM correction service
password = "leitkegel"  # password for RTCM correction service
rtcm_host = "164.133.22.137"  # RTCM correction service server
port = 2101  # RTCM server port

nmea_interval = 15

sock_lock = Lock()

# serialPort = serial.Serial('COM40', 115200, timeout=0)   #ttyUSB8


class RepeatTimer(Timer):
    def run(self):
        while not self.finished.wait(self.interval):
            self.function(*self.args, **self.kwargs)


def sendNMEA():
    with sock_lock:
         num_bytes = rtcm_socket.send(dummyNMEA.encode("ascii"))
         #print(num_bytes)


def signal_handler():
    timer.cancel()
    #with sock_lock:
    #     rtcm_socket.close()
    #sys.exit(0)



"""Generate an encoding of the username:password for the service.
The string must be first encoded in ascii to be correctly parsed by the
base64.b64encode function."""
pwd = base64.b64encode("{}:{}".format(username, password).encode("ascii"))

# The following decoding is necessary in order to remove the b' character that
# the ascii encoding add. Othrewise said character will be sent to the net and misinterpreted.
pwd = pwd.decode("ascii")

print("Sending Request... \n")
# "GET /VRS_3_4G_ST HTTP/1.1\r\nUser-Agent: NTRIP GeoNetBake/1.0\r\nAccept: */*\r\nConnection: close\r\nAuthorization: Basic VEVTVF9JRkFLOmxlaXRrZWdlbA==\r\n\r\n";

header = (
    "GET /VRS_3_4G_ST HTTP/1.1\r\n"
    + "Ntrip-Version: Ntrip/1.0\r\n"
    + "User-Agent: ntrip.py/0.1\r\n"
    + "Accept: */*"
    + "Connection: close\r\n"
    + "Authorization: Basic {}\r\n\r\n".format(pwd)
)

# print(header)

rtcm_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
rtcm_socket.connect((rtcm_host, int(port)))
rtcm_socket.send(header.encode("ascii"))

# print("Waiting answer...\n")
data = rtcm_socket.recv(2048).decode("ascii")
#print(data)
rtcm_socket.send(dummyNMEA.encode("ascii"))
timer = RepeatTimer(nmea_interval, sendNMEA)
timer.start()



if __name__ == "__main__":
    try:
        pub = rospy.Publisher("/vehicle_1/gps/rtcm", Message, queue_size=10)
        rospy.init_node("ntrip_client_python", anonymous=True)
        rospy.on_shutdown(signal_handler)
        # rate = rospy.Rate(10) # 10hz
        while not rospy.is_shutdown():
            with sock_lock:
                 data = rtcm_socket.recv(2048)  #.decode('ascii')
            #print(data)
            msg = Message()
            msg.header.frame_id = "rtcm_link"
            msg.header.stamp = rospy.get_rostime()
            msg.message = data
            pub.publish(msg)
            # rospy.spin()
            # rate.sleep()
    except rospy.ROSInterruptException:
        pass
