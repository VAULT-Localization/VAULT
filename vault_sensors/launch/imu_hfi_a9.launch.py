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
from launch import LaunchDescription
from launch.substitutions import (
    LaunchConfiguration,
    TextSubstitution,
)
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    namespace = LaunchConfiguration("namespace")
    config_dir = os.path.join(get_package_share_directory("vault_sensors"), "config")

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "namespace",
                default_value="vault",
                description="Vault namespace",
            ),
            DeclareLaunchArgument(
                "process_rate",
                default_value='"500"',
                description="Rate (Hz) for the process() main sensor loop.",
            ),
            DeclareLaunchArgument(
                "out_rawlog_prefix",
                default_value="",
                description="If not empty, a .rawlog file will be created with all recorded data, apart of publishing it as ROS messages.",
            ),
            DeclareLaunchArgument(
                "publish_mrpt_obs_topic",
                default_value="",
                description="If not empty, mrpt_msgs/GenericObservation messages will be published to this topic name with the binary serialization of mrtp::obs::CObservation objects from the sensor.",
            ),
            DeclareLaunchArgument(
                "publish_topic",
                default_value="imu",
                description="If not empty, messages of type sensor_msg/Imu will be published to this topic for each sensor observation.",
            ),
            DeclareLaunchArgument(
                "sensor_frame_id",
                default_value="imu_link",
                description="The sensor frame_id name. Used to populate msg header and to publish to /tf too.",
            ),
            DeclareLaunchArgument(
                "robot_frame_id",
                default_value="chasis",
                description="The robot frame_id name. Used to publish the sensor pose to /tf.",
            ),
            DeclareLaunchArgument(
                "sensor_label",
                default_value="sensor",
                description='The sensorLabel field of mrpt::obs::CObservation: a "name" for the sensor.',
            ),
            DeclareLaunchArgument(
                "serial_port",
                default_value="/dev/serial/by-id/usb-Silicon_Labs_HandsFree_IMU_USB_to_UART_Bridge_Controller_0001-if00-port0",
                description="Serial port device to open, e.g. /dev/ttyUSB0",
            ),
            DeclareLaunchArgument(
                "sensor_model",
                default_value='"hfi-a9"',
                description="Sensor model, needed to parse its binary frame protocol. Supported devices (check mrpt::hwdrivers::CTaoboticsIMU) at present are: (hfi-b6|hfi-a9)",
            ),
            DeclareLaunchArgument(
                "sensor_pose_x",
                default_value='"0.0"',
                description="Sensor pose coordinate on the vehicle frame.",
            ),
            DeclareLaunchArgument(
                "sensor_pose_y",
                default_value='"0.0"',
                description="Sensor pose coordinate on the vehicle frame.",
            ),
            DeclareLaunchArgument(
                "sensor_pose_z",
                default_value='"0.0"',
                description="Sensor pose coordinate on the vehicle frame.",
            ),
            DeclareLaunchArgument(
                "sensor_pose_yaw",
                default_value='"0.0"',
                description="Sensor pose coordinate on the vehicle frame (degrees).",
            ),
            DeclareLaunchArgument(
                "sensor_pose_pitch",
                default_value='"0.0"',
                description="Sensor pose coordinate on the vehicle frame (degrees).",
            ),
            DeclareLaunchArgument(
                "sensor_pose_roll",
                default_value='"0.0"',
                description="Sensor pose coordinate on the vehicle frame (degrees).",
            ),
            DeclareLaunchArgument(
                "log_level",
                default_value=TextSubstitution(text=str("INFO")),
                description="Logging level",
            ),
            Node(
                package="mrpt_sensor_imu_taobotics",
                executable="mrpt_sensor_imu_taobotics_node",
                name="mrpt_sensor_imu_taobotics",
                namespace=namespace,
                output="screen",
                respawn=True,
                respawn_delay=5.0,
                arguments=["--ros-args", "--log-level", LaunchConfiguration("log_level")],
                parameters=[
                    {"process_rate": LaunchConfiguration("process_rate")},
                    {"out_rawlog_prefix": LaunchConfiguration("out_rawlog_prefix")},
                    {
                        "publish_mrpt_obs_topic": LaunchConfiguration(
                            "publish_mrpt_obs_topic"
                        )
                    },
                    {"publish_topic": LaunchConfiguration("publish_topic")},
                    {"sensor_frame_id": LaunchConfiguration("sensor_frame_id")},
                    {"robot_frame_id": LaunchConfiguration("robot_frame_id")},
                    {"sensor_label": LaunchConfiguration("sensor_label")},
                    {"publish_sensor_pose_tf": False},
                    {"serial_port": LaunchConfiguration("serial_port")},
                    {"sensor_model": LaunchConfiguration("sensor_model")},
                    {"sensor_pose_x": LaunchConfiguration("sensor_pose_x")},
                    {"sensor_pose_y": LaunchConfiguration("sensor_pose_y")},
                    {"sensor_pose_z": LaunchConfiguration("sensor_pose_z")},
                    {"sensor_pose_yaw": LaunchConfiguration("sensor_pose_yaw")},
                    {"sensor_pose_pitch": LaunchConfiguration("sensor_pose_pitch")},
                    {"sensor_pose_roll": LaunchConfiguration("sensor_pose_roll")},
                ],
                remappings=[("/tf", "/tf"), ("/tf_static", "/tf_static")],
            ),
            # Fuse the HFI-A9 magnetometer into the orientation estimate.
            # Raw data stays on <publish_topic>; filtered data goes to
            # <publish_topic>/data.
            Node(
                package="imu_filter_madgwick",
                executable="imu_filter_madgwick_node",
                name="imu_filter_hfi_a9",
                namespace=namespace,
                output="screen",
                parameters=[os.path.join(config_dir, "imu_filter_hfi_a9.yaml")],
                remappings=[
                    ("imu/data_raw", LaunchConfiguration("publish_topic")),
                    (
                        "imu/mag",
                        [
                            LaunchConfiguration("publish_topic"),
                            TextSubstitution(text="/mag"),
                        ],
                    ),
                    (
                        "imu/data",
                        [
                            LaunchConfiguration("publish_topic"),
                            TextSubstitution(text="/data"),
                        ],
                    ),
                ],
            ),
        ]
    )
