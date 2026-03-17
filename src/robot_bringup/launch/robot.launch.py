# Create launcher for robot
import launch
from launch import LaunchDescription
from launch_ros.actions import Node
import launch_ros.actions
import os
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    #launch robot_localization
    robot_localization = launch_ros.actions.Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node',
        output='screen',
        parameters=[os.path.join(get_package_share_directory('robot_bringup'), 'params', 'ekf.yaml')],
    )

    
    # launch slam_toolbox without odometry data and only laser data
    slam_toolbox = launch_ros.actions.Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        output='screen',
        parameters=[{
            'use_sim_time': False,
            'base_frame': 'base_link',
            'odom_frame': 'odom',
            'map_frame': 'map',
            'laser_frame': 'base_laser',
        }
        ],
    )

    # launch rviz2 for visualization slam_toolbox
    rviz2 = launch_ros.actions.Node(
        package='rviz2', # rviz2 is a package in ros2 humble
        executable='rviz2', # rviz2 is a executable in ros2 humble 
        name='rviz2', # name of the node 
        output='screen', # output of the node
        # open with display tf and map


    )
    # transform static tf from base_link to imu_link
    static_tf_laser = launch_ros.actions.Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_transform_publisher',
        output='screen',
        arguments=['0.0', '0.0', '0.05', '0', '0', '0', 'base_link', 'base_laser'],
    )

    

    #return launch description
    return LaunchDescription([
        launch.actions.DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation (Gazebo) clock if true'),
        robot_localization,
        slam_toolbox,
        #static_tf_laser,
        rviz2,

    ])
