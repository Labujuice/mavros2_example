# MAVROS Jazzy Dockerfile
# Build: docker build -t mavros-jazzy:latest -f docker/Dockerfile .
# Test:  docker run --rm mavros-jazzy:latest ros2 pkg list | grep mavros

FROM ros:jazzy-ros-base

# Install dependencies
RUN apt-get update && apt-get install -y \
    ros-jazzy-mavros \
    ros-jazzy-mavros-msgs \
    python3-pip \
    python3-lxml \
    libxml2-dev \
    libxslt-dev \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Install pymavlink via pip (Ubuntu 24.04 doesn't have it in apt)
RUN pip install --break-system-packages pymavlink

# Install GeographicLib datasets (required by MAVROS)
RUN wget https://raw.githubusercontent.com/mavlink/mavros/master/mavros/scripts/install_geographiclib_datasets.sh && \
    chmod +x install_geographiclib_datasets.sh && \
    ./install_geographiclib_datasets.sh && \
    rm install_geographiclib_datasets.sh

# Setup entrypoint
COPY ./docker/entrypoint.sh /
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
CMD ["bash"]
