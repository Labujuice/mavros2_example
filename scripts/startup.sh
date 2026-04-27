#!/bin/bash
# MAVROS 2 Passthrough Startup Script - Final Fixed Version

# 1. Clean up old containers
echo "Cleaning up old containers..."
docker rm -f mavros_a mavros_b 2>/dev/null || true

# 2. Get absolute path of current directory
PROJECT_DIR=$(pwd)

# 3. Start Node A
echo "Starting Node A..."
docker run -d --name mavros_a --network host \
  -v "${PROJECT_DIR}/config:/config" \
  -v "${PROJECT_DIR}/scripts:/scripts" \
  mavros-jazzy:latest ros2 run mavros mavros_node --ros-args \
  -r __ns:=/port_a \
  -r /uas1/mavlink_sink:=/port_a/mavlink_sink \
  -r /uas1/mavlink_source:=/port_a/mavlink_source \
  --params-file /config/mavros_port_a.yaml

# 4. Start Node B
echo "Starting Node B..."
docker run -d --name mavros_b --network host \
  -v "${PROJECT_DIR}/config:/config" \
  -v "${PROJECT_DIR}/scripts:/scripts" \
  mavros-jazzy:latest ros2 run mavros mavros_node --ros-args \
  -r __ns:=/port_b \
  -r /uas1/mavlink_sink:=/port_b/mavlink_sink \
  -r /uas1/mavlink_source:=/port_b/mavlink_source \
  --params-file /config/mavros_port_b.yaml

echo "Done! Verified Topics will be /port_a/mavlink_sink and /port_b/mavlink_source"
