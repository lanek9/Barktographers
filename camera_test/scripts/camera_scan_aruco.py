#!/usr/bin/env python3

"""
Project: Barktographers - Sensor Payload for Robotic Quadruped
Description: Detect ArUco Markers
Version 1.0
Author: Katie Lane - 2023-2024 Senior Design - ERAU ME Robotics
Date: 2024-04-29
"""

import pyrealsense2 as rs
import numpy as np
import cv2
import json

"""
Script to detect ArUco tags, estimate the pose of the tag in 3D space, estimate the distance between the camera and the tag, display in Open CV window
"""

def load_metadata(json_file):
    """
    Load metadata from the aruco tag JSON file.
    """
    with open(json_file, 'r') as file:
        data = json.load(file)
    return {item["id"]: item for item in data["tags"]}

def main():
    # Load metadata from aruco tag JSON file that contains ID, coordinates, and description about tag
    metadata = load_metadata('/home/barktographers/catkin_ws/src/Barktographers/camera_test/json/aruco_tags_info.json')   # Change file path to correct file path 

    # Initialize the RealSense pipeline
    pipeline = rs.pipeline()
    # Create a configuration object for the pipeline
    config = rs.config()
    # Enable depth stream from the camera with specified settings
    config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)
    # Enable color stream from the camera with specified settings
    config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)


    # Define camera intrinsic parameters with numpy array   (Intrinsic parameters found by running 'rs-enumerate-devices -c | more'  command in terminal and scrolling until you find correct parameters)
    camera_matrix = np.array([
            [380.773284912109, 0, 318.193115234375],
            [0, 379.7900390625, 238.795227050781],
            [0, 0, 1]
        ], dtype=np.float32)
    
    # Define distortion coeefficients with numpy array (also found in enumerate devices print out)
    dist_coeffs = np.array([-0.0563062429428101, 0.0664431601762772, 
                                     -0.00116475310642272, -0.00079997256398, 
                                     -0.0207314174622297], dtype=np.float32)
        

    # Define the physical size of the ArUco marker and the offset for correction
    marker_length = 0.09525       # size of marker in meters
    offset_correction = 0.0762    # in meters - should be measured to calculate offset for a more accurate distance reading

    # Start the pipeline using the configuration
    pipeline.start(config)


    try:
        # Set up parameters for detecting ArUco markers
        aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)
        aruco_params = cv2.aruco.DetectorParameters_create()

        # Continuous loop to process incoming frames
        while True:
            # Wait for a coherent pair of frames: depth and color
            frames = pipeline.wait_for_frames()
            color_frame = frames.get_color_frame()
            if not color_frame:
                continue

            # Convert color frame to a numpy array
            color_image = np.asanyarray(color_frame.get_data())

            # Detect ArUco markers in the color image
            corners, ids, rejectedImgPoints = cv2.aruco.detectMarkers(color_image, aruco_dict, parameters=aruco_params)

            if ids is not None:
                # Draw the detected markers' borders and their IDs on the color image
                cv2.aruco.drawDetectedMarkers(color_image, corners, ids)

                # Estimate pose of each marker and draw axes
                rvecs, tvecs, _ = cv2.aruco.estimatePoseSingleMarkers(corners, marker_length, camera_matrix, dist_coeffs)
                for i, (rvec, tvec) in enumerate(zip(rvecs, tvecs)):
                    cv2.drawFrameAxes(color_image, camera_matrix, dist_coeffs, rvec, tvec, marker_length * 0.5)
                    distance_meters = np.linalg.norm(tvec) - offset_correction   # Calculate distance between camera and tag in meters
                    distance_inches = distance_meters * 39.3701                 # Convert meters to inches
                    # Display the distance in Red in inches on the image
                    cv2.putText(color_image, f"ID {ids[i][0]} Dist: {distance_inches:.2f}in", 
                            (int(corners[i][0][0][0]), int(corners[i][0][0][1]) - 15), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)    # (0,0,255)  represents the color of the text in BGR

            # Display the resulting frame
            cv2.imshow('RealSense', color_image)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    finally:
        # Stop streaming and close all OpenCV windows
        pipeline.stop()
        cv2.destroyAllWindows()

if __name__ == '__main__':
    main()

