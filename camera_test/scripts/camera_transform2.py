#!/usr/bin/env python3

import rospy
import tf2_ros
import tf2_geometry_msgs
from geometry_msgs.msg import TransformStamped

class InitialOffsetPublisher:
    def __init__(self):
        rospy.init_node('initial_offset_publisher')
        
        self.tfBuffer = tf2_ros.Buffer()
        self.listener = tf2_ros.TransformListener(self.tfBuffer)
        self.broadcaster = tf2_ros.TransformBroadcaster()
        
        # Wait for the transform to become available
        rospy.sleep(1)  # Adjust as necessary
        
        # Get the initial transform from camera_link to start_point_camera
        try:
            initial_transform = self.tfBuffer.lookup_transform('start_point_camera', 'camera_link', rospy.Time(0), rospy.Duration(3.0))
            self.initial_offset = initial_transform
        except (tf2_ros.LookupException, tf2_ros.ConnectivityException, tf2_ros.ExtrapolationException) as e:
            rospy.logerr('Could not get initial transform: %s' % str(e))
            self.initial_offset = None

    def publish_offset_transform(self):
        if self.initial_offset:
            # Modify the transform as needed to represent the desired offset
            # For example, you might invert it, adjust it, etc.
            
            # Here we directly use it assuming start_point_camera is where you want camera_link to start
            offset_transform = self.initial_offset
            offset_transform.header.stamp = rospy.Time.now()
            offset_transform.child_frame_id = 'camera_link'
            offset_transform.header.frame_id = 'start_point_camera'
            
            self.broadcaster.sendTransform(offset_transform)
        else:
            rospy.logerr('Initial offset not set. Cannot publish transform.')

if __name__ == '__main__':
    offset_publisher = InitialOffsetPublisher()
    rate = rospy.Rate(10)  # 10Hz
    while not rospy.is_shutdown():
        offset_publisher.publish_offset_transform()
        rate.sleep()

