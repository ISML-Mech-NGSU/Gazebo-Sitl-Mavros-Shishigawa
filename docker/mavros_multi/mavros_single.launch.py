# mavros_single.launch.py

from launch import LaunchDescription, LaunchContext
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration

from launch_ros.actions import ComposableNodeContainer
from launch_ros.descriptions import ComposableNode


def _build(context: LaunchContext):
    namespace = context.perform_substitution(
        LaunchConfiguration("namespace")
    )

    fcu_url = context.perform_substitution(
        LaunchConfiguration("fcu_url")
    )

    gcs_url = context.perform_substitution(
        LaunchConfiguration("gcs_url")
    )

    uas_url = context.perform_substitution(
        LaunchConfiguration("uas_url")
    )

    system_id = int(
        context.perform_substitution(
            LaunchConfiguration("system_id")
        )
    )

    target_system_id = int(
        context.perform_substitution(
            LaunchConfiguration("target_system_id")
        )
    )

    target_component_id = int(
        context.perform_substitution(
            LaunchConfiguration("target_component_id")
        )
    )

    #
    # MAVROS Router
    #
    router_parameters = {
        "fcu_urls": [fcu_url],
        "gcs_urls": [gcs_url] if gcs_url else [],
        "uas_urls": [uas_url],
        "fcu_protocol": "v2.0",
    }

    #
    # MAVROS UAS
    #
    uas_parameters = {
        "uas_url": uas_url,
        "fcu_protocol": "v2.0",

        # MAVROS 自身
        "system_id": system_id,
        "component_id": 191,       # MAV_COMP_ID_ONBOARD_COMPUTER

        # 接続対象 FCU
        "target_system_id": target_system_id,
        "target_component_id": target_component_id,
    }

    container = ComposableNodeContainer(
        name="mavros_container",
        namespace=namespace,
        package="rclcpp_components",
        executable="component_container_mt",
        composable_node_descriptions=[

            #
            # MAVLink Router
            #
            ComposableNode(
                package="mavros",
                plugin="mavros::router::Router",
                name="mavros_router",
                parameters=[router_parameters],
                extra_arguments=[
                    {"use_intra_process_comms": True}
                ],
            ),

            #
            # MAVROS UAS
            #
            ComposableNode(
                package="mavros",
                plugin="mavros::uas::UAS",
                name="mavros",
                parameters=[uas_parameters],
                extra_arguments=[
                    {"use_intra_process_comms": True}
                ],
            ),
        ],
        output="screen",
    )

    return [container]


def generate_launch_description():
    return LaunchDescription([

        DeclareLaunchArgument(
            "namespace",
            default_value="/asv1"
        ),

        DeclareLaunchArgument(
            "fcu_url",
            default_value="tcp://ardupilot-sitl1:5760"
        ),

        DeclareLaunchArgument(
            "gcs_url",
            default_value=""
        ),

        DeclareLaunchArgument(
            "uas_url",
            default_value="/uas1"
        ),

        DeclareLaunchArgument(
            "system_id",
            default_value="1"
        ),

        DeclareLaunchArgument(
            "target_system_id",
            default_value="1"
        ),

        DeclareLaunchArgument(
            "target_component_id",
            default_value="1"
        ),

        OpaqueFunction(function=_build),
    ])