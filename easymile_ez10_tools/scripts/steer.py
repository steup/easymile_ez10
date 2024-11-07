import rospy

from ackermann_msgs.msg import AckermannDrive

rospy.init_node("steer")
pub = rospy.Publisher("/sim/ackermann_cmd", AckermannDrive, queue_size=1)

rate = rospy.Rate(100)

cmd = AckermannDrive()

cmd.speed = 1
cmd.steering_angle = 0
t = 0
while(True):
    if t%200 < 100:
        cmd.steering_angle = 1
    else:
        cmd.steering_angle = -1
    pub.publish(cmd)
    rate.sleep()
    t+=1
