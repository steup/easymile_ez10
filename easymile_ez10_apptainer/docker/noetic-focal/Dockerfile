# docker build --tag=aula-noetic-focal .
# apptainer build aula-noetic-focal.sif docker-daemon://aula-noetic-focal:latest
FROM osrf/ros:noetic-desktop-full-focal@sha256:f138c82f326f179e8510eb03f40ee7ccaf16538e5577ab8550af74c4e12616de

ARG DEBIAN_FRONTEND=noninteractive
ARG INSTALL_DIRECTORY=/usr

ENV DISABLE_ROS1_EOL_WARNINGS=True

# Update Base System
RUN apt update \
 && apt upgrade -y \
 && apt autoremove -y \
 && rm -rf /var/lib/apt/lists/*

# Install Basic Tools
RUN apt update \
 && apt install -y \
        curl \
        wget \
        git \
        git-lfs \
        build-essential \
        python-is-python3 \
        python3-tqdm \
        unzip \
        parallel \
 && rm -rf /var/lib/apt/lists/*


# Open3D requires a newer CMake version
WORKDIR /tmp
RUN wget https://github.com/Kitware/CMake/releases/download/v3.24.0/cmake-3.24.0.tar.gz \
 && tar -xzf cmake-3.24.0.tar.gz \
 && cd cmake-3.24.0 \
 && ./bootstrap --prefix=/usr \
 && make -j $(nproc) install \
 && cd .. \
 && rm -rf cmake-3.24.0 cmake-3.24.0.tar.gz

# Open3D
# Todo: include cuda -DBUILD_CUDA_MODULE=ON
WORKDIR /tmp
RUN git clone --recursive https://github.com/isl-org/Open3D -b v0.19.0 \
 && cd Open3D \
 && bash util/install_deps_ubuntu.sh assume-yes \
 && mkdir build \
 && cd build \
 && cmake -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr/local .. \
 && make -j $(nproc) install \
 && cd /tmp \
 && rm -rf Open3D


# Install Pylon SDK (for Basler Cameras)
# Install pylon dependencies
WORKDIR /tmp
RUN apt update \
 && apt install -y \
        libxcb-cursor0 \
 && rm -rf /var/lib/apt/lists/*

# Install Pylon SDK 6.2
RUN curl -fsSL https://downloads-ctf.baslerweb.com/dg51pdwahxgw/5nWrW30d8G6hcYjhEzP9Dj/748c883b1ee8361d2369dde173e72a42/pylon_6.2.0.21487-deb0_amd64.deb -o /tmp/pylon.deb \
 && dpkg -i /tmp/pylon.deb \
 && rm /tmp/pylon.deb

# Install PyTorch (Cuda / C++)
# Install LibTorch (CPU)
WORKDIR /opt
RUN wget https://download.pytorch.org/libtorch/cpu/libtorch-shared-with-deps-2.9.1%2Bcpu.zip \
    && unzip libtorch-shared-with-deps-2.9.1+cpu.zip \
    && rm libtorch-shared-with-deps-2.9.1+cpu.zip

# Make LibTorch discoverable by CMake
ENV CMAKE_PREFIX_PATH=/opt/libtorch
ENV LD_LIBRARY_PATH=/opt/libtorch/lib:$LD_LIBRARY_PATH

# Install non-ROS dependencies
RUN apt update \
 && apt install -y \
        python3-catkin-tools \
        libgeographic-dev \
 && rm -rf /var/lib/apt/lists/*

# Install ROS Base Packages
RUN apt update \
 && apt install -y \
        # Localization
        ros-noetic-amcl \
        ros-noetic-ackermann-msgs \
        ros-noetic-robot-localization \
        # IMU
        # ros-noetic-xsens-mti-driver \
        ros-noetic-imu-filter-madgwick \
        ros-noetic-imu-tools \
        # GPS
        ros-noetic-rtcm-msgs \
        ros-noetic-nmea-msgs \
        ros-noetic-mavros-msgs \
        # Image Processing
        ros-noetic-image-proc \
        ros-noetic-cv-bridge \
        ros-noetic-image-transport \
        ros-noetic-image-geometry \
        # Lidar Processing
        ros-noetic-laser-geometry \
        ros-noetic-pcl-ros \
        ros-noetic-velodyne-pointcloud \
        ros-noetic-ddynamic-reconfigure \
        # the sick-scan-xd pkg is outdated unfortunately (only 3.6.0)
        # In that version, the mesh paths in the urdf are broken
        # ros-noetic-sick-scan-xd \
 && rm -rf /var/lib/apt/lists/*


# User facing tools (last s.t. rebuilds are quick)
RUN apt update \
 && apt install -y \
        nano \
        vim \
        tmux \
&& rm -rf /var/lib/apt/lists/*
