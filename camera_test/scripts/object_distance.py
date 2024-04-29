#!/usr/bin/env python3

"""
Project: Barktographers - Sensor Payload for Robotic Quadruped
Description: Detect Object Distance based on Depth Data
Version 1.0
Author: Katie Lane - 2023-2024 Senior Design - ERAU ME Robotics
Date: 2024-04-29
"""

import rospy
import numpy as np
import cv2  # Import OpenCV
from sensor_msgs.msg import Image
from std_msgs.msg import Float32
from cv_bridge import CvBridge, CvBridgeError

"""
Script to use RealSense depth image, display the depth image in color, calculate the distance from the
camera to an object in front of the camera using the depth data and display the distance on the depth image in inches, text in white
"""

class DepthCalculatorNode:
    def __init__(self):
        # Initialize ROS node
        rospy.init_node('object_distance', anonymous=True)
        
        # Subscriber to depth image topic - original depth image from RealSense - in grayscale
        self.depth_subscriber = rospy.Subscriber('/camera/depth/image_rect_raw', Image, self.depth_callback)
        
        # Publisher for object distance
        self.distance_publisher = rospy.Publisher('/object_distance', Float32, queue_size=10)
        
        # Publisher for depth image with overlay
        self.image_publisher = rospy.Publisher('/camera/depth/overlay', Image, queue_size=10)  # New publisher for the overlay image
        
        # Initialize CvBridge
        self.bridge = CvBridge()

        # Log initialization message
        rospy.loginfo("Depth calculator node has started. Listening for depth images.")

    def depth_callback(self, data):
        try:
            # Convert ROS image message to OpenCV image with depth information in millimeters
            cv_depth_image = self.bridge.imgmsg_to_cv2(data, desired_encoding='passthrough')

            # Normalize the depth image to fall between 0 and 255 for visualization
            cv_depth_image_normalized = cv2.normalize(cv_depth_image, None, 0, 255, cv2.NORM_MINMAX)
            # Convert normalized image to 8-bit before applying the color map
            cv_depth_image_normalized_8u = np.uint8(cv_depth_image_normalized)
            # Apply color map to the normalized image for better visualization of depth
            cv_depth_image_colored = cv2.applyColorMap(cv_depth_image_normalized_8u, cv2.COLORMAP_JET)

            # Convert depth values from millimeters to meters for calculations
            cv_image_meters = cv_depth_image * 0.001

            # Define a central region of interest (ROI) for distance calculation
            height, width = cv_image_meters.shape
            central_width = width // 4
            central_height = height // 4
            roi = cv_image_meters[height//2 - central_height//2:height//2 + central_height//2,
                              width//2 - central_width//2:width//2 + central_width//2]

            # Filter the ROI to ignore values outside a certain range (e.g., 0 to 1.524 meters = 60 inches = 5 ft)
            valid_distances = roi[(roi > 0) & (roi <= 1.524)]

            if valid_distances.size > 0:
                # Find the minimum distance within the ROI and convert it to inches
                min_distance_in_roi_meters = np.min(valid_distances)  # distance in meters
                min_distance_in_roi_inches = min_distance_in_roi_meters * 39.3701   # meters converted to inches

                # Define the text to overlay (showing minimum distance in inches)
                text = f"Object Distance: {min_distance_in_roi_inches:.2f} inches"
                rospy.loginfo(text)

                # Overlay the text on the colored depth image
                cv2.putText(cv_depth_image_colored, text, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)  # White color for text

                # Publish the modified depth image with the overlay
                self.image_publisher.publish(self.bridge.cv2_to_imgmsg(cv_depth_image_colored, "bgr8"))

                # Publish the minimum distance in inches
                self.distance_publisher.publish(Float32(min_distance_in_roi_inches))
            else:
                # Optionally publish 0 or another value indicating no object within the specified range
                self.distance_publisher.publish(Float32(0))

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

