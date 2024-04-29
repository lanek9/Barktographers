#!/usr/bin/env python3

import pyrealsense2 as rs
import numpy as np
import cv2
import json

def load_metadata(json_file):
    """
    Load metadata from a JSON file.
    """
    with open(json_file, 'r') as file:
        data = json.load(file)
    return {item["id"]: item for item in data["tags"]}

def main():
    # Load metadata
    metadata = load_metadata('/home/lane/catkin_ws/src/Barktographers/camera_test/json/aruco_tags_info.json')

    # Configure depth and color streams from RealSense
    pipeline = rs.pipeline()
    config = rs.config()
    config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)
    config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)

    camera_matrix = np.array([
            [380.773284912109, 0, 318.193115234375],
            [0, 379.7900390625, 238.795227050781],
            [0, 0, 1]
        ], dtype=np.float32)
    dist_coeffs = np.array([-0.0563062429428101, 0.0664431601762772, 
                                     -0.00116475310642272, -0.00079997256398, 
                                     -0.0207314174622297], dtype=np.float32)
        
        # ArUco marker size in meters and offset correction from Script 1
    marker_length = 0.09525
    offset_correction = 0.0762    #0.0254

    # Start streaming from RealSense
    pipeline.start(config)

    try:
        # Set up ArUco detection
        aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)
        aruco_params = cv2.aruco.DetectorParameters_create()

        while True:
            # Wait for a coherent pair of frames (depth and color)
            frames = pipeline.wait_for_frames()
            color_frame = frames.get_color_frame()
            if not color_frame:
                continue

            # Convert images to numpy arrays
            color_image = np.asanyarray(color_frame.get_data())

            # Detect ArUco markers
            corners, ids, rejectedImgPoints = cv2.aruco.detectMarkers(color_image, aruco_dict, parameters=aruco_params)

            if ids is not None:
                # Draw detected markers
                cv2.aruco.drawDetectedMarkers(color_image, corners, ids)

                # Estimate poses of each marker and draw the axes
                rvecs, tvecs, _ = cv2.aruco.estimatePoseSingleMarkers(corners, marker_length, camera_matrix, dist_coeffs)
                for i, (rvec, tvec) in enumerate(zip(rvecs, tvecs)):
                    cv2.drawFrameAxes(color_image, camera_matrix, dist_coeffs, rvec, tvec, marker_length * 0.5)
                    distance_meters = np.linalg.norm(tvec) - offset_correction
                    distance_inches = distance_meters * 39.3701
                    cv2.putText(color_image, f"ID {ids[i][0]} Dist: {distance_inches:.2f}in", 
                            (int(corners[i][0][0][0]), int(corners[i][0][0][1]) - 15), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

            # Display the resulting frame
            cv2.imshow('RealSense', color_image)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    finally:
        # Stop streaming
        pipeline.stop()
        cv2.destroyAllWindows()

if __name__ == '__main__':
    main()

