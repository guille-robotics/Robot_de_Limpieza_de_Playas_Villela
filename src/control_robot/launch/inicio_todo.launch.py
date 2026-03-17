#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Launch file para ROS2 Humble que agrupa:
 - joystick (robot_joy)
 - multiplexer de control (bringup_mux)
 - nodo de control fixed (villela_fixed.py)
 - interfaz gráfica (gui9.py)
"""
import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
from launch_ros.actions import Node


def generate_launch_description():
    # Incluir launch de robot_joy
    joy_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('robot_joy'),
                'launch',
                'start_joy.launch.py'
            )
        )
    )

    # Incluir launch de bringup_mux de control_robot
    mux_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('control_robot'),
                'launch',
                'bringup_mux.launch.py'
            )
        )
    )

    # Nodo de control fijo (villela_fixed.py)
    villela_node = Node(
        package='control_robot',
        executable='villela_fixed.py',
        name='villela_fixed',
        output='screen'
    )

    # Nodo de interfaz gráfica (gui9.py)
    gui_node = Node(
        package='control_robot',
        executable='gui9.py',
        name='gui9',
        output='screen'
    )

    return LaunchDescription([
        joy_launch,
        mux_launch,
        villela_node,
        gui_node,
    ])

