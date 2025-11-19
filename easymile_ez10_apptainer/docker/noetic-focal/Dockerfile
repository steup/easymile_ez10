# docker build --tag=aula-noetic-focal .
# apptainer build aula-noetic-focal.sif docker-daemon://aula-noetic-focal:latest
FROM osrf/ros:noetic-desktop-full-focal@sha256:f138c82f326f179e8510eb03f40ee7ccaf16538e5577ab8550af74c4e12616de

ARG DEBIAN_FRONTEND=noninteractive
ARG INSTALL_DIRECTORY=/usr

ENV DISABLE_ROS1_EOL_WARNINGS=True

# Update Base System
RUN apt update && apt upgrade -y && apt autoremove -y && rm -rf /var/lib/apt/lists/*

# Install Basic Tools
RUN apt update && apt install -y curl wget git git-lfs build-essential python-is-python3 && rm -rf /var/lib/apt/lists/*


# # Open3D requires a newer CMake version
# RUN wget https://github.com/Kitware/CMake/releases/download/v3.24.0/cmake-3.24.0.tar.gz && \
#     tar -xzf cmake-3.24.0.tar.gz && \
#     cd cmake-3.24.0 && \
#     ./bootstrap --prefix=/usr && \
#     make -j $(nproc) install && \
#     cd .. && \
#     rm -rf cmake-3.24.0 cmake-3.24.0.tar.gz

# # Open3D
# # Todo: include cuda -DBUILD_CUDA_MODULE=ON
# WORKDIR /tmp
# RUN git clone --recursive https://github.com/isl-org/Open3D -b v0.19.0 && \
#     cd Open3D && \
#     bash util/install_deps_ubuntu.sh assume-yes && \
#     mkdir build && \
#     cd build && \
#     cmake -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr/local .. && \
#     make -j $(nproc) install && \
#     cd /tmp && \
#     rm -rf Open3D

# User facing tools (last s.t. rebuilds are quick)
RUN apt update && apt install -y nano vim tmux && rm -rf /var/lib/apt/lists/*

# Install ROS Base Packages
RUN apt update && apt install -y \
        ros-noetic-image-proc \
        ros-noetic-cv-bridge \
        ros-noetic-image-transport \
        ros-noetic-image-geometry \
        ros-noetic-laser-geometry \
        ros-noetic-pcl-ros \
        ros-noetic-velodyne-pointcloud \
        ros-noetic-ddynamic-reconfigure \
        python3-catkin-tools \
    && rm -rf /var/lib/apt/lists/*

RUN apt update && apt install -y parallel python3-tqdm && rm -rf /var/lib/apt/lists/*