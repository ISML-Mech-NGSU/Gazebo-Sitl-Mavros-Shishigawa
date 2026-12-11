#!/bin/bash
set -e

cd /ardupilot

# Gazeboサービス名をIPv4へ解決
GAZEBO_HOST="${GAZEBO_HOST:-gazebo-vrx}"
GAZEBO_IP="$(getent ahostsv4 "${GAZEBO_HOST}" | awk 'NR==1 {print $1}')"

if [[ -z "${GAZEBO_IP}" ]]; then
  echo "ERROR: Cannot resolve Gazebo host: ${GAZEBO_HOST}" >&2
  exit 1
fi

echo "Gazebo host: ${GAZEBO_HOST}"
echo "Gazebo IP  : ${GAZEBO_IP}"

exec sim_vehicle.py -L Sydney \
  -v Rover \
  -f motorboat \
  --add-param-file=/ardupilot/params/asv.parm \
  --no-rebuild \
  -C \
  --no-mavproxy \
  --model JSON \
  --sim-address="${GAZEBO_IP}" \
  --out=udp:mavros:14553 \
  "$@"