#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from mavros_msgs.msg import Mavlink
from pymavlink import mavutil
import time
import struct

class MavlinkSender(Node):
    def __init__(self):
        super().__init__('mavlink_sender')
        self.publisher_ = self.create_publisher(
            Mavlink, 
            '/port_a/mavlink_sink', 
            qos_profile_sensor_data)
        self.timer = self.create_timer(1.0, self.timer_callback)
        self.get_logger().info('Mavlink Sender Node started (Best Effort QoS)')
        
        # MAVLink constants
        self.sysid = 1
        self.compid = 1

    def timer_callback(self):
        # Create text message
        text = f"Hello Port B! {int(time.time())}"
        text_bytes = text.encode('utf-8')
        
        # STATUSTEXT (ID 253): severity(1), text(50)
        # Pad text to 50 bytes
        payload_data = struct.pack('<B50s', 6, text_bytes[:50].ljust(50, b'\x00'))
        
        # Create ROS 2 Mavlink message
        ros_msg = Mavlink()
        ros_msg.header.stamp = self.get_clock().now().to_msg()
        ros_msg.magic = 0xFD # MAVLink 2
        ros_msg.len = len(payload_data)
        ros_msg.sysid = self.sysid
        ros_msg.compid = self.compid
        ros_msg.msgid = 253 # STATUSTEXT
        
        # Pack payload into uint64 array
        padded_payload = payload_data + b'\x00' * ((8 - len(payload_data) % 8) % 8)
        ros_msg.payload64 = []
        for i in range(0, len(padded_payload), 8):
            val = struct.unpack('<Q', padded_payload[i:i+8])[0]
            ros_msg.payload64.append(val)

        # MAVROS will calculate the correct checksum (CRC) automatically 
        # when it injects the message into the serial/UDP stream.
        
        self.publisher_.publish(ros_msg)
        self.get_logger().info(f'Sent STATUSTEXT: "{text}"')

def main(args=None):
    rclpy.init(args=args)
    node = MavlinkSender()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
