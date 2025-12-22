#include <mutex>
#include <random>
#include <string>

#include <ros/ros.h>

#include <Eigen/Core>

#include <tf2_eigen/tf2_eigen.h>
#include <tf2_geometry_msgs/tf2_geometry_msgs.h>
#include <tf2_ros/transform_broadcaster.h>

#include "easymile_ez10_canbus_msgs/Kinematics.h"
#include <geometry_msgs/PoseArray.h>
#include <nav_msgs/Odometry.h>

using Eigen::RowMajor;
// Using 6 dim Pose s.t. Covariance Matrix is already in the correct shape
using Pose = Eigen::Matrix<double, 6, 1>;
using Poses = Eigen::Matrix<double, Eigen::Dynamic, Eigen::Dynamic, RowMajor>;
using Covariance6d = Eigen::Matrix<double, 6, 6, RowMajor>;
// However, the x,y,theta lookup becomes a little more tedious
constexpr size_t x = 0, y = 1, z = 2, theta = 5;

struct Odometry {
  Odometry() {
    ros::NodeHandle nh;
    ros::NodeHandle pnh{"~"};

    pnh.param("odom_frame", odom_frame_, odom_frame_);
    pnh.param("base_frame", base_frame_, base_frame_);
    pnh.param("publish_odom_tf", publish_odom_tf_, publish_odom_tf_);

    pnh.param("wheel_base", wheel_base_, wheel_base_);
    pnh.param("linear_var", linear_var_, linear_var_);
    pnh.param("angular_var", angular_var_, angular_var_);
    // Since we cant move horizontally or vertically, thats also information
    pnh.param("horizontal_var", horizontal_var_, horizontal_var_);
    pnh.param("vertical_var", vertical_var_, vertical_var_);

    pnh.param("num_hypothesis", num_hypothesis_, num_hypothesis_);

    // initialize header constants
    hdr_.frame_id = odom_frame_;
    // initiate timestamp book-keeping
    last_time_ = ros::Time(0);

    pose_ = Pose::Zero();
    // TODO: I'm implementing this naiively - ideally, we would propagate the
    // uncertainty with simple linear algebra and avoid costly sampling
    poses_ = Poses::Zero(num_hypothesis_, 6);
    // TODO: furthermore, the distribution should change with velocity
    // currently, this drifts even in stand-still ...
    linear_ = std::normal_distribution<double>(0, std::sqrt(linear_var_));
    angular_ = std::normal_distribution<double>(0, std::sqrt(angular_var_));

    // initiate subscribing / publishing objects
    odom_pub_ = nh.advertise<nav_msgs::Odometry>("odom", 10);

    // Visualize Uncertainty Assoziated in Odometry Estimate
    swarm_pub_ = nh.advertise<geometry_msgs::PoseArray>("odom_swarm", 10);

    // Subscribe to canbus/Kinematics Messages
    kine_sub_ =
        nh.subscribe("canbus/kinematics", 10, &Odometry::msgCallback, this);
  }

  ~Odometry() = default;

  void msgCallback(
      const easymile_ez10_canbus_msgs::Kinematics::ConstPtr &kinematics_msg) {

    // uninitialized upon first callback
    if (last_time_.isZero()) {
      last_time_ = kinematics_msg->header.stamp;
      return;
    }

    auto [linear_velocity, angular_velocity] = to_velocity(*kinematics_msg);

    // Calculate the time delta for which current velocities are applicable
    double dt = (kinematics_msg->header.stamp - last_time_).toSec();
    updateHeader(kinematics_msg->header.stamp);

    // Integrate position through velocities * dt
    accumulate(linear_velocity, angular_velocity, dt);

    if (publish_odom_tf_)
      odom_broadcaster_.sendTransform(createTransform());
    odom_pub_.publish(createOdometry(linear_velocity, angular_velocity));
    swarm_pub_.publish(createPoseArray());

    // refresh last timestamp
    last_time_ = kinematics_msg->header.stamp;
  }

protected:
  std::tuple<double, double>
  to_velocity(const easymile_ez10_canbus_msgs::Kinematics &kine) {
    double linear_velocity = kine.velocity;
    // Double Ackermann Odometry implemented by halving vehicles wheel-base [m]
    // TODO: for uncertainty propagation: tan is essentially linear in +/- 20°
    double angular_part = (0.5 * wheel_base_ / tan(kine.front_steering_angle));
    return std::make_tuple(linear_velocity, linear_velocity / angular_part);
  }

  void updateHeader(const ros::Time &now) {
    hdr_.seq += 1;
    hdr_.stamp = now;
  }

  void accumulate(double linear_velocity, const double angular_velocity,
                  double dt) {

    pose_(x) += linear_velocity * cos(pose_(theta)) * dt;
    pose_(y) += linear_velocity * sin(pose_(theta)) * dt;
    pose_(theta) += angular_velocity * dt;

    // NOTE: fancy c++ iteration only with Eigen3.4 (currently on 3.3)
    // fancy iteration aka: for (const auto& pose : poses_) ...
    for (Eigen::Index r = 0; r < poses_.rows(); ++r) {
      double velx = linear_velocity + linear_(gen_);
      double omega = angular_velocity + angular_(gen_);

      // derive new position based on current velocities and old position
      // Pose is [x, y, 0, 0, 0, theta] = [position and rotation around z]
      poses_(r, x) += velx * cos(poses_(r, theta)) * dt;
      poses_(r, y) += velx * sin(poses_(r, theta)) * dt;
      poses_(r, theta) += omega * dt;
    }
  }

  auto createQuaternionMsgFromYaw(double yaw) {
    tf2::Quaternion q;
    q.setRPY(0, 0, yaw);
    return tf2::toMsg(q);
  }

  Covariance6d computeCovariance() {
    auto centered = poses_.rowwise() - pose_.transpose();
    return (centered.adjoint() * centered) / double(poses_.rows() - 1);
  }

  geometry_msgs::TransformStamped createTransform() {
    geometry_msgs::TransformStamped tf;

    tf.header = hdr_;
    tf.child_frame_id = base_frame_;

    tf.transform.translation.x = pose_(x);
    tf.transform.translation.y = pose_(y);
    tf.transform.rotation = createQuaternionMsgFromYaw(pose_(theta));

    return tf;
  }

  nav_msgs::Odometry createOdometry(double linear_velocity,
                                    double angular_velocity) {
    nav_msgs::Odometry odom;
    odom.header = hdr_;
    odom.child_frame_id = base_frame_;

    // // Set position
    // odom.pose.pose.position.x = pose_(x);
    // odom.pose.pose.position.y = pose_(y);
    // odom.pose.pose.orientation = createQuaternionMsgFromYaw(pose_(theta));

    // set velocities
    odom.twist.twist.linear.x = linear_velocity;
    odom.twist.twist.angular.z = angular_velocity;

    {
      // TODO: estimate uncertainty of linear and angular velocities
      // odom.twist.covariance.resize(36); // already a fixed size array<36>
      Eigen::Map<Covariance6d> covar{odom.twist.covariance.data()};
      covar(x, x) = linear_var_;
      covar(y, y) = horizontal_var_;
      covar(z, z) = vertical_var_;
      covar(3, 3) = 1e7; // unmeasured
      covar(4, 4) = 1e7; // unmeasured
      covar(theta, theta) = angular_var_;
    }

    // {
    //   auto covar = computeCovariance();
    //   // ROS_INFO_STREAM_THROTTLE(1, "Covariance: \n" << covar);
    //   // All the RowMajor for this: simple memcopy from Eigen to RosMessage
    //   std::memcpy(/*dest=*/odom.pose.covariance.data(), /*src=*/covar.data(),
    //               /*bytes=*/covar.size() * sizeof(double));
    // }

    return odom;
  }

  geometry_msgs::PoseArray createPoseArray() {
    geometry_msgs::PoseArray pa;
    pa.header = hdr_;

    for (Eigen::Index r = 0; r < poses_.rows(); ++r) {
      geometry_msgs::Pose p;
      p.position.x = poses_(r, x);
      p.position.y = poses_(r, y);
      p.orientation = createQuaternionMsgFromYaw(poses_(r, theta));
      pa.poses.push_back(p);
    }

    return pa;
  }

private:
  // Primary In- and Outputs
  ros::Subscriber kine_sub_;
  ros::Publisher odom_pub_;
  tf2_ros::TransformBroadcaster odom_broadcaster_;

  // Accumulated position = velocity * dtime
  Eigen::Matrix<double, 6, 1> pose_;
  ros::Time last_time_;

  // "Unscented" Odometry Uncertainty
  // TODO: could derive analytically - but isnt a priority currently.
  // Hence, just sample and propagate a swarm of hypothesis from which
  // the PoseCovariance can be estimated emprically
  Poses poses_;
  ros::Publisher swarm_pub_;

  // ROS Parameters
  std_msgs::Header hdr_;
  std::string odom_frame_{"odom"};
  std::string base_frame_{"base_footprint"};
  bool publish_odom_tf_{true};
  double wheel_base_{2.8};

  // Velocity Uncertainty
  double linear_var_{0.0002};
  double angular_var_{0.0001};
  // within the local odom frame, we know that
  // we didnt move horizontally or vertically
  double horizontal_var_{0.00001};
  double vertical_var_{0.00001};
  int num_hypothesis_{500};
  // Determined via Sampling
  std::random_device rd_{};
  std::mt19937 gen_{rd_()};
  std::normal_distribution<double> linear_;
  std::normal_distribution<double> angular_;
};

int main(int argc, char **argv) {
  ros::init(argc, argv, "easymile_ez10_odometry");

  Odometry node;
  ros::spin();
}
