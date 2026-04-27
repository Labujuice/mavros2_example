#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from mavros_msgs.msg import Mavlink
from pymavlink import mavutil
import time

class MavlinkSender(Node):
    def __init__(self):
        super().__init__('mavlink_sender')
        self.publisher_ = self.create_publisher(Mavlink, '/port_a/uas1/mavlink_sink', 10)
        self.timer = self.create_timer(1.0, self.timer_callback)
        self.get_logger().info('Mavlink Sender Node started')
        
        # Initialize mavlink for encoding
        self.mav = mavutil.mavlink.MAVLink(None)
        self.mav.srcSystem = 1
        self.mav.srcComponent = 1

    def timer_callback(self):
        # Create a MAVLink STATUSTEXT message
        text = f"Hello from Port A! {int(time.time())}"
        msg = mavutil.mavlink.MAVLink_statustext_message(
            mavutil.mavlink.MAVLINK_MSG_ID_STATUSTEXT,
            text.encode('utf-8')
        )
        
        # Encode the message into a buffer
        payload = msg.pack(self.mav)
        
        # Create ROS 2 Mavlink message
        ros_msg = Mavlink()
        ros_msg.header.stamp = self.get_clock().now().to_msg()
        ros_msg.header.frame_id = 'base_link'
        
        # Fill MAVLink fields
        # Note: MAVROS 2 Mavlink.msg structure
        ros_msg.magic = payload[0]
        ros_msg.len = payload[1]
        ros_msg.incompat_flags = payload[2]
        ros_msg.compat_flags = payload[3]
        ros_msg.seq = payload[4]
        ros_msg.sysid = payload[5]
        ros_msg.compid = payload[6]
        
        # msgid is 24-bit in MAVLink 2
        ros_msg.msgid = (payload[9] << 16) | (payload[8] << 8) | payload[7]
        
        # checksum and payload
        # This is a bit manual, but effective for testing
        import struct
        ros_msg.payload64 = []
        
        # Payload starts at index 10
        # MAVLink 2 header is 10 bytes. Checksum is last 2 bytes.
        # Everything between is payload.
        payload_data = payload[10:-2]
        
        # Pad payload to 8-byte boundary for uint64_array
        padded_payload = payload_data + b'\x00' * ((8 - len(payload_data) % 8) % 8)
        for i in range(0, len(padded_payload), 8):
            val = struct.unpack('<Q', padded_payload[i:i+8])[0]
            ros_msg.payload64.append(val)

        # Checksum (last 2 bytes)
        ros_msg.checksum = struct.unpack('<H', payload[-2:])[0]

        self.publisher_.publish(ros_msg)
        self.get_logger().info(f'Published MAVLink STATUSTEXT: {text}')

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
