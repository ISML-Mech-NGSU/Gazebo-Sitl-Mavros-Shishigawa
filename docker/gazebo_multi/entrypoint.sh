#!/bin/bash

set -eo pipefail

source /opt/ros/humble/setup.bash

if [ -f /gazebo_ws/install/setup.bash ]; then
    source /gazebo_ws/install/setup.bash
fi

# プロジェクト内モデル
# + ホストからbind mountしたFuelモデル
export GZ_SIM_RESOURCE_PATH="/workspace/models:${GZ_SIM_RESOURCE_PATH:-}"

WORLD="${BASE_WORLD:-/workspace/worlds/opencampus_sydney.sdf}"
GAZEBO_VERBOSITY="${GAZEBO_VERBOSITY:-3}"

echo "========================================"
echo "Gazebo multi-ASV world"
echo "World file : ${WORLD}"
echo "Models     : /workspace/models"

echo "========================================"

# Gazeboと画像ブリッジを監視し、終了時は両方を停止する。
pids=()
cleanup() {
    trap - EXIT INT TERM
    if [ "${#pids[@]}" -gt 0 ]; then
        kill -TERM "${pids[@]}" 2>/dev/null || true
        wait "${pids[@]}" 2>/dev/null || true
    fi
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

if [ "${CAMERA_BRIDGE_ENABLED:-true}" = "true" ]; then
    ros2 pkg prefix ros_gz_bridge >/dev/null
    bridge_specs=()
    for asv in asv1 asv2 asv3; do
        bridge_specs+=("/${asv}/camera/front/image@sensor_msgs/msg/Image[gz.msgs.Image")
    done
    ros2 run ros_gz_bridge parameter_bridge "${bridge_specs[@]}" \
        --ros-args -r __node:=multi_asv_camera_bridge &
    pids+=("$!")
fi

gz sim -r \
    -v "${GAZEBO_VERBOSITY}" \
    "${WORLD}" &
pids+=("$!")

# どちらかが終了したら、もう一方もcleanupで停止する。
wait -n "${pids[@]}"
