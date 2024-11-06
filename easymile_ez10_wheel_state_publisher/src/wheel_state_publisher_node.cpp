#include <math.h>

#include <ros/ros.h>
#include <sensor_msgs/JointState.h>
#include "easymile_ez10_canbus_msgs/Kinematics.h" 

struct WheelStatePublisher {
  WheelStatePublisher() {
    ros::NodeHandle nh;
    ros::NodeHandle pnh{"~"};

    // Read Ros Parameters
    pnh.param("wheel_radius", wheel_radius_, wheel_radius_);

    joint_state_pub_ = nh.advertise<sensor_msgs::JointState>("joint_states", 1);
    can_sub_ = nh.subscribe("canbus/kinematics", 1, &WheelStatePublisher::msgCallback, this);
    ROS_INFO_STREAM("Wheel State Startup");
  }

  ~WheelStatePublisher() = default;

  void msgCallback(const easymile_ez10_canbus_msgs::Kinematics::ConstPtr& kinemantics_msg) {
    if (last_msg_stamp_.isZero()) {
      // initializes dt=0 s.t. first iteration doesnt accumulate any rotation
      // (since we dont know the actual duration to accumulate over)
      last_msg_stamp_ = kinemantics_msg->header.stamp;
    }

    // Create and fill JointState
    sensor_msgs::JointState wheel_state;
    wheel_state.header = kinemantics_msg->header;

    double front_steering = kinemantics_msg->front_steering_angle;
    double rear_steering = kinemantics_msg->rear_steering_angle;

    double dt = (kinemantics_msg->header.stamp - last_msg_stamp_).toSec(); 
    accumulated_rotation_ += angular_velocity(kinemantics_msg->velocity) * dt;
    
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
                            /*     shock absorber,       steering, rotation around axle */
    wheel_state.position = {/*front left  =*/ 0.0, front_steering, accumulated_rotation_, 
                            /*front right =*/ 0.0, front_steering, accumulated_rotation_, 
                            /*rear  left  =*/ 0.0,  rear_steering, accumulated_rotation_, 
                            /*rear  right =*/ 0.0,  rear_steering, accumulated_rotation_};
    joint_state_pub_.publish(wheel_state);

    last_msg_stamp_ = kinemantics_msg->header.stamp;
  }

protected:
  double angular_velocity(double linear_velocity) {
    // linear_velocity = angular_velocity * r
    return linear_velocity / wheel_radius_;
  }

private:
  ros::Subscriber can_sub_;
  ros::Publisher joint_state_pub_;

  double accumulated_rotation_ = 0.0;
  ros::Time last_msg_stamp_;

  // Ros Parameters
  double wheel_radius_{0.317};
};


int main(int argc, char** argv) {
  ros::init(argc, argv, "easymile_ez10_wheel_state_publisher");

  WheelStatePublisher node;
  ros::spin();
}