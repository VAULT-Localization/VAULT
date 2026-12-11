# Copyright 2023 Intel Corporation. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Launch realsense2_camera node."""

import os
import yaml
from launch import LaunchDescription
import launch_ros.actions
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration

frame_id_parameters = [
    "base_frame_id",
    "odom_frame_id",
    "depth_frame_id",
    "depth_optical_frame_id",
    "infra_frame_id",
    "infra_optical_frame_id",
    "infra1_frame_id",
    "infra1_optical_frame_id",
    "infra2_frame_id",
    "infra2_optical_frame_id",
    "color_frame_id",
    "color_optical_frame_id",
    "fisheye_frame_id",
    "fisheye_optical_frame_id",
    "fisheye1_frame_id",
    "fisheye1_optical_frame_id",
    "fisheye2_frame_id",
    "fisheye2_optical_frame_id",
    "confidence_frame_id",
    "confidence_optical_frame_id",
    "accel_frame_id",
    "accel_optical_frame_id",
    "gyro_frame_id",
    "gyro_optical_frame_id",
    "imu_optical_frame_id",
    "pose_frame_id",
    "pose_optical_frame_id",
]

# Parameter names must match the realsense2_camera version pinned in
# dependencies.repos (VAULT-Localization/realsense-ros r/3.2.3).
configurable_parameters = [
    {"name": "camera_name", "default": "camera", "description": "camera unique name"},
    {
        "name": "serial_no",
        "default": "''",
        "description": "choose device by serial number",
    },
    {
        "name": "usb_port_id",
        "default": "''",
        "description": "choose device by usb port id",
    },
    {"name": "device_type", "default": "''", "description": "choose device by type"},
    {"name": "config_file", "default": "''", "description": "yaml config file"},
    {
        "name": "enable_pointcloud",
        "default": "false",
        "description": "enable pointcloud",
    },
    {
        "name": "unite_imu_method",
        "default": "''",
        "description": "unite gyro and accel into /imu [copy|linear_interpolation]",
    },
    {
        "name": "json_file_path",
        "default": "''",
        "description": "allows advanced configuration",
    },
    {
        "name": "log_level",
        "default": "info",
        "description": "debug log level [DEBUG|INFO|WARN|ERROR|FATAL]",
    },
    {
        "name": "output",
        "default": "screen",
        "description": "pipe node output [screen|log]",
    },
    {"name": "depth_width", "default": "-1", "description": "depth image width"},
    {"name": "depth_height", "default": "-1", "description": "depth image height"},
    {"name": "depth_fps", "default": "-1.", "description": "depth frame rate"},
    {"name": "enable_depth", "default": "true", "description": "enable depth stream"},
    {"name": "color_width", "default": "-1", "description": "color image width"},
    {"name": "color_height", "default": "-1", "description": "color image height"},
    {"name": "color_fps", "default": "-1.", "description": "color frame rate"},
    {"name": "enable_color", "default": "true", "description": "enable color stream"},
    {"name": "infra_width", "default": "-1", "description": "infra image width"},
    {"name": "infra_height", "default": "-1", "description": "infra image height"},
    {"name": "infra_fps", "default": "-1.", "description": "infra frame rate"},
    {"name": "enable_infra1", "default": "true", "description": "enable infra1 stream"},
    {"name": "enable_infra2", "default": "true", "description": "enable infra2 stream"},
    {"name": "infra_rgb", "default": "false", "description": "publish infra as RGB"},
    {"name": "fisheye_width", "default": "-1", "description": "fisheye image width"},
    {"name": "fisheye_height", "default": "-1", "description": "fisheye image height"},
    {"name": "fisheye_fps", "default": "-1.", "description": "fisheye frame rate"},
    {
        "name": "enable_fisheye1",
        "default": "true",
        "description": "enable fisheye1 stream",
    },
    {
        "name": "enable_fisheye2",
        "default": "true",
        "description": "enable fisheye2 stream",
    },
    {
        "name": "confidence_width",
        "default": "-1",
        "description": "confidence image width",
    },
    {
        "name": "confidence_height",
        "default": "-1",
        "description": "confidence image height",
    },
    {
        "name": "confidence_fps",
        "default": "-1.",
        "description": "confidence frame rate",
    },
    {
        "name": "enable_confidence",
        "default": "true",
        "description": "enable confidence stream",
    },
    {"name": "gyro_fps", "default": "-1.", "description": "gyro frame rate"},
    {"name": "accel_fps", "default": "-1.", "description": "accel frame rate"},
    {
        "name": "color_qos",
        "default": "SYSTEM_DEFAULT",
        "description": "QoS profile name",
    },
    {
        "name": "depth_qos",
        "default": "SYSTEM_DEFAULT",
        "description": "QoS profile name",
    },
    {
        "name": "infra_qos",
        "default": "SYSTEM_DEFAULT",
        "description": "QoS profile name",
    },
    {
        "name": "fisheye_qos",
        "default": "SYSTEM_DEFAULT",
        "description": "QoS profile name",
    },
    {
        "name": "confidence_qos",
        "default": "SYSTEM_DEFAULT",
        "description": "QoS profile name",
    },
    {
        "name": "pointcloud_qos",
        "default": "SYSTEM_DEFAULT",
        "description": "QoS profile name",
    },
    {"name": "accel_qos", "default": "SENSOR_DATA", "description": "QoS profile name"},
    {
        "name": "accel_info_qos",
        "default": "SENSOR_DATA",
        "description": "QoS profile name",
    },
    {"name": "gyro_qos", "default": "SENSOR_DATA", "description": "QoS profile name"},
    {
        "name": "gyro_info_qos",
        "default": "SENSOR_DATA",
        "description": "QoS profile name",
    },
    {
        "name": "color_info_qos",
        "default": "SENSOR_DATA",
        "description": "QoS profile name",
    },
    {
        "name": "depth_info_qos",
        "default": "SENSOR_DATA",
        "description": "QoS profile name",
    },
    {
        "name": "infra1_info_qos",
        "default": "SENSOR_DATA",
        "description": "QoS profile name",
    },
    {
        "name": "infra2_info_qos",
        "default": "SENSOR_DATA",
        "description": "QoS profile name",
    },
    {"name": "enable_gyro", "default": "false", "description": "enable gyro stream"},
    {"name": "enable_accel", "default": "false", "description": "enable accel stream"},
    {
        "name": "hold_back_imu_for_frames",
        "default": "false",
        "description": "hold IMU samples until the matching frames arrive",
    },
    {
        "name": "pointcloud_texture_stream",
        "default": "RS2_STREAM_COLOR",
        "description": "texture stream for pointcloud",
    },
    {
        "name": "pointcloud_texture_index",
        "default": "0",
        "description": "texture stream index for pointcloud",
    },
    {"name": "enable_sync", "default": "false", "description": "enable frame sync"},
    {"name": "align_depth", "default": "false", "description": "align depth to color"},
    {"name": "filters", "default": "''", "description": "comma separated filter list"},
    {"name": "clip_distance", "default": "-2.", "description": "clip distance"},
    {"name": "linear_accel_cov", "default": "0.01", "description": "accel covariance"},
    {
        "name": "angular_velocity_cov",
        "default": "0.01",
        "description": "gyro covariance",
    },
    {"name": "initial_reset", "default": "false", "description": "reset on start"},
    {
        "name": "allow_no_texture_points",
        "default": "false",
        "description": "allow points without texture",
    },
    {"name": "ordered_pc", "default": "false", "description": "ordered pointcloud"},
    {"name": "calib_odom_file", "default": "''", "description": "T265 odometry calib"},
    {
        "name": "topic_odom_in",
        "default": "''",
        "description": "T265 wheel odometry topic",
    },
    {
        "name": "publish_tf",
        "default": "true",
        "description": "publish static & dynamic TF",
    },
    {
        "name": "publish_odom_tf",
        "default": "true",
        "description": "publish odom TF (T265)",
    },
    {
        "name": "tf_publish_rate",
        "default": "0.0",
        "description": "dynamic TF rate in Hz",
    },
    {
        "name": "diagnostics_period",
        "default": "0.0",
        "description": "diagnostics rate, 0=disabled",
    },
    {
        "name": "rosbag_filename",
        "default": "''",
        "description": "play a bagfile as device",
    },
    {
        "name": "enable_pose",
        "default": "true",
        "description": "enable pose stream (T265)",
    },
    {
        "name": "temporal.holes_fill",
        "default": "0",
        "description": "temporal filter holes fill",
    },
    {
        "name": "stereo_module.exposure.1",
        "default": "7500",
        "description": "hdr_merge exposure 1",
    },
    {
        "name": "stereo_module.gain.1",
        "default": "16",
        "description": "hdr_merge gain 1",
    },
    {
        "name": "stereo_module.exposure.2",
        "default": "1",
        "description": "hdr_merge exposure 2",
    },
    {
        "name": "stereo_module.gain.2",
        "default": "16",
        "description": "hdr_merge gain 2",
    },
    {
        "name": "wait_for_device_timeout",
        "default": "-1.",
        "description": "device wait timeout (s)",
    },
    {
        "name": "reconnect_timeout",
        "default": "6.",
        "description": "reconnect interval (s)",
    },
]


def declare_configurable_parameters(parameters):
    return [
        DeclareLaunchArgument(
            param["name"],
            default_value=param["default"],
            description=param["description"],
        )
        for param in parameters
    ]


def set_configurable_parameters(parameters):
    return dict(
        [(param["name"], LaunchConfiguration(param["name"])) for param in parameters]
    )


def yaml_to_dict(path_to_yaml):
    with open(path_to_yaml, "r") as f:
        return yaml.load(f, Loader=yaml.SafeLoader)


def launch_setup(context, *args, **kwargs):
    _config_file = LaunchConfiguration("config_file").perform(context)
    params_from_file = (
        {} if _config_file == "''" or _config_file == "" else yaml_to_dict(_config_file)
    )
    params = set_configurable_parameters(configurable_parameters)
    # Only override frame IDs that are set, so the node keeps its own defaults
    # (derived from the namespace) for the rest.
    for frame_id_parameter in frame_id_parameters:
        frame_id = LaunchConfiguration(frame_id_parameter).perform(context)
        if frame_id:
            params[frame_id_parameter] = frame_id
    log_level = "info"
    # Realsense
    if (os.getenv("ROS_DISTRO") == "dashing") or (
        os.getenv("ROS_DISTRO") == "eloquent"
    ):
        return [
            launch_ros.actions.Node(
                package="realsense2_camera",
                node_namespace=LaunchConfiguration("node_namespace"),
                node_name=LaunchConfiguration("node_name"),
                node_executable="realsense2_camera_node",
                prefix=["stdbuf -o L"],
                parameters=[
                    params,
                    params_from_file,
                ],
                output="screen",
                arguments=[
                    "--ros-args",
                    "--log-level",
                    LaunchConfiguration("log_level"),
                ],
            )
        ]
    else:
        return [
            launch_ros.actions.Node(
                package="realsense2_camera",
                namespace=LaunchConfiguration("node_namespace"),
                name=LaunchConfiguration("node_name"),
                executable="realsense2_camera_node",
                parameters=[
                    params,
                    params_from_file,
                ],
                output="screen",
                arguments=[
                    "--ros-args",
                    "--log-level",
                    LaunchConfiguration("log_level"),
                ],
                emulate_tty=True,
            )
        ]


def generate_launch_description():
    frame_id_args = [
        DeclareLaunchArgument(
            frame_id_parameter,
            default_value="",
            description="Frame ID override (node default derived from namespace if empty)",
        )
        for frame_id_parameter in frame_id_parameters
    ]

    return LaunchDescription(
        declare_configurable_parameters(configurable_parameters)
        + frame_id_args
        + [OpaqueFunction(function=launch_setup)]
    )
