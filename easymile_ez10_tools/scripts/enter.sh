#!/bin/sh

exec apptainer exec $1 ../lfs/ros-noetic bash src/easymile_ez10/easymile_ez10_tools/scripts/start.sh
