# Easymile EZ10 Main Package

This package contains all our software required to start and simulate the Shuttle.

## Quick Start

As a quick introduction to demonstrating the shuttle, you'll probably only need to know this:

```bash
roslaunch easymile_ez10_demo testfeld.launch
```

This file launches the whole stack, including shuttle nodes on multiple computers, all sensors, localization, navigation and some gui.

If you're somewhere else and just want to show the shuttle and its sensors:

```bash
roslaunch easymile_ez10_demo colorized.launch
```

## Introduction

As a more thorough introduction, lets break down the individual components:

### easymile_ez10

Barebones shuttle repository that combines and launches all the nodes to operate the shuttle:

- launches the canbus-handler and ros-interface
- launches a robot model + state publisher
- launches all sensors (multiple lidars, cameras, imu, gps, ...)
- fuses sensors (lidar + lidar, lidar + camera, EKF)

```bash
rosaunch easymile_ez10 shuttle.launch
```

This produces an 'passive' state of the shuttle: all components are running and publishing data, but there isnt much logic in terms of localization or navigation happening.

### easymile_ez10_apptainer

This package builds the software environment required by our workspace. Its using docker and a Dockerfile as build-time and converts the docker-container into an apptainer.sif to utilize their more user-friendly runtime.

```bash
cd easymile_ez10_apptainer/docker/noetic-focal
# inspect the build instructions yourself:
head -2 Dockerfile
# yields:
docker build --tag=aula-noetic-focal .
apptainer build aula-noetic-focal.sif docker-daemon://aula-noetic-focal:latest
# then run via:
apptainer run aula-noetic-focal.sif
# the EOL ros-noetic installation will be sourced for you.
# But, you'll still need to source your workspaces. Eg.:
source Automile/catkin_ws/devel/setup.bash
```

### easymile_ez10_battery_state

While most of the vehicle information arrives via the canbus to the 'nda-pc' (the small industrial computer behind the front panel), the battery pack information (voltage, state of charge) arrive on the 'nav-pc' (the blue industrial / gpu computer in the passenger cabin on the left hand side). This package receives the messages on the canbus and forwards them as ros messages.

### easymile_ez10_canbus_msgs

Contains a highlevel, generic interface between ROS code and the shuttles can bus. Most messages are somewhat informative.
Of particular interest are the **Kinematics.msg**, which is used to publish the shuttle's odometry information and the **ControlSignals.msg**, which is used on the nda-pc to drive the shuttel.

### easymile_ez10_demo

This demonstrations package is (currently) the most high-level package. It offers multiple scenarios:

- speicher
- testfeld

which start the shuttle, set map names and various other parameters and launch the corresponding localization (and for the testfeld also the navigation) stack.

### easymile_ez10_description

This subpackage contains the robot model and sensor calibration.

### easymile_ez10_gazebo

Gazebo Simulation of the easymile Shuttle.

### easymile_ez10_gps

Sensor-Stack of the GPS System

### easymile_ez10_nav

The configuration and launchfiles of the ros 'builtin' navigation stack.

### easymile_ez10_odometry

Translates the *Kinematics.msg* together with information about the shuttle drive-train geometry into linear and angular velocity and accumulates these into a odometry transformation.

### easymile_ez10_tools

Collection of (mostly legacy) easymile shuttle tools.

### easymile_ez10_wheel_state_publisher

Translates the *Kinematics.msg* into angles of the shuttle joints. In particular the

- steering angle
- suspension and
- rotation

of the shuttles wheels.

