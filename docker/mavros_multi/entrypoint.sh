#!/bin/bash
set -e

# ============================================================
# ROS 2 environment
# ============================================================

source /opt/ros/humble/setup.bash


# ============================================================
# MAVROS settings
# ============================================================

FCU_URL="${FCU_URL:-tcp://ardupilot-sitl1:5760}"

GCS_URL="${GCS_URL:-}"

MAVROS_NAMESPACE="${MAVROS_NAMESPACE:-/asv1}"

UAS_URL="${UAS_URL:-/uas1}"

# MAVROS own MAVLink system ID
SYSTEM_ID="${SYSTEM_ID:-1}"

# Target FCU MAVLink IDs
TARGET_SYSTEM_ID="${TARGET_SYSTEM_ID:-1}"
TARGET_COMPONENT_ID="${TARGET_COMPONENT_ID:-1}"


# ============================================================
# Configuration display
# ============================================================

echo "========================================"
echo "MAVROS"
echo "namespace           : ${MAVROS_NAMESPACE}"
echo "FCU URL             : ${FCU_URL}"
echo "GCS URL             : ${GCS_URL:-disabled}"
echo "UAS URL             : ${UAS_URL}"
echo "system ID           : ${SYSTEM_ID}"
echo "target system ID    : ${TARGET_SYSTEM_ID}"
echo "target component ID : ${TARGET_COMPONENT_ID}"
echo "========================================"


# ============================================================
# MAVROS arguments
# ============================================================

MAVROS_ARGS=(
    --ros-args
    -r "__ns:=${MAVROS_NAMESPACE}"
    -p "fcu_url:=${FCU_URL}"
    -p "tgt_system:=${TARGET_SYSTEM_ID}"
    -p "tgt_component:=${TARGET_COMPONENT_ID}"
)

# Add GCS URL only when specified
if [[ -n "${GCS_URL}" ]]; then
    MAVROS_ARGS+=(
        -p "gcs_url:=${GCS_URL}"
    )
fi


# ============================================================
# Start MAVROS
# ============================================================

exec ros2 run mavros mavros_node "${MAVROS_ARGS[@]}"