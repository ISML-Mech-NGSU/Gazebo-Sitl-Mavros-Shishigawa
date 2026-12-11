FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

SHELL ["/bin/bash", "-c"]

# ============================================================
# Base packages
# ============================================================
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    python3 \
    python3-pip \
    python3-dev \
    python3-setuptools \
    python3-wheel \
    build-essential \
    wget \
    curl \
    unzip \
    libtool \
    autoconf \
    automake \
    pkg-config \
    nano \
    ca-certificates \
    iproute2 \
    iputils-ping \
    netcat-openbsd \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# ============================================================
# Python packages
# ============================================================
RUN pip3 install --no-cache-dir \
    future \
    pexpect \
    pymavlink \
    empy==3.3.4 \
    "MAVProxy[extras]"

# ============================================================
# ArduPilot
# ============================================================
ARG ARDUPILOT_REF=cbe0c39d5d955d5507b40dce432d52fffe7180b8

RUN git clone https://github.com/ArduPilot/ardupilot.git /ardupilot

WORKDIR /ardupilot

RUN git checkout "${ARDUPILOT_REF}" && \
    git submodule update --init --recursive

ENV PATH="/ardupilot/Tools/autotest:${PATH}"

# SITL build
RUN ./waf configure --board sitl && \
    ./waf build

# ============================================================
# Runtime files
# ============================================================
COPY docker/ardupilot_sitl_base/start_sitl.sh \
    /usr/local/bin/start_sitl.sh

RUN chmod +x /usr/local/bin/start_sitl.sh

RUN mkdir -p /ardupilot/params

COPY docker/ardupilot_sitl_base/params/asv.parm \
     /ardupilot/params/asv.parm

COPY docker/ardupilot_sitl_base/locations.txt /ardupilot/Tools/autotest/locations.txt

WORKDIR /ardupilot

ENTRYPOINT ["/usr/local/bin/start_sitl.sh"]

COPY docker/ardupilot_sitl_multi/start_sitl.sh \
     /usr/local/bin/start_sitl.sh

COPY docker/ardupilot_sitl_multi/asv_multi.parm \
     /ardupilot/params/asv_multi.parm

RUN chmod +x /usr/local/bin/start_sitl.sh

ENTRYPOINT ["/usr/local/bin/start_sitl.sh"]