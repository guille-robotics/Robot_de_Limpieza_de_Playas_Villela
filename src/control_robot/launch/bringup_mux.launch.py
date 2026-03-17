from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    pkg_share = get_package_share_directory('control_robot')   # ← SOLO esto
    cfg_path = os.path.join(pkg_share, 'config', 'twist_mux.yaml')

    twist_mux_node = Node(
        package='twist_mux',
        executable='twist_mux',
        name='twist_mux',
        output='screen',
        parameters=[cfg_path],
        remappings=[
            ('cmd_vel_out', 'cmd_vel')  # <--- ¡Remapeo correcto!
        ]
    )


    villela_node = Node(
        package='control_robot',
        executable='villela_fixed.py',     # entry-point de setup.py
        name='villela_controller',
        output='screen')

    gui_node = Node(
        package='control_robot',
        executable='gui9.py',    # entry-point
        name='navigation_gui_node',
        output='screen')

    #return LaunchDescription([twist_mux_node, villela_node, gui_node])
    return LaunchDescription([twist_mux_node])

