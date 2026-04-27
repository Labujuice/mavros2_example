#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from mavros_msgs.msg import Mavlink
from pymavlink import mavutil
import struct

class MavlinkReceiver(Node):
    def __init__(self):
        super().__init__('mavlink_receiver')
        self.subscription = self.create_subscription(
            Mavlink,
            '/port_b/uas1/mavlink_source',
            self.listener_callback,
            10)
        self.get_logger().info('Mavlink Receiver Node started, listening on /port_b/uas1/mavlink_source')
        
        # Initialize mavlink for decoding
        self.mav = mavutil.mavlink.MAVLink(None)

    def listener_callback(self, ros_msg):
        # Reconstruct the raw MAVLink 2 packet from ROS 2 Mavlink message
        # Header: magic(1), len(1), incompat(1), compat(1), seq(1), sysid(1), compid(1), msgid(3) = 10 bytes
        header = struct.pack('<BBBBBBBBBB', 
            ros_msg.magic, 
            ros_msg.len, 
            ros_msg.incompat_flags, 
            ros_msg.compat_flags, 
            ros_msg.seq, 
            ros_msg.sysid, 
            ros_msg.compid,
            ros_msg.msgid & 0xFF,
            (ros_msg.msgid >> 8) & 0xFF,
            (ros_msg.msgid >> 16) & 0xFF
        )
        
        # Payload
        payload_bytes = b''
        for val in ros_msg.payload64:
            payload_bytes += struct.pack('<Q', val)
        
        # Trim payload to actual length
        payload_bytes = payload_bytes[:ros_msg.len]
        
        # Checksum
        checksum = struct.pack('<H', ros_msg.checksum)
        
        full_packet = header + payload_bytes + checksum
        
        try:
            # Decode using pymavlink
            msg = self.mav.parse_char(full_packet) # This is a bit tricky with parse_char for full buffer
            # Alternative: use decode() if available or manual parse
            # For simplicity in testing, we just check the msgid and raw data if parse fails
            
            if ros_msg.msgid == mavutil.mavlink.MAVLINK_MSG_ID_STATUSTEXT:
                # Manually unpack STATUSTEXT for verification
                # severity(1), text(50)
                severity = payload_bytes[0]
                text = payload_bytes[1:].decode('utf-8', errors='ignore').strip('\x00')
                self.get_logger().info(f'RECEIVE [STATUSTEXT]: {text} (Severity: {severity})')
            else:
                self.get_logger().info(f'RECEIVE [MSGID {ros_msg.msgid}]: sysid={ros_msg.sysid}, len={ros_msg.len}')
        except Exception as e:
            self.get_logger().error(f'Error decoding packet: {e}')

def main(args=None):
    rclpy.init(args=args)
    node = MavlinkReceiver()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
