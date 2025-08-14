#!/usr/bin/env python3
import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, RegisterEventHandler, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.event_handlers import OnProcessExit
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.descriptions import ParameterValue
from ament_index_python.packages import get_package_share_directory, get_package_prefix


def generate_launch_description():
    # Package + paths
    pkg_desc = "rb1_ros2_description"
    share_desc = get_package_share_directory(pkg_desc)
    install_prefix = get_package_prefix(pkg_desc)

    xacro_file = os.path.join(share_desc, "xacro", "rb1_ros2_base.urdf.xacro")
    controller_config = os.path.join(share_desc, "config", "rb1_controller.yaml")
    models_path = os.path.join(share_desc, "models")

    # Gazebo env (models + plugins)
    gz_model_path = f"{install_prefix}/share:{models_path}"
    if "GAZEBO_MODEL_PATH" in os.environ:
        os.environ["GAZEBO_MODEL_PATH"] = os.environ["GAZEBO_MODEL_PATH"] + ":" + gz_model_path
    else:
        os.environ["GAZEBO_MODEL_PATH"] = gz_model_path

    if "GAZEBO_PLUGIN_PATH" in os.environ:
        os.environ["GAZEBO_PLUGIN_PATH"] = os.environ["GAZEBO_PLUGIN_PATH"] + ":" + f"{install_prefix}/lib"
    else:
        os.environ["GAZEBO_PLUGIN_PATH"] = f"{install_prefix}/lib"

    print("GAZEBO_MODEL_PATH==", os.environ["GAZEBO_MODEL_PATH"])
    print("GAZEBO_PLUGIN_PATH==", os.environ["GAZEBO_PLUGIN_PATH"])

    # Single source of truth for robot_description (GLOBAL, not namespaced)
    robot_description = {
        "robot_description": ParameterValue(
            Command(["xacro ", xacro_file, " ", "robot_name:=", "rb1_robot"]),
            value_type=str,
        )
    }

    # Gazebo (Galactic uses 'paused', not 'pause')
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            [os.path.join(get_package_share_directory("gazebo_ros"), "launch", "gazebo.launch.py")]
        ),
        launch_arguments={"verbose": "false", "paused": "false"}.items(),
    )

    # Global robot_state_publisher so gazebo_ros2_control can find its service
    rsp = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        name="robot_state_publisher",
        output="screen",
        parameters=[robot_description],
    )

    # Spawn the entity in Gazebo (reads from /robot_description)
    spawn = Node(
        package="gazebo_ros",
        executable="spawn_entity.py",
        output="screen",
        arguments=[
            "-entity", "rb1_robot",
            "-x", "0", "-y", "0", "-z", "0",
            "-topic", "/robot_description",
        ],
    )

    # Controller spawners (controller_manager is provided by gazebo_ros2_control inside Gazebo)
    # NOTE: If your spawner supports it on Galactic, you can append:
    #   "--controller-manager-timeout", "120"
    jsb = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster", "--controller-manager", "/controller_manager"],
        output="screen",
    )
    base = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["rb1_base_controller", "--controller-manager", "/controller_manager"],
        output="screen",
    )
    elevator = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["elevator_position_controller", "--controller-manager", "/controller_manager"],
        output="screen",
    )

    # Fire spawners AFTER spawn_entity.py exits, with an additional grace delay
    # Your logs show controller_manager appears ~38s later; start with 40.0s and tune as needed.
    delayed_spawners = TimerAction(period=50.0, actions=[jsb, base, elevator])

    after_spawn = RegisterEventHandler(
        OnProcessExit(
            target_action=spawn,
            on_exit=[delayed_spawners],
        )
    )

    return LaunchDescription([
        gazebo,
        rsp,
        spawn,
        after_spawn,
    ])
