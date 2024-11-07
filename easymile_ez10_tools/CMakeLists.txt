cmake_minimum_required(VERSION 3.0.0)
project(easymile_ez10_tools)
find_package(catkin REQUIRED)
catkin_package()

install(DIRECTORY config scripts DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION})
