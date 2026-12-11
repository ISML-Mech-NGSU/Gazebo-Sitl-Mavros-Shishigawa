#!/bin/bash
set -eo pipefail
source /opt/ros/humble/setup.bash
exec ros2 run mavros mavros_node --ros-args \
 -r "__ns:=${MAVROS_NAMESPACE:-/asv1}" \
 -p "fcu_url:=${FCU_URL:-tcp://ardupilot-sitl1:5760}" \
 -p "gcs_url:=${GCS_URL:-}" \
 -p "uas_url:=${UAS_URL:-/uas1}" \
 -p "system_id:=${SYSTEM_ID:-1}" \
 -p "tgt_system:=${TARGET_SYSTEM_ID:-1}" \
 -p "tgt_component:=${TARGET_COMPONENT_ID:-1}"
