#!/usr/bin/env python3

"""
Project: Barktographers - Sensor Payload for Robotic Quadruped
Description: Detect and Annotate ArUco tags in RealSense images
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
Script detects ArUco markers, displays the tag ID and description on the image in red
It also checks to see if the original user input goal has been reached by comparing the scanned
tag coordinates with the room number input from the launch command argument, if they match, 
the script prints the goal has been reached
"""

def load_metadata(json_file):
    with open(json_file, 'r') as file:
        data = json.load(file)
    return {item["id"]: item for item in data["tags"]}

class ArucoAnnotator:
    def __init__(self):
        rospy.loginfo("Initializing ArucoAnnotator...")
        self.bridge = CvBridge()  # Create a CvBridge to convert ROS images to OpenCV format
        # Load metadata from the specified file path
        self.metadata = load_metadata('/home/barktographers/catkin_ws/src/Barktographers/camera_test/json/aruco_tags_info.json')   # Update to correct file path
        # Subscribe to the image topic to receive camera images
        self.image_sub = rospy.Subscriber('/camera/color/image_raw', Image, self.image_callback)
        # Publisher to send out annotated images
        self.annotated_image_pub = rospy.Publisher('/annotated_image', Image, queue_size=10)
        # Set up ArUco marker detection by specifying the dictionary and parameters
        self.aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_6X6_250)
        self.aruco_params = aruco.DetectorParameters_create()
        
        # Retrieve the target room number from ROS parameters set via launch file or command line
        rospy.loginfo("Fetching parameters...")
        self.target_room_number = str(rospy.get_param('/plan_path4/room_number', '1'))
        rospy.loginfo(f"Room Number: {self.target_room_number}")  # Log the room number
        self.scanned_coordinates = None  # Initialize variable to hold coordinates of scanned tags
        
        


    # Callback function that is triggered when a new image is received
    def image_callback(self, msg):
        # Convert the received ROS image to an OpenCV image
        cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        # Detect ArUco markers in the image
        corners, ids, _ = aruco.detectMarkers(cv_image, self.aruco_dict, parameters=self.aruco_params)
        
        
        if ids is not None:
            for i, tag_id in enumerate(ids.flatten()):
                tag_id_str = str(tag_id)  # Convert the tag ID to string for dictionary lookup
                
                if tag_id_str in self.metadata:
                    # Retrieve metadata for the detected tag
                    tag_metadata = self.metadata[tag_id_str]
                    corner = corners[i][0]
                    top_left = tuple(corner[0].astype(int))
                    # Annotate the image with the tag ID and description
                    cv2.putText(cv_image, f"ID: {tag_id}, Desc: {tag_metadata['description']}", top_left, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
                    rospy.loginfo(f"Annotated Tag ID: {tag_id}, Description: {tag_metadata['description']}")
                    
                    # Check if the scanned tag's coordinates match the target room's coordinates
                    self.scanned_coordinates = np.array(tag_metadata['coordinates'])
                    target_coordinates = np.array(self.metadata[self.target_room_number]['coordinates'])
                    if np.allclose(self.scanned_coordinates, target_coordinates):
                        rospy.loginfo("GOAL REACHED: Detected target ArUco tag with matching coordinates.")
                    #else:
                        #rospy.loginfo("Goal Not Reached: Detected target ArUco tag, but coordinates do not match.")
                    
        #else:
            #rospy.loginfo("No ArUco tags detected.")
            
        

        # Convert the annotated OpenCV image back to a ROS image message
        annotated_image_msg = self.bridge.cv2_to_imgmsg(cv_image, "bgr8")
        # Publish the annotated image
        self.annotated_image_pub.publish(annotated_image_msg)

if __name__ == '__main__':
    rospy.init_node('aruco_annotator')
    annotator = ArucoAnnotator()
    rospy.loginfo("ArucoAnnotator node is running")
    rospy.spin()

