#include <math.h>
#include <Eigen/Core>

#include <ros/ros.h>
#include <geometry_msgs/TwistWithCovarianceStamped.h>
#include "easymile_ez10_canbus_msgs/Kinematics.h"

namespace easymile::ez10{

struct KinematicsToTwist {
  KinematicsToTwist() {
    ros::NodeHandle nh;
    ros::NodeHandle pnh{"~"};

    // Read Ros Parameters
    pnh.param("wheel_base", wheel_base_, wheel_base_);
    pnh.param("linear_variance", linear_var_, linear_var_);
    pnh.param("angular_variance", angular_var_, angular_var_);

    twist_pub_ = nh.advertise<geometry_msgs::TwistWithCovarianceStamped>("canbus/twist", 1);
    can_sub_ = nh.subscribe("canbus/kinematics", 1, &KinematicsToTwist::msgCallback, this);

    ROS_INFO_STREAM("[KineToTwist] Startup");
  }

  ~KinematicsToTwist() = default;

  void msgCallback(const easymile_ez10_canbus_msgs::Kinematics::ConstPtr& kinemantics_msg) {
    geometry_msgs::TwistWithCovarianceStamped twist;
    twist.header = kinemantics_msg->header;

    // Fill linear and angular velocity
    twist.twist.twist.linear.x = kinemantics_msg->velocity;
    twist.twist.twist.angular.z = kinemantics_msg->velocity / (wheel_base_ / tan(kinemantics_msg->front_steering_angle));
    // with corresponding uncertainties
    Eigen::Map<Eigen::Matrix<double, 6, 6>> covar{twist.twist.covariance.data()};
    covar(0, 0) = linear_var_;
    covar(5, 5) = angular_var_;

    twist_pub_.publish(twist);
  }

private:
  ros::Subscriber can_sub_;
  ros::Publisher twist_pub_;

  // Ros Parameters
  double wheel_base_{2.8};
  double linear_var_{0.002};
  double angular_var_{0.00007};
};

}


int main(int argc, char** argv) {
  ros::init(argc, argv, "easymile_ez10_kinematics_to_twist");

  easymile::ez10::KinematicsToTwist node;
  ros::spin();
}