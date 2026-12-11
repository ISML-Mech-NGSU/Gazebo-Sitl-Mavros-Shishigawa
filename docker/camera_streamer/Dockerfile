FROM ros:humble-ros-core-jammy

ENV DEBIAN_FRONTEND=noninteractive
ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8

RUN apt-get update && apt-get install -y --no-install-recommends \
    ros-humble-cv-bridge \
    ros-humble-sensor-msgs \
    python3-opencv \
    gstreamer1.0-tools \
    gstreamer1.0-plugins-base \
    gstreamer1.0-plugins-good \
    gstreamer1.0-plugins-bad \
    gstreamer1.0-plugins-ugly \
    gstreamer1.0-libav \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY docker/camera_streamer/camera_streamer.py \
     /app/camera_streamer.py

COPY docker/camera_streamer/entrypoint.sh \
     /usr/local/bin/camera-streamer-entrypoint.sh

RUN chmod +x \
    /app/camera_streamer.py \
    /usr/local/bin/camera-streamer-entrypoint.sh

ENTRYPOINT ["/usr/local/bin/camera-streamer-entrypoint.sh"]