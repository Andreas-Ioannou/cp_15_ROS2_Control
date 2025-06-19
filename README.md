# The cp15_auxiliary_files repository

## Description

This respository contains files required by the checkpoint Nr 15 project.
Students must clone this respository into their ros2_ws workspace as instructed by the project.
##


# RB1 ROS 2 Description

The `rb1_ros2_description` package provides a complete robot description and simulation environment for the RB1 mobile robot. It is designed for use with the Gazebo simulator and integrates with ROS 2 Control to enable realistic differential drive mobility and actuation of the robot's lifting unit. This package is ideal for research, education, and development involving mobile manipulation and ROS 2-based robotic systems.

---

## Installation Instructions

### Prerequisites

Ensure the following dependencies are installed on your system:

* ROS 2 Galactic (or newer)
* Gazebo 11 (or compatible)
* ROS 2 Control and related controllers

Install required packages:

```bash
sudo apt install \
  ros-galactic-ros2-control \
  ros-galactic-ros2-controllers \
  ros-galactic-gazebo-ros-pkgs \
  ros-galactic-gazebo-ros2-control
```

### Cloning and Building the Package

```bash
cd ~/ros2_ws/src

git clone <repository_url> rb1_ros2_description

cd ~/ros2_ws
colcon build --packages-select rb1_ros2_description
source install/setup.bash
```

---

## Getting Started

To launch the simulation in Gazebo with the RB1 robot:

```bash
ros2 launch rb1_ros2_description rb1_ros2_xacro.launch.py
```

This command will:

* Start Gazebo
* Spawn the RB1 robot
* Load robot state publisher
* Launch ROS 2 control and controllers

---

## Controller Activation

Controllers can be activated automatically from the launch file. To manually spawn them:

```bash
ros2 run controller_manager spawner joint_state_broadcaster --controller-manager /controller_manager
ros2 run controller_manager spawner rb1_base_controller --controller-manager /controller_manager
ros2 run controller_manager spawner elevator_position_controller --controller-manager /controller_manager
```

Check the status of controllers:

```bash
ros2 control list_controllers
```

Expected output:

```
joint_state_broadcaster [active]
rb1_base_controller [active]
elevator_position_controller [active]
```

---

## Moving the Robot's Lifting Unit

The lifting unit is controlled via the `elevator_position_controller`, which is a `ForwardCommandController` managing the `robot_elevator_platform_joint`.

To move the lifting platform:

```bash
ros2 topic pub /elevator_position_controller/commands std_msgs/msg/Float64 "data: 0.02"
```

**Valid range:**

* Lower limit: `0.0`
* Upper limit: `0.034`

Example:

* To raise the lift to the top:

  ```bash
  ros2 topic pub /elevator_position_controller/commands std_msgs/msg/Float64 "data: 0.034"
  ```
* To lower it fully:

  ```bash
  ros2 topic pub /elevator_position_controller/commands std_msgs/msg/Float64 "data: 0.0"
  ```

Monitor joint states:

```bash
ros2 topic echo /joint_states
```

---

## Notes

* Ensure the joint names match exactly with those declared in the URDF (`robot_elevator_platform_joint`).
* Confirm that the controller type and interfaces match those defined in your `rb1_controller.yaml` file.
* For best results, ensure Gazebo and ROS 2 clocks are synchronized (`/use_sim_time: true`).

---

## Maintainers

For support, contributions, or feedback, please contact the development team or open an issue on the project repository.

---
