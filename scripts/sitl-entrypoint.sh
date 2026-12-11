#!/bin/bash
set -e

cd /ardupilot

# ============================================================
# Settings
# ============================================================

GAZEBO_HOST="${GAZEBO_HOST:-gazebo-multi}"
SITL_INSTANCE="${SITL_INSTANCE:-0}"
SITL_SYSID="${SITL_SYSID:-1}"
SITL_NAME="${SITL_NAME:-ASV1}"

# ============================================================
# Gazebo host
# ============================================================

GAZEBO_IP="$(getent ahostsv4 "${GAZEBO_HOST}" | awk 'NR==1 {print $1}')"

if [[ -z "${GAZEBO_IP}" ]]; then
    echo "ERROR: Cannot resolve Gazebo host: ${GAZEBO_HOST}" >&2
    exit 1
fi

echo "========================================"
echo "${SITL_NAME} ArduPilot SITL"
echo "Gazebo host : ${GAZEBO_HOST}"
echo "Gazebo IP   : ${GAZEBO_IP}"
echo "instance    : ${SITL_INSTANCE}"
echo "SYSID       : ${SITL_SYSID}"
echo "========================================"

# ============================================================
# Start SITL
# ============================================================

exec sim_vehicle.py \
    --custom-location="32.863811,129.807141,0,0" \
    -v Rover \
    -f motorboat \
    -I"${SITL_INSTANCE}" \
    --sysid "${SITL_SYSID}" \
    --add-param-file=/single/asv1.parm \
    --no-rebuild \
    -C \
    --no-mavproxy \
    --model JSON \
    --sim-address="${GAZEBO_IP}"