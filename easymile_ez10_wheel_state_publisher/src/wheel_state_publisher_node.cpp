#include <math.h>

#include <ros/ros.h>
#include <sensor_msgs/JointState.h>
#include "easymile_ez10_canbus_msgs/Kinematics.h" 

struct WheelStatePublisher {
  WheelStatePublisher() {
    ros::NodeHandle nh;
    ros::NodeHandle pnh{"~"};

    // Read Ros Parameters
    pnh.param("base_frame", base_frame, base_frame);
    pnh.param("wheel_radius", wheel_radius, 0.317);

    joint_state_pub = nh.advertise<sensor_msgs::JointState>("joint_states", 1);
    can_sub = nh.subscribe("canbus/kinematics", 1, &WheelStatePublisher::msgCallback, this);
    ROS_INFO_STREAM("Wheel State Startup");
  }

  ~WheelStatePublisher() = default;

  void msgCallback(const easymile_ez10_canbus_msgs::Kinematics::ConstPtr& kinemantics_msg) {
    // Fill and increment Header
    hdr.seq += 1;
    hdr.stamp = ros::Time::now();
    hdr.frame_id = base_frame;

    // Create and fill JointState
    sensor_msgs::JointState wheel_state;

    double front_steering = kinemantics_msg->front_steering_angle;
    double rear_steering = kinemantics_msg->rear_steering_angle;

    if (last_msg_stamp.isZero()) {
      // initializes dt=0 s.t. first iteration doesnt accumulate any rotation
      // (since we dont know the actual duration to accumulate over)
      last_msg_stamp = hdr.stamp;
    }

    double dt = (hdr.stamp - last_msg_stamp).toSec(); 
    accumulated_rotation += angular_velocity(kinemantics_msg->velocity) * dt;
    
    wheel_state.header = hdr;
    wheel_state.name = {"left_front_shock", 
                        "left_front_steering_joint", 
                        "left_front_axle", 
                        "right_front_shock", 
                        "right_front_steering_joint", 
                        "right_front_axle", 
                        "left_rear_shock", 
                        "left_rear_steering_joint", 
                        "left_rear_axle", 
                        "right_rear_shock", 
                        "right_rear_steering_joint", 
                        "right_rear_axle"};
                                         /* shock,       steering,                axle */
    wheel_state.position = {/*front left  =*/ 0.0, front_steering, accumulated_rotation, 
                            /*front right =*/ 0.0, front_steering, accumulated_rotation, 
                            /*rear  left  =*/ 0.0,  rear_steering, accumulated_rotation, 
                            /*rear  right =*/ 0.0,  rear_steering, accumulated_rotation};
    joint_state_pub.publish(wheel_state);

    last_msg_stamp = hdr.stamp;
  }

protected:
  double angular_velocity(double linear_velocity) {
    // linear_velocity = angular_velocity * r
    return linear_velocity / wheel_radius;
  }

private:
  std_msgs::Header hdr;
  ros::Subscriber can_sub;
  ros::Publisher joint_state_pub;

  double accumulated_rotation = 0.0;
  ros::Time last_msg_stamp;

  // Ros Parameters
  std::string base_frame{"base_footprint"};
  double wheel_radius;
};


int main(int argc, char** argv) {
  ros::init(argc, argv, "easymile_ez10_wheel_state_publisher");


  WheelStatePublisher node;
  ros::spin();
}