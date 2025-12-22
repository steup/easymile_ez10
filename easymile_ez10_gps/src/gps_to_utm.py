#!/usr/bin/env python3 
import utm
import tf
import rospy
import math
from sensor_msgs.msg import NavSatFix
from geometry_msgs.msg import PoseWithCovarianceStamped, QuaternionStamped, Quaternion
import tf2_ros

# transforms GPS data to UTM data
# subscribes to topic "/gps/fix"
# publishes PoseWithCovarianceStamped at topic "/gps/utm" with frame_id utm
class GpsToUtm():
    def __init__(self):
        rospy.init_node('gps_to_utm')

        #self.__ref_lat = rospy.get_param("~referenceLatitude", 0)
        #self.__ref_long = rospy.get_param("~referenceLongitude", 0)
        #self.__ref_alt = rospy.get_param("~referenceAltitude", 0)
        self.publish_tf = rospy.get_param("~publish_tf", False)
        
        #52.1466296    Charging station	
        #11.6614424
        
        #52.146355983849  Speicher K Ecke
        #11.66157565752
        
        #self.__ref_lat  = 52.14662805 
        #self.__ref_long = 11.6614482
        
        self.__ref_lat  = 52.1466332
        self.__ref_long = 11.6614471

        self.__ref_alt = 0

        rospy.loginfo("publish tf: %s" %self.publish_tf)

        self.tf_buffer = tf2_ros.Buffer()
        self.listener = tf2_ros.TransformListener(self.tf_buffer)

        x, y, zone_number, zone_letter = utm.from_latlon(self.__ref_lat, self.__ref_long)
        self.__ref_x = x
        self.__ref_y = y
        
        self.header_seq = 0

        self.heading = Quaternion(w=1)

        rospy.Subscriber("gps_front/fix", NavSatFix, self.fix_callback)
        rospy.Subscriber("imu/heading/quaternion", QuaternionStamped, self.heading_callback)
        self._pose_pub = rospy.Publisher('utm', PoseWithCovarianceStamped, queue_size=1)
        self._pose_local_pub = rospy.Publisher('utm_local', PoseWithCovarianceStamped, queue_size=1)
        self.tf_broadcaster = tf.TransformBroadcaster()

    def heading_callback(self, msg):
        self.heading = msg.quaternion

    def fix_callback (self, fix):
        pose = PoseWithCovarianceStamped()
        x, y, zone_number, zone_letter = utm.from_latlon(fix.latitude, fix.longitude)

        pose.pose.pose.position.x = x
        pose.pose.pose.position.y = y
        pose.pose.pose.position.z = fix.altitude
        pose.pose.pose.orientation = self.heading

        pose.header.stamp = fix.header.stamp
        pose.header.frame_id = "utm"

        # copy covariance matrix	
        #pose.pose.covariance[0] = 0.0004 #fix.position_covariance[0] # x
        #pose.pose.covariance[7] = 0.0004 #fix.position_covariance[4] # y
        #pose.pose.covariance[14] = fix.position_covariance[8] # z
        #pose.pose.covariance[21] = 0.000000001 # roll
        #pose.pose.covariance[28] = 0.000000001 # pitch
        #pose.pose.covariance[35] = 0.000000001 # yaw
        pose.pose.covariance[0] = 0.04 #fix.position_covariance[0] # x
        pose.pose.covariance[7] = 0.04 #fix.position_covariance[4] # y
        pose.pose.covariance[14] = fix.position_covariance[8] # z
        pose.pose.covariance[21] = 0.000000001 # roll
        pose.pose.covariance[28] = 0.000000001 # pitch
        pose.pose.covariance[35] = 0.000000001 # yaw
        rospy.logdebug(rospy.get_name() + ": covariance matrix = " + str(pose.pose.covariance))

        self._pose_pub.publish(pose)

        #t = (x - self.__ref_x, y - self.__ref_y, fix.altitude - self.__ref_alt)
        t = (x - self.__ref_x, y - self.__ref_y, 0.0)
        q = (self.heading.x,self.heading.y, self.heading.z, self.heading.w)

        try:
            antenna_transform = self.tf_buffer.lookup_transform("vehicle_1/gps_front_link", "vehicle_1/base_link", fix.header.stamp)
        except Exception as ex:
            print(ex)
            return
        translation = antenna_transform.transform.translation
        rotation = antenna_transform.transform.rotation
        t_a = (translation.x, translation.y, translation.z)
        q_a = (rotation.x, rotation.y, rotation.z, rotation.w)
        transform = tf.transformations.concatenate_matrices(tf.transformations.translation_matrix(t), tf.transformations.quaternion_matrix(q), tf.transformations.translation_matrix(t_a), tf.transformations.quaternion_matrix(q_a))
        t = tf.transformations.translation_from_matrix(transform)
        q = tf.transformations.quaternion_from_matrix(transform)

        # copy pose to pose_local
        # compute x and y relative to reference point
        pose_local = pose		
        pose_local.pose.pose.position.x = t[0]
        pose_local.pose.pose.position.y = t[1]
        pose_local.pose.pose.position.z = t[2]
        pose_local.pose.pose.orientation.x = q[0]
        pose_local.pose.pose.orientation.y = q[1]
        pose_local.pose.pose.orientation.z = q[2]
        pose_local.pose.pose.orientation.w = q[3]
        pose_local.header.frame_id = "map"
        pose_local.header.stamp = rospy.Time.now()
        pose_local.header.seq = self.header_seq
        self.header_seq += 1

        self._pose_local_pub.publish(pose_local)

        if self.publish_tf:
            orientation = pose.pose.pose.orientation
            #PRI Test
            #position = (pose_local.pose.pose.position.x, pose_local.pose.pose.position.y, pose_local.pose.pose.position.z)
            position = (pose_local.pose.pose.position.x, pose_local.pose.pose.position.y, 1)
            q = (orientation.x, orientation.y, orientation.z, orientation.w)
            transform = tf.transformations.concatenate_matrices(tf.transformations.translation_matrix(position), tf.transformations.quaternion_matrix(q), tf.transformations.quaternion_matrix(tf.transformations.quaternion_from_euler(0,0,0*3.14)))
            inversed_transform = tf.transformations.inverse_matrix(transform)
            t = tf.transformations.translation_from_matrix(inversed_transform)
            q = tf.transformations.quaternion_from_matrix(inversed_transform)
            q_has_nan = False
            for x in q:
                q_has_nan = q_has_nan or math.isnan(x)
            if not q_has_nan:
                self.tf_broadcaster.sendTransform(t, q,fix.header.stamp, "utm_local", "gps_ref")
                #self.tf_broadcaster.sendTransform((position[0], position[1], 0), (orientation.x, orientation.y, orientation.z, orientation.w),fix.header.stamp, "utm_local", "sim/base_link") #PRI Test

        #_st = Status()
        #_st.name="&#128752"
        #_st.value="%8.3f" % math.sqrt(max(fix.position_covariance[0],fix.position_covariance[4]))
                                          
                                          

    def run(self):
        rospy.spin()


if __name__ == '__main__':
    try:
        gps_to_utm = GpsToUtm()
        gps_to_utm.run()
    except rospy.ROSInterruptException:
        pass
