from launch import LaunchDescription
from launch.actions import ExecuteProcess, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource, AnyLaunchDescriptionSource
from launch_ros.actions import Node
import os

from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    # Rutas a paquetes necesarios
    robot_description_pkg = get_package_share_directory('robot_description')
    sllidar_pkg = get_package_share_directory('sllidar_ros2')
    rosbridge_pkg = get_package_share_directory('rosbridge_server')

    return LaunchDescription([
        # Agente micro-ROS
        ExecuteProcess(
            cmd=['ros2', 'run', 'micro_ros_agent', 'micro_ros_agent', 'udp4', '--port', '8888'],
            output='screen'
        ),

        # Visualización del URDF en RViz
       # IncludeLaunchDescription(
       #     PythonLaunchDescriptionSource(
       #         os.path.join(robot_description_pkg, 'launch', 'display.launch.py')
       #     )
       # ),

        # LiDAR SLLIDAR S2
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(sllidar_pkg, 'launch', 'sllidar_s2_launch.py')
            )
        ),

        # Nodo de Odometría
        Node(
            package='robot_odometry',
            executable='odometry',
            name='odometry_node',
            output='screen'
        ),

        # Servidor WebSocket de rosbridge (archivo XML)
        IncludeLaunchDescription(
            AnyLaunchDescriptionSource(
                os.path.join(rosbridge_pkg, 'launch', 'rosbridge_websocket_launch.xml')
            )
        ),

        # Algoritmo de navegación
        #ExecuteProcess(
        #    cmd=['ros2', 'run', 'control_robot', 'algoritmo_de_navegacion.py'],
        #    output='screen'
        #),
    ])
