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
from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    config = (
        Path(get_package_share_directory("vault_sensors")) / "config" / "zed_f9p.yaml"
    )
    namespace = LaunchConfiguration("namespace")
    device = LaunchConfiguration("gps_device")

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "namespace",
                default_value="vault",
            ),
            DeclareLaunchArgument(
                "gps_device",
                default_value=os.environ.get(
                    "WILDBOAR_GPS_DEVICE",
                    "/dev/serial/by-id/usb-u-blox_AG_-_www.u-blox.com_u-blox_GNSS_receiver-if00",
                ),
            ),
            Node(
                package="ublox_gps",
                executable="ublox_gps_node",
                name="ublox_gps_node",
                namespace=namespace,
                output="screen",
                parameters=[
                    str(config),
                    {
                        "device": device,
                        "frame_id": "ublox_rtk_link",
                    },
                ],
                remappings=[
                    ("/rtcm", "rtcm"),
                ],
                respawn=True,
                respawn_delay=5.0,
            ),
            Node(
                name="ntrip_client_node",
                package="ntrip_client",
                executable="ntrip_ros.py",
                namespace=namespace,
                arguments=["--ros-args", "--log-level", "Error"],
                parameters=[
                    {
                        "host": os.getenv("NTRIP_HOST"),
                        "port": int(os.getenv("NTRIP_PORT", "2101")),
                        "mountpoint": os.getenv("NTRIP_MOUNTPOINT"),
                        "authenticate": True,
                        "username": os.getenv("NTRIP_USER"),
                        "password": os.getenv("NTRIP_PASSWORD"),
                        "rtcm_frame_id": "gps",
                    }
                ],
                remappings=[
                    ("rtcm", "rtcm"),
                    ("fix", "fix_filtered"),
                    ("nmea", "nmea"),
                ],
            ),
        ]
    )
