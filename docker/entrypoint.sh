#!/bin/bash
set -e

# Source ROS 2 environment
source "/opt/ros/$ROS_DISTRO/setup.bash"

exec "$@"
