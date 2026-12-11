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


from launch import LaunchDescription, LaunchContext
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration, PythonExpression


def generate_launch_description():

    def run_rtabmap(
        context: LaunchContext,
        namespace,
        use_sim_time,
        publish_visual_slam_tf,
        use_t265,
        use_gps,
    ):

        use_gps = str(context.perform_substitution(use_gps)).lower()

        parameters = [
            {
                "frame_id": "base_link",
                "map_frame_id": "map",
                "subscribe_depth": PythonExpression(["not ", use_t265]),
                "subscribe_rgb": PythonExpression(["not ", use_t265]),
                "subscribe_stereo": use_t265,
                "subscribe_scan": False,
                "subscribe_odom": True,
                "subscribe_odom_info": False,
                "odom_sensor_sync": True,
                "approx_sync": True,
                "publish_tf": publish_visual_slam_tf,
                "use_sim_time": use_sim_time,
                "qos_image": 2,
                "qos_camera_info": 2,
                "qos_gps": 2,
                "qos_imu": 2,
                "qos_odom": 1,
                "qos_scan": 2,
                "sync_queue_size": 30,
                # RTAB-Map parameters
                "Rtabmap/DetectionRate": "1.0",
                "Rtabmap/TimeThr": "0",
                "Rtabmap/LoopThr": "0.11",
                "Rtabmap/LoopGPS": use_gps,
                "Rtabmap/MemoryThr": "0",
                "RGBD/Enabled": "true",
                "RGBD/CreateOccupancyGrid": "true",
                "RGBD/NeighborLinkRefining": "true",
                "RGBD/ProximityBySpace": "true",
                "RGBD/AngularUpdate": "0.05",
                "RGBD/LinearUpdate": "0.05",
                "RGBD/OptimizeFromGraphEnd": "false",
                "Mem/DepthAsMask": "true",
                "Mem/IncrementalMemory": "true",
                "Mem/InitWMWithAllNodes": "false",
                "Kp/DetectorStrategy": "8",
                "Kp/MaxFeatures": "1000",
                "Vis/FeatureType": "6",
                "Vis/MaxFeatures": "1000",
                "Vis/MinInliers": "15",
                "Vis/EstimationType": "1",
                "Vis/CorType": "0",
                # Create occupancy grid from selected sensor: 0=laser scan, 1=depth image(s) or 2=both laser scan and depth image(s)
                "Grid/Sensor": "1",
                "Grid/FromDepth": "true",
                "Grid/DepthDecimation": "4",
                "Grid/RangeMin": "0.2",
                "Grid/RangeMax": "5.0",
                "Grid/CellSize": "0.05",
                "Grid/3D": "true",
                "Grid/RayTracing": "true",
                "Grid/ClusterRadius": "0.2",
                "Grid/MinClusterSize": "10",
                "Grid/MaxGroundAngle": "60",
                "Grid/NormalsSegmentation": "true",
                "Grid/NormalK": "20",
                "Grid/FlatObstacleDetected": "false",
                "Grid/MapFrameProjection": "false",
                "Grid/MaxGroundHeight": "0.1",
                "Grid/MaxObstacleHeight": "1.0",
                "Grid/DepthRoiRatios": "0.0 0.0 0.0 0.0",
                "GridGlobal/FootprintRadius": "0.3",
                "GridGlobal/UpdateError": "0.01",
                "GridGlobal/MinSize": "20.0",
                "GridGlobal/Eroded": "false",
                "Reg/Force3DoF": "true",
                # Registration for mapping on the physical robot: 0=visual, 2=visual + ICP.
                "Reg/Strategy": "0",
            }
        ]

        remappings = [
            # subs
            ("rgb/image", "d435i/color/image_raw"),
            ("rgb/camera_info", "d435i/color/camera_info"),
            ("depth/image", "d435i/depth/image_rect_raw"),
            ("imu", "imu/data"),
            ("odom", "odom"),
            ("odom_info", "odom_info"),
            ("goal", "goal_pose"),
            ("gps/fix", "gps/fix"),
            ("left/image_rect", "t265/fisheye1/image_raw"),
            ("left/camera_info", "t265/fisheye1/camera_info"),
            ("right/image_rect", "t265/fisheye2/image_raw"),
            ("right/camera_info", "t265/fisheye2/camera_info"),
        ]

        return (
            Node(
                package="rtabmap_slam",
                executable="rtabmap",
                output="screen",
                namespace=namespace,
                parameters=parameters,
                remappings=remappings,
                arguments=["-d", "--ros-args", "--log-level", "Warn"],
            ),
        )

    namespace = LaunchConfiguration("namespace")
    namespace_cmd = DeclareLaunchArgument(
        "namespace", default_value="vault", description="Vault namespace"
    )

    use_sim_time = LaunchConfiguration("use_sim_time")
    use_sim_time_cmd = DeclareLaunchArgument(
        "use_sim_time",
        default_value="False",
        description="Use simulation (Gazebo) clock if True",
    )

    publish_visual_slam_tf = LaunchConfiguration("publish_visual_slam_tf")
    publish_visual_slam_tf_cmd = DeclareLaunchArgument(
        "publish_visual_slam_tf",
        default_value="True",
        description="Wheter to publish visual SLAM tf map or EKF one",
    )

    use_t265 = LaunchConfiguration("use_t265")
    use_t265_cmd = DeclareLaunchArgument(
        "use_t265",
        default_value="False",
        description="Wheter to use T265 camera or D435i for visual SLAM",
    )

    use_gps = LaunchConfiguration("use_gps")
    use_gps_cmd = DeclareLaunchArgument(
        "use_gps",
        default_value="True",
        description="Wheter to use GPS data in the loop clousure",
    )

    return LaunchDescription(
        [
            namespace_cmd,
            use_sim_time_cmd,
            publish_visual_slam_tf_cmd,
            use_t265_cmd,
            use_gps_cmd,
            OpaqueFunction(
                function=run_rtabmap,
                args=[namespace, use_sim_time, publish_visual_slam_tf, use_t265, use_gps],
            ),
        ]
    )
