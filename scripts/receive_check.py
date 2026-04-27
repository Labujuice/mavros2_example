#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from mavros_msgs.msg import Mavlink
from pymavlink import mavutil
import struct

class MavlinkReceiver(Node):
    def __init__(self):
        super().__init__('mavlink_receiver')
        self.subscription = self.create_subscription(
            Mavlink,
            '/port_b/mavlink_source',
            self.listener_callback,
            qos_profile_sensor_data)
        self.get_logger().info('Mavlink Receiver Node started (Best Effort QoS)')

    def listener_callback(self, ros_msg):
        # In MAVROS 2, ros_msg.msgid is the actual MAVLink Message ID.
        # STATUSTEXT ID is 253.
        
        if ros_msg.msgid == 253:  # MAVLINK_MSG_ID_STATUSTEXT
            try:
                # Reconstruct payload from payload64
                payload_bytes = b''
                for val in ros_msg.payload64:
                    payload_bytes += struct.pack('<Q', val)
                
                # Trim to actual length
                payload_bytes = payload_bytes[:ros_msg.len]
                
                # STATUSTEXT structure: severity(1), text(50)
                if len(payload_bytes) >= 1:
                    severity = payload_bytes[0]
                    text = payload_bytes[1:].decode('utf-8', errors='ignore').strip('\x00')
                    self.get_logger().info(f'RECEIVE [STATUSTEXT]: "{text}" (Severity: {severity}, SysID: {ros_msg.sysid})')
            except Exception as e:
                self.get_logger().error(f'Failed to parse STATUSTEXT: {e}')
        
        elif ros_msg.msgid == 0:
            self.get_logger().info(f'RECEIVE [HEARTBEAT] from SysID: {ros_msg.sysid}')
        
        else:
            # Uncomment for debugging other messages
            # self.get_logger().info(f'RECEIVE [MSGID {ros_msg.msgid}]: sysid={ros_msg.sysid}, len={ros_msg.len}')
            pass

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
