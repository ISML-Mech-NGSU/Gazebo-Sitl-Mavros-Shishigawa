#!/bin/bash
set -eo pipefail

# ROS環境読み込み中だけnounsetを無効にする
source /opt/ros/humble/setup.bash

set -u

echo "========================================"
echo "Camera streamer"
echo "Image topic : ${IMAGE_TOPIC:-/asv/camera/front/image}"
echo "UDP target  : ${UDP_HOST:-127.0.0.1}:${UDP_PORT:-5600}"
echo "Resolution  : ${VIDEO_WIDTH:-1280}x${VIDEO_HEIGHT:-720}"
echo "Frame rate  : ${VIDEO_FPS:-30}"
echo "Bitrate     : ${VIDEO_BITRATE_KBPS:-4000} kbps"
echo "========================================"

exec python3 /app/camera_streamer.py
