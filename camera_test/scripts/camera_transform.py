#!/usr/bin/env python3

import rospy
import tf2_ros
from geometry_msgs.msg import TransformStamped, Vector3, Quaternion
import tf2_geometry_msgs
import yaml
import tf_conversions  # For easy quaternion calculations
from tf.transformations import quaternion_from_euler

class CameraTFAdjuster:
    def __init__(self, file_path):
        rospy.init_node('camera_tf_adjuster')

        self.tfBuffer = tf2_ros.Buffer()
        self.listener = tf2_ros.TransformListener(self.tfBuffer)
        self.broadcaster = tf2_ros.TransformBroadcaster()
        # Initialize start_point and other necessary attributes here
        self.initial_position = None  # Placeholder for the initial position
        self.initial_orientation = None  # Placeholder for the initial orientation

        self.start_point = self.load_start_point(file_path)
        self.base_frame = 'base_link'
        self.target_frame = 'camera_link'
        self.source_frame = 'camera_link'
        self.start_point_camera_frame_id = 'start_point_camera'  # Unique frame ID for the start point
        # Flag to control the broadcasting loop
        self.is_broadcasting = True

    def load_start_point(self, file_path):
        with open(file_path, 'r') as file:
            data = yaml.safe_load(file)
            return data['start_point']  
            
            
    def capture_initial_position(self, target_frame, source_frame):
        try:
            initial_transform = self.tfBuffer.lookup_transform(target_frame, source_frame, rospy.Time(0), rospy.Duration(1.0))
            self.initial_position = initial_transform.transform.translation
            self.initial_orientation = initial_transform.transform.rotation
            rospy.loginfo("Initial position and orientation captured successfully.")
        except (tf2_ros.LookupException, tf2_ros.ConnectivityException, tf2_ros.ExtrapolationException) as e:
            rospy.logerr(f"Error capturing initial camera_link transform: {e}")
            self.initial_position = None
            self.initial_orientation = None

    def broadcast_start_point_transform(self):
        #rate = rospy.Rate(10)
        
        try:
            now = rospy.Time.now()
            if self.tfBuffer.can_transform(self.target_frame, self.source_frame, rospy.Time(0), rospy.Duration(1.0)):
                # Get current transform from camera_link to map
                current_transform = self.tfBuffer.lookup_transform(self.target_frame, self.source_frame, rospy.Time(0))
                    
                # Create a transform for start_point_camera
                start_point_transform = TransformStamped()
                start_point_transform.header.stamp = now
                start_point_transform.header.frame_id = self.target_frame
                start_point_transform.child_frame_id = self.start_point_camera_frame_id
                # Apply the initial offset to current_transform's translation
                start_point_transform.transform.translation.x = self.start_point[0] + current_transform.transform.translation.x
                start_point_transform.transform.translation.y = self.start_point[1] + current_transform.transform.translation.y
                start_point_transform.transform.translation.z = self.start_point[2] + current_transform.transform.translation.z
                start_point_transform.transform.rotation = current_transform.transform.rotation

                self.broadcaster.sendTransform(start_point_transform)
        except (tf2_ros.LookupException, tf2_ros.ConnectivityException, tf2_ros.ExtrapolationException) as e:
            rospy.logerr("Error broadcasting transforms: %s" % str(e))
            #rate.sleep()

    def adjust_and_broadcast(self, target_frame, source_frame):
        if self.initial_position is None or self.initial_orientation is None:
            rospy.loginfo("Initial position and orientation not set. Attempting to capture...")
            self.capture_initial_position(target_frame, source_frame)

            # Check again after attempting to capture
            if self.initial_position is None or self.initial_orientation is None:
                rospy.logerr("Unable to capture initial position and orientation. Aborting adjustment.")
                return

        try:
            current_transform = self.tfBuffer.lookup_transform(target_frame, source_frame, rospy.Time(0))
            relative_translation = Vector3()
            # Fix the syntax error and ensure initial_position is not None
            relative_translation.x = self.start_point[0] + current_transform.transform.translation.x - self.initial_position.x
            relative_translation.y = self.start_point[1] + current_transform.transform.translation.y - self.initial_position.y
            relative_translation.z = self.start_point[2] + current_transform.transform.translation.z - self.initial_position.z

            adjusted_transform = TransformStamped()
            adjusted_transform.header.stamp = rospy.Time.now()
            adjusted_transform.header.frame_id = target_frame
            adjusted_transform.child_frame_id = source_frame
            adjusted_transform.transform.translation = relative_translation
            adjusted_transform.transform.rotation = current_transform.transform.rotation

            self.broadcaster.sendTransform(adjusted_transform)
        except (tf2_ros.LookupException, tf2_ros.ConnectivityException, tf2_ros.ExtrapolationException) as e:
            rospy.logerr(f"Error adjusting camera_link transform: {e}")
       
    def stop_broadcasting(self):
        self.is_broadcasting = False     
            
    def start_tracking(self):
        # Initial offset calculation based on the start_point might go here
        while not rospy.is_shutdown():
            try:
                current_transform = self.tfBuffer.lookup_transform(target_frame, source_frame, rospy.Time(0))
                # Apply any dynamic adjustments to position and/or rotation here
                adjusted_transform = TransformStamped()
                # Setup adjusted_transform based on current_transform and any offsets or adjustments
                # ...
                self.broadcaster.sendTransform(adjusted_transform)
            except (tf2_ros.LookupException, tf2_ros.ConnectivityException, tf2_ros.ExtrapolationException) as e:
                rospy.logerr("Error updating transform: %s" % str(e))
            rospy.sleep(desired_update_frequency)

    def run(self):
        rate = rospy.Rate(1)  # 1 Hz
        while not rospy.is_shutdown():
            #self.capture_initial_position()
            self.broadcast_start_point_transform()
            self.adjust_and_broadcast(self.target_frame, self.source_frame)
            rate.sleep()

if __name__ == '__main__':
    file_path = "/home/lane/catkin_ws/src/Barktographers/camera_test/yaml/qr_coordinates.yaml"
    adjuster = CameraTFAdjuster(file_path)
    adjuster.run()
