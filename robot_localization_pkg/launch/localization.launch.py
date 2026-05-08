#!/usr/bin/env python3

import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

from launch_ros.actions import Node


def generate_launch_description():

    # ============================================================
    # PATHS
    # ============================================================

    pkg_share = get_package_share_directory('your_package_name')

    default_map = os.path.join(
        pkg_share,
        'maps',
        'map.yaml'
    )

    default_params = os.path.join(
        pkg_share,
        'config',
        'nav2_params.yaml'
    )

    # ============================================================
    # LAUNCH ARGUMENTS
    # ============================================================

    map_yaml = LaunchConfiguration('map')
    params_file = LaunchConfiguration('params_file')
    use_sim_time = LaunchConfiguration('use_sim_time')

    declare_map = DeclareLaunchArgument(
        'map',
        default_value=default_map,
        description='Full path to map yaml file'
    )

    declare_params = DeclareLaunchArgument(
        'params_file',
        default_value=default_params,
        description='Full path to nav2 params file'
    )

    declare_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation clock'
    )

    # ============================================================
    # MAP SERVER
    # ============================================================

    map_server = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        output='screen',
        parameters=[
            {
                'yaml_filename': map_yaml,
                'use_sim_time': use_sim_time,
            }
        ]
    )

    # ============================================================
    # AMCL
    # ============================================================

    amcl = Node(
        package='nav2_amcl',
        executable='amcl',
        name='amcl',
        output='screen',
        parameters=[
            params_file,
            {
                'use_sim_time': use_sim_time,
            }
        ]
    )

    # ============================================================
    # LIFECYCLE MANAGER
    # ============================================================

    lifecycle_manager = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_localization',
        output='screen',
        parameters=[
            {
                'use_sim_time': use_sim_time,
                'autostart': True,
                'node_names': [
                    'map_server',
                    'amcl'
                ]
            }
        ]
    )

    # ============================================================
    # RVIZ (OPTIONAL)
    # ============================================================

    rviz_config = os.path.join(
        pkg_share,
        'rviz',
        'localization.rviz'
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config],
        parameters=[{
            'use_sim_time': use_sim_time
        }]
    )

    # ============================================================
    # LAUNCH DESCRIPTION
    # ============================================================

    return LaunchDescription([

        declare_map,
        declare_params,
        declare_sim_time,

        map_server,
        amcl,
        lifecycle_manager,

        rviz,
    ])