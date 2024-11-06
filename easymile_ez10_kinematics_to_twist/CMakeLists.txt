cmake_minimum_required(VERSION 3.0.2)
project(easymile_ez10_kinematics_to_twist)

## Find catkin macros and libraries
## if COMPONENTS list like find_package(catkin REQUIRED COMPONENTS xyz)
## is used, also find other catkin packages
find_package(catkin REQUIRED COMPONENTS
  roscpp
  easymile_ez10_canbus_msgs
)

find_package(Eigen3 REQUIRED)

###########
## Build ##
###########

## Specify additional locations of header files
## Your package locations should be listed before other locations
include_directories(
# include
  ${catkin_INCLUDE_DIRS}
)

add_executable(kinematics_to_twist_node src/kinematics_to_twist.cpp)
target_link_libraries(kinematics_to_twist_node
  ${catkin_LIBRARIES}
  Eigen3::Eigen
)