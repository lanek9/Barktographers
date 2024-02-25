#!/usr/bin/env python3

import rospy
import numpy as np
from sensor_msgs.msg import Image
from std_msgs.msg import Float32
from cv_bridge import CvBridge, CvBridgeError

class DepthCalculatorNode:
    def __init__(self):
        # Initialize ROS node
        rospy.init_node('object_distance', anonymous=True)
        
        # Subscriber to depth image topic
        self.depth_subscriber = rospy.Subscriber('/camera/depth/image_rect_raw', Image, self.depth_callback)
        
        # Publisher for object distance
        self.distance_publisher = rospy.Publisher('/object_distance', Float32, queue_size=10)
        
        # Initialize CvBridge
        self.bridge = CvBridge()

        # Log initialization message
        rospy.loginfo("Depth calculator node has started. Listening for depth images.")

    def depth_callback(self, data):
        try:
            # Convert ROS image message to OpenCV image
            cv_image = self.bridge.imgmsg_to_cv2(data, desired_encoding='passthrough')

            # Convert depth values from millimeters to meters
            cv_image_meters = cv_image * 0.001  # Assuming depth values are in millimeters, convert to meters

            # Define a central region of interest (ROI)
            height, width = cv_image.shape
            central_width = width // 4  # Taking a central slice of 1/4th the total width
            central_height = height // 4  # Taking a central slice of 1/4th the total height
            roi = cv_image_meters[height//2 - central_height//2:height//2 + central_height//2,
                   width//2 - central_width//2:width//2 + central_width//2]

            # Log ROI values for debugging
            rospy.loginfo(f"ROI values: {roi}")

            # Filter the ROI to ignore values outside the 0 to 1.524 meters range
            valid_distances = roi[(roi > 0) & (roi <= 1.524)]
            rospy.loginfo(f"Valid distances: {valid_distances}")

            if valid_distances.size > 0:
                # If there are valid distances, find the minimum
                min_distance_in_roi = np.min(valid_distances)
                rospy.loginfo(f"Minimum distance: {min_distance_in_roi}")
                if min_distance_in_roi <= 1.524:  # Check if minimum distance is within 5 feet (1.524 meters)
                    rospy.loginfo("STOP: Object detected within 5 feet directly in front of the camera.")
                    self.distance_publisher.publish(min_distance_in_roi)
                else:
                    # If the minimum distance is greater than 5 feet, path is clear
                    rospy.loginfo("Path clear. No object within 5 feet detected.")
                    self.distance_publisher.publish(Float32(0))  # Optionally publish 0 or another value indicating no object within 5 feet
            else:
                # If there are no valid distances within the range, indicate that the path is clear
                rospy.loginfo("Path clear. No object within 5 feet detected.")
                self.distance_publisher.publish(Float32(0))  # Optionally publish 0 or another value indicating no object within 5 feet

        except CvBridgeError as e:
            rospy.logerr(f"CvBridge Error: {e}")
        except Exception as e:
            rospy.logerr(f"Unexpected error: {e}")

if __name__ == '__main__':
    depth_calculator_node = DepthCalculatorNode()
    try:
        rospy.spin()
    except rospy.ROSInterruptException:
        rospy.loginfo("Depth calculator node shut down.")

