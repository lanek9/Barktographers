#!/usr/bin/env python3

"""
Project: Barktographers - Sensor Payload for Robotic Quadruped
Description: Display RealSense Camera Stream
Version 1.0
Author: Katie Lane - 2023-2024 Senior Design - ERAU ME Robotics
Date: 2024-04-29
"""

import pyrealsense2 as rs
import numpy as np
import cv2

"""
Script to display the RealSense real time camera stream in an OpenCV Window to display camera stream without using RVIZ
"""

# Initialize RealSense pipeline
pipeline = rs.pipeline()
config = rs.config()

# Set up the configuration for the color stream at 640x480 resolution and 30 fps in BGR format
config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)

# Start the pipeline with the specified configuration
pipeline.start(config)

try:
    # Continuously execute the loop until a break condition is met
    while True:
        # Wait for the next set of frames from the pipeline
        frames = pipeline.wait_for_frames()

        # Get the color frame from the captured frames
        color_frame = frames.get_color_frame()
        # If no color frame is received, skip the rest of the loop
        if not color_frame:
            continue

        # Convert the color frame to a numpy array for image processing
        color_image = np.asanyarray(color_frame.get_data())

        # Display the color image in an OpenCV window titled 'RealSense Camera Stream'
        cv2.imshow('RealSense Camera Stream', color_image)

        # Check if the 'q' key is pressed; if it is, exit the loop
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    # Stop the pipeline and release resources
    pipeline.stop()
    # Close all OpenCV windows
    cv2.destroyAllWindows()
