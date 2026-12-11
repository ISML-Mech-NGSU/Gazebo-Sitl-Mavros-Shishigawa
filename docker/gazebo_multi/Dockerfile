FROM osrf/ros:humble-desktop

ENV DEBIAN_FRONTEND=noninteractive
ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8

SHELL ["/bin/bash", "-c"]

# ------------------------------------------------------------
# 基本ツール
# ------------------------------------------------------------
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    gnupg \
    lsb-release \
    git \
    build-essential \
    cmake \
    pkg-config \
    python3-pip \
    python3-rosdep \
    python3-colcon-common-extensions \
    gettext-base \
    && rm -rf /var/lib/apt/lists/*

# ------------------------------------------------------------
# Gazebo公式APTリポジトリ
# ------------------------------------------------------------
RUN curl -fsSL \
    https://packages.osrfoundation.org/gazebo.gpg \
    -o /usr/share/keyrings/pkgs-osrf-archive-keyring.gpg

RUN echo \
    "deb [arch=$(dpkg --print-architecture) \
    signed-by=/usr/share/keyrings/pkgs-osrf-archive-keyring.gpg] \
    http://packages.osrfoundation.org/gazebo/ubuntu-stable \
    $(lsb_release -cs) main" \
    > /etc/apt/sources.list.d/gazebo-stable.list

# ------------------------------------------------------------
# Gazebo HarmonicとROS 2 Humble連携
#
# ros-humble-ros-gz はFortress系なので入れない
# ------------------------------------------------------------
RUN apt-get update && apt-get install -y --no-install-recommends \
    gz-harmonic \
    ros-humble-ros-gzharmonic \
    ros-humble-xacro \
    && rm -rf /var/lib/apt/lists/*

# ------------------------------------------------------------
# rosdep
# ------------------------------------------------------------
RUN rosdep init 2>/dev/null || true && \
    rosdep update

# ------------------------------------------------------------
# Gazeboワークスペース
#
# /gazebo_ws/src/
#   ├── vrx
#   └── ardupilot_gazebo
# ------------------------------------------------------------
WORKDIR /gazebo_ws/src

ARG VRX_REPOSITORY=https://github.com/osrf/vrx.git
ARG VRX_REF=41f2df50fbf75b30264eb4c7a2222d4235f6a70b

ARG ARDUPILOT_GAZEBO_REPOSITORY=https://github.com/ArduPilot/ardupilot_gazebo.git
ARG ARDUPILOT_GAZEBO_REF=082a0fe231f6e63bc8d1598f1cba461d9e2ea7f5

RUN git clone "${VRX_REPOSITORY}" vrx && \
    cd vrx && \
    git checkout "${VRX_REF}"

RUN chmod +x \
    /gazebo_ws/src/vrx/vrx_urdf/vrx_gazebo/scripts/generate_wamv.py

RUN git clone "${ARDUPILOT_GAZEBO_REPOSITORY}" ardupilot_gazebo && \
    cd ardupilot_gazebo && \
    git checkout "${ARDUPILOT_GAZEBO_REF}"

# 複数機の際のバグ修正
COPY docker/gazebo_multi/patches/ardupilot_gazebo_multi_instance.patch \
    /tmp/ardupilot_gazebo_multi_instance.patch

RUN cd /gazebo_ws/src/ardupilot_gazebo && \
    git apply --check /tmp/ardupilot_gazebo_multi_instance.patch && \
    git apply /tmp/ardupilot_gazebo_multi_instance.patch

# ------------------------------------------------------------
# 依存関係
#
# 前段でapt listsを削除しているため、ここで再度apt-get updateする
# ------------------------------------------------------------
WORKDIR /gazebo_ws

RUN apt-get update && \
    source /opt/ros/humble/setup.bash && \
    rosdep install \
        --from-paths /gazebo_ws/src \
        --ignore-src \
        --rosdistro humble \
        -r -y && \
    rm -rf /var/lib/apt/lists/*

# ------------------------------------------------------------
# VRXとArduPilot Gazebo Pluginを同じWSでビルド
# ------------------------------------------------------------
RUN source /opt/ros/humble/setup.bash && \
    colcon build \
        --symlink-install \
        --event-handlers console_direct+ \
        --cmake-args \
            -DCMAKE_BUILD_TYPE=Release

# ------------------------------------------------------------
# 起動スクリプト
# worldと独自modelsはComposeでbind mountする
# ------------------------------------------------------------
COPY docker/gazebo_multi/entrypoint.sh \
    /usr/local/bin/gazebo-entrypoint.sh

RUN chmod +x /usr/local/bin/gazebo-entrypoint.sh

WORKDIR /workspace

ENTRYPOINT ["/usr/local/bin/gazebo-entrypoint.sh"]

COPY docker/gazebo_multi/entrypoint.sh /usr/local/bin/multi-asv-entrypoint.sh

RUN chmod +x /usr/local/bin/multi-asv-entrypoint.sh

WORKDIR /workspace
ENTRYPOINT ["/usr/local/bin/multi-asv-entrypoint.sh"]
