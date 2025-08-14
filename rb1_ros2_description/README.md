# RB1 ROS 2 Description

## Introduction
The **rb1_ros2_description** package provides the URDF/Xacro model, configuration files, and simulation launch setup for the RB1 mobile robot in **ROS 2** with Gazebo Classic.  
It includes differential drive motion control and an elevator (lifting unit) controlled via `ros2_control`.  
This package allows you to spawn the RB1 robot in Gazebo, activate its controllers, and command both driving and lifting motions.

---

## Installation

### Prerequisites
Before using this package, make sure you have:
- **ROS 2 Galactic** installed
- **Gazebo 11** installed
- `gazebo_ros_pkgs` and `ros2_control` packages installed
- A working ROS 2 workspace (e.g., `~/ros2_ws`)

### Clone and build
```bash
cd ~/ros2_ws/src
git clone <your_repository_url> rb1_ros2_description
cd ~/ros2_ws
colcon build
source install/setup.bash
