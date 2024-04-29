#!/usr/bin/env python3

"""
Project: Barktographers - Sensor Payload for Robotic Quadruped
Description: Detect ArUco Tags
Version 1.0
Author: Katie Lane - 2023-2024 Senior Design - ERAU ME Robotics
Date: 2024-04-29
"""

import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import cv2.aruco as aruco
import json
import numpy as np

"""
Script to detect ArUco tags, calculate distance between camera and tag using the RealSense intrinsic parameters, 
display axis, square around detected marker, tag ID number and distance in red on the image
"""

def load_metadata(json_file):
    # Open and read the specified JSON file containing metadata
    with open(json_file, 'r') as file:
        data = json.load(file)
    # Return a dictionary comprehension that extracts IDs as keys and corresponding items as values
    return {item["id"]: item for item in data["tags"]}

class ArucoAnnotator:
    def __init__(self):
        # Log information indicating that the ArucoAnnotator is initializing
        rospy.loginfo("Initializing ArucoAnnotator...")

        # Instantiate CvBridge to convert between ROS Image messages and OpenCV images
        self.bridge = CvBridge()

        # Load ArUco marker metadata from a specified file path
        self.metadata = load_metadata('/home/barktographers/catkin_ws/src/Barktographers/camera_test/json/aruco_tags_info.json')   # Change to correct file path location

        # Subscribe to the ROS topic that provides raw camera images
        self.image_sub = rospy.Subscriber('/camera/color/image_raw', Image, self.image_callback)

        # Set up a ROS publisher to publish annotated images
        self.annotated_image_pub = rospy.Publisher('/annotated_image', Image, queue_size=10)

        # Define which ArUco dictionary to use for marker detection
        self.aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_6X6_250)

        # Set parameters for ArUco detection
        self.aruco_params = aruco.DetectorParameters_create()
        
        # Define the camera matrix (intrinsic parameters)
        self.camera_matrix = np.array([
            [380.773284912109, 0, 318.193115234375],
            [0, 379.7900390625, 238.795227050781],
            [0, 0, 1]
        ], dtype=np.float32)

        # Define the distortion coefficients for the camera
        self.dist_coeffs = np.array([-0.0563062429428101, 0.0664431601762772, 
                                     -0.00116475310642272, -0.00079997256398, 
                                     -0.0207314174622297], dtype=np.float32)
        
        # Define the physical size of the ArUco markers and an offset correction
        self.marker_length = 0.09525
        self.offset_correction = 0.0762  


    def image_callback(self, msg):
        # Convert the ROS image message to an OpenCV image
        cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        # Detect ArUco markers in the OpenCV image
        corners, ids, _ = aruco.detectMarkers(cv_image, self.aruco_dict, parameters=self.aruco_params)
        
        if ids is not None:
            # Draw the outlines of the detected markers in the image
            aruco.drawDetectedMarkers(cv_image, corners, ids)

            # Estimate the pose of each marker
            rvecs, tvecs, _ = aruco.estimatePoseSingleMarkers(corners, self.marker_length, self.camera_matrix, self.dist_coeffs)

            for i, (rvec, tvec) in enumerate(zip(rvecs, tvecs)):

                # Draw the axes for each marker in the image
                cv2.drawFrameAxes(cv_image, self.camera_matrix, self.dist_coeffs, rvec, tvec, self.marker_length * 0.5)

                # Calculate the distance from the camera to the marker and correct it with the offset
                distance_meters = np.linalg.norm(tvec) - self.offset_correction

                # Convert the distance from meters to inches
                distance_inches = distance_meters * 39.3701

                # Overlay the ID and distance of each marker on the image
                cv2.putText(cv_image, f"ID {ids[i][0]} Dist: {distance_inches:.2f}in", 
                            (int(corners[i][0][0][0]), int(corners[i][0][0][1]) - 15), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
                

        # Convert the annotated OpenCV image back to a ROS image message
        annotated_image_msg = self.bridge.cv2_to_imgmsg(cv_image, "bgr8")

        # Publish the annotated image to a ROS topic
        self.annotated_image_pub.publish(annotated_image_msg)

if __name__ == '__main__':
    # Initialize the ROS node for the ArucoAnnotator
    rospy.init_node('aruco_annotator')
    # Create an instance of the ArucoAnnotator
    annotator = ArucoAnnotator()
    # Log that the ArucoAnnotator node is now running
    rospy.loginfo("ArucoAnnotator node is running")
    # Keep the node running
    rospy.spin()

