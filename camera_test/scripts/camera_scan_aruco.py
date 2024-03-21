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
                for i, tag_id in enumerate(ids.flatten()):
                    tag_id_str = str(tag_id)
                    if tag_id_str in metadata:
                        tag_metadata = metadata[tag_id_str]
                        print(f"Detected tag {tag_id} with metadata: {tag_metadata}")

                        # Draw detected markers and their ID
                        cv2.aruco.drawDetectedMarkers(color_image, corners, ids)

                        # Display the metadata
                        corner = corners[i][0]
                        top_left = tuple(corner[0].astype(int))
                        cv2.putText(color_image, f"ID: {tag_id}, Desc: {tag_metadata['description']}", top_left, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
            else:
                print("No ArUco tags detected.")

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

