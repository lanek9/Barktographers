#!/usr/bin/env python3

"""
Project: Barktographers - Sensor Payload for Robotic Quadruped
Description: Verify ArUco tag in a saved image
Version 1.0
Author: Katie Lane - 2023-2024 Senior Design - ERAU ME Robotics
Date: 2024-04-29
"""

import numpy as np
import cv2
import json
import os
import rospy

"""
Script to test ArUco tag detection without using the camera stream
Load the tag image from the aruco_tags folder, detect the marker, display the ID number and description
on the tag in red
"""

# Load metadata from JSON
with open('/home/barktographers/catkin_ws/src/Barktographers/camera_test/json/aruco_tags_info.json', 'r') as file:
    tags_info = json.load(file)["tags"]
    print("Loaded metadata successfully.")
tags_data = {str(tag["id"]): tag for tag in tags_info}  # Ensure tag IDs are used as string keys
#print("Constructed tags_data successfully:", tags_data)

# Set up ArUco detection using the default parameters
aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)

# Assuming you're using a static image for this example
image_path = '/home/barktographers/catkin_ws/src/Barktographers/camera_test/aruco_tags/tag_2.png'  # Update this path with your image
frame = cv2.imread(image_path)

if frame is None:
    print("Failed to load image")
    exit()


# Detect ArUco tags in the image
corners, ids, rejectedImgPoints = cv2.aruco.detectMarkers(frame, aruco_dict)

# Print the detected corners
print("Detected corners:", corners)

# Print the detected tag IDs
print("Detected IDs:", ids)

# Print the rejected image points
print("Rejected image points:", rejectedImgPoints)

if ids is not None:
    # Process detected tags
    for i, tag_id in enumerate(ids.flatten()):
        # Process detected tags
        if ids is not None:
            for i, tag_id in enumerate(ids.flatten()):
                tag_id_str = str(tag_id)  # Convert to string if necessary
                # Lookup and use metadata
                if tag_id_str in tags_data:
                    metadata = tags_data[tag_id_str]
                    print(f"Detected tag {tag_id} with metadata: {metadata}")
                    #print("Detected tag", tag_id, "with metadata:", metadata)

                    # Example of using metadata: print all data associated with the tag
                    for key, value in metadata.items():
                        print(f"{key}: {value}")

                    # Drawing text on the frame
                    corner = corners[i][0]
                    top_left = tuple(corner[0].astype(int))  # place square in top left corner
                    # Display ID number and description on the tag in red
                    cv2.putText(frame, f"ID: {tag_id}, Desc: {metadata['description']}", top_left, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 204), 2)
else:
    print("No ArUco tags detected in the image.")


print("Detected IDs:", ids)


# Display the annotated image
try:
    cv2.imshow('Detected ArUco Tags', frame)
    
    # Wait for 'q' key to exit
    while True:
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
except KeyboardInterrupt:
    print("Interrupted by user.")
finally:
    cv2.destroyAllWindows()





