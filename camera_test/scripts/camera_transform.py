#!/usr/bin/env python3

import rospy
import tf2_ros
from geometry_msgs.msg import TransformStamped
import yaml

class CameraTFAdjuster:
    def __init__(self, file_path):
        rospy.init_node('camera_tf_adjuster')

        self.tfBuffer = tf2_ros.Buffer()
        self.listener = tf2_ros.TransformListener(self.tfBuffer)
        self.broadcaster = tf2_ros.TransformBroadcaster()

        self.start_point = self.load_start_point(file_path)

    def load_start_point(self, file_path):
        with open(file_path, 'r') as file:
            data = yaml.safe_load(file)
            return data['start_point']  

    def adjust_and_broadcast(self):
        source_frame = 'camera_link'
        target_frame = 'map'  

        try:
            # Ensure the frame is available and get the current transform
            if self.tfBuffer.can_transform(target_frame, source_frame, rospy.Time(0), rospy.Duration(4.0)):
                current_transform = self.tfBuffer.lookup_transform(target_frame, source_frame, rospy.Time(0))

                rospy.loginfo(f"Current position: {current_transform.transform.translation}")

                # Adjust and log the desired position
                rospy.loginfo(f"Adjusting to position: {self.start_point}")

                # Create an adjusted transform based on the start point
                adjusted_transform = TransformStamped()
                adjusted_transform.header.stamp = rospy.Time.now()
                adjusted_transform.header.frame_id = target_frame
                adjusted_transform.child_frame_id = source_frame
                adjusted_transform.transform.translation.x = self.start_point[0]
                adjusted_transform.transform.translation.y = self.start_point[1]
                adjusted_transform.transform.translation.z = self.start_point[2]
                
                
                adjusted_transform.transform.rotation = current_transform.transform.rotation

                # Broadcast the adjusted transform
                self.broadcaster.sendTransform(adjusted_transform)
        except (tf2_ros.LookupException, tf2_ros.ConnectivityException, tf2_ros.ExtrapolationException) as e:
            rospy.logerr("Error adjusting camera_link transform: %s" % str(e))

    def run(self):
        rate = rospy.Rate(10)  # 10 Hz
        while not rospy.is_shutdown():
            self.adjust_and_broadcast()
            rate.sleep()

if __name__ == '__main__':
    file_path = "/home/lane/catkin_ws/src/Barktographers/camera_test/yaml/qr_coordinates.yaml"
    adjuster = CameraTFAdjuster(file_path)
    adjuster.run()
