cmake_minimum_required(VERSION 3.0.2)
project(easymile_ez10_gui)

## Compile as C++11, supported in ROS Kinetic and newer
add_compile_options(-std=c++11)

## Find catkin macros and libraries
find_package(catkin REQUIRED COMPONENTS
  roscpp
  rviz
  std_srvs
  std_msgs
)

## Find Qt5
find_package(Qt5 REQUIRED COMPONENTS Widgets)
set(QT_LIBRARIES Qt5::Widgets)

catkin_package(
  LIBRARIES ${PROJECT_NAME}
  CATKIN_DEPENDS roscpp rviz std_srvs std_msgs
)

###########
## Build ##
###########

include_directories(
  include
  ${catkin_INCLUDE_DIRS}
)

## QT5 MOC
qt5_wrap_cpp(MOC_FILES
  src/control_panel.h
)

## Declare a C++ library
add_library(${PROJECT_NAME}
  src/control_panel.cpp
  ${MOC_FILES}
)

## Specify libraries to link
target_link_libraries(${PROJECT_NAME}
  ${catkin_LIBRARIES}
  ${QT_LIBRARIES}
)
