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
from threading import Timer


dummyNMEA = "$GNGGA,074827.00,5208.54218,N,01139.46715,E,2,12,2.61,58.0,M,44.5,M,1.0,4095*58\r\n"

username = "TEST_IFAK"  # username for RTCM correction service
password = "leitkegel"  # password for RTCM correction service
rtcm_host = "164.133.22.137"  # RTCM correction service server
port = 2101  # RTCM server port

nmea_interval = 15

# serialPort = serial.Serial('COM40', 115200, timeout=0)   #ttyUSB8


class RepeatTimer(Timer):
    def run(self):
        while not self.finished.wait(self.interval):
            self.function(*self.args, **self.kwargs)


def sendNMEA(msg="time to send NMEA sentence to the server"):
    # print(msg)
    num_bytes = socket.send(dummyNMEA.encode("ascii"))
    # print(num_bytes)


def signal_handler():
    socket.close()
    timer.stop()
    print("You pressed Ctrl+C!")
    sys.exit(0)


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

socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
socket.connect((rtcm_host, int(port)))
socket.send(header.encode("ascii"))

# print("Waiting answer...\n")
data = socket.recv(2048).decode("ascii")
print(data)
socket.send(dummyNMEA.encode("ascii"))
timer = RepeatTimer(nmea_interval, sendNMEA)
timer.start()

# while True:
# if serialPort.in_waiting > 0:
#    nmea_data = serialPort.readline().decode("utf-8")
#    print(nmea_data)
# data = socket.recv(2048)    #.decode('ascii')
# msg = Message()
# msg.header.frame_id = "rtcm_link"
# msg.header.stamp = rospy.get_rostime()
# msg.message = data
# pub.publish(msg)
# serialPort.write(data)
# print(data)
# rospy.spin()

# socket.close()

if __name__ == "__main__":
    try:
        pub = rospy.Publisher("/rtcm", Message, queue_size=10)
        rospy.init_node("ntrip_client_python", anonymous=True)
        rospy.on_shutdown(signal_handler)
        # rate = rospy.Rate(10) # 10hz
        while not rospy.is_shutdown():
            data = socket.recv(2048)  # .decode('ascii')
            print(data)
            msg = Message()
            msg.header.frame_id = "rtcm_link"
            msg.header.stamp = rospy.get_rostime()
            msg.message = data
            pub.publish(msg)
            # rospy.spin()
            # rate.sleep()
    except rospy.ROSInterruptException:
        pass
