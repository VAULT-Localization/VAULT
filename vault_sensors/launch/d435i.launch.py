# Copyright (C) 2023 Miguel Ángel González Santamarta

# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.

# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.


import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument


def generate_launch_description():

    namespace = LaunchConfiguration("namespace")
    namespace_cmd = DeclareLaunchArgument(
        "namespace", default_value="vault", description="Vault namespace"
    )

    enable_imu = LaunchConfiguration("enable_imu")
    enable_imu_cmd = DeclareLaunchArgument(
        "enable_imu",
        default_value="True",
        description="Whether to enable D435i gyro and accel streams",
    )

    unite_imu_method = LaunchConfiguration("unite_imu_method")
    unite_imu_method_cmd = DeclareLaunchArgument(
        "unite_imu_method",
        default_value="linear_interpolation",
        description=(
            "How to merge gyro and accel into the imu topic "
            "[copy|linear_interpolation] (r/3.2.3 only accepts these values)"
        ),
    )

    enable_infra = LaunchConfiguration("enable_infra")
    enable_infra_cmd = DeclareLaunchArgument(
        "enable_infra",
        default_value="False",
        description="Whether to enable D435i infra streams",
    )

    enable_pointcloud = LaunchConfiguration("enable_pointcloud")
    enable_pointcloud_cmd = DeclareLaunchArgument(
        "enable_pointcloud",
        default_value="False",
        description="Whether to enable D435i pointcloud",
    )

    realsense_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("vault_sensors"), "launch", "rs.launch.py"
            )
        ),
        launch_arguments={
            "node_namespace": [namespace, "/d435i"],
            "node_name": "d435i_node",
            "camera_name": [namespace, "_d435i"],
            # This realsense-ros version derives frame IDs from the node
            # namespace ("/vault/d435i" -> "vaultd435i"), so override them to
            # match the frames published by robot_state_publisher (URDF).
            "base_frame_id": [namespace, "_d435i_link"],
            "depth_frame_id": [namespace, "_d435i_depth_frame"],
            "depth_optical_frame_id": [namespace, "_d435i_depth_optical_frame"],
            "color_frame_id": [namespace, "_d435i_color_frame"],
            "color_optical_frame_id": [namespace, "_d435i_color_optical_frame"],
            "infra1_frame_id": [namespace, "_d435i_infra1_frame"],
            "infra1_optical_frame_id": [namespace, "_d435i_infra1_optical_frame"],
            "infra2_frame_id": [namespace, "_d435i_infra2_frame"],
            "infra2_optical_frame_id": [namespace, "_d435i_infra2_optical_frame"],
            "accel_frame_id": [namespace, "_d435i_accel_frame"],
            "accel_optical_frame_id": [namespace, "_d435i_accel_optical_frame"],
            "gyro_frame_id": [namespace, "_d435i_gyro_frame"],
            "gyro_optical_frame_id": [namespace, "_d435i_gyro_optical_frame"],
            "imu_optical_frame_id": [namespace, "_d435i_imu_optical_frame"],
            "device_type": "d435i",
            # Video streams (D435i: 640x480 @ 30 Hz for color, depth and infra)
            "enable_color": "true",
            "color_width": "640",
            "color_height": "480",
            "color_fps": "30.0",
            "enable_depth": "true",
            "depth_width": "640",
            "depth_height": "480",
            "depth_fps": "30.0",
            "enable_infra1": enable_infra,
            "enable_infra2": enable_infra,
            "infra_width": "640",
            "infra_height": "480",
            "infra_fps": "30.0",
            "infra_rgb": "false",
            # Streams not available on the D435i
            "enable_fisheye1": "false",
            "enable_fisheye2": "false",
            "enable_confidence": "false",
            "enable_pose": "false",
            # Depth processing
            "align_depth": "true",
            "enable_pointcloud": enable_pointcloud,
            "enable_sync": "true",
            "clip_distance": "-2.0",
            # IMU: gyro + accel are merged into <namespace>/d435i/imu.
            # r/3.2.3 declares unite_imu_method as a string; newer
            # realsense-ros releases (>= 4.56) use int 0/1/2 instead.
            "enable_gyro": enable_imu,
            "enable_accel": enable_imu,
            "unite_imu_method": unite_imu_method,
            "gyro_fps": "200.0",
            "accel_fps": "250.0",
            "hold_back_imu_for_frames": "false",
            "linear_accel_cov": "1.0",
            "angular_velocity_cov": "0.01",
            # TF / diagnostics
            "publish_tf": "false",
            "publish_odom_tf": "false",
            "tf_publish_rate": "0.0",
            "diagnostics_period": "0.0",
            "initial_reset": "false",
        }.items(),
    )

    ld = LaunchDescription()

    ld.add_action(namespace_cmd)
    ld.add_action(enable_imu_cmd)
    ld.add_action(unite_imu_method_cmd)
    ld.add_action(enable_infra_cmd)
    ld.add_action(enable_pointcloud_cmd)

    ld.add_action(realsense_cmd)

    return ld
