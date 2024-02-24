#!/usr/bin/env python3

import rospy
from std_msgs.msg import String
import json
from pyzbar.pyzbar import decode
import numpy as np
import cv2
import pyrealsense2 as rs

target_room_number = None  # Global variable to store the target room number

def room_callback(msg):
    global target_room_number
    target_room_number = msg.data.strip()
    rospy.loginfo(f"Received target room number: {target_room_number}")

def main():
    global target_room_number

    rospy.init_node('qr_code_scanner')
    rospy.Subscriber('target_room', String, room_callback)

    # Initialize RealSense pipeline
    pipeline = rs.pipeline()
    config = rs.config()
    config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)
    pipeline.start(config)

    rospy.loginfo("QR code scanner node initialized. Waiting for target room number...")

    try:
        while not rospy.is_shutdown():
            # Wait for the target room number to be received
            if target_room_number is None:
                rospy.sleep(1)  # Sleep to wait for the target room number to be published
                continue

            #rospy.loginfo("Scanning for QR code...")

            # Wait for the next set of frames
            frames = pipeline.wait_for_frames()
            color_frame = frames.get_color_frame()
            if not color_frame:
                continue

            # Convert RealSense frame to a numpy array
            color_image = np.asanyarray(color_frame.get_data())

            # Display the color frame
            cv2.imshow('RealSense Camera Stream', color_image)

            # Decode QR code
            decoded_objects = decode(color_image)

            if decoded_objects:
                rospy.loginfo("QR code(s) detected.")
                for obj in decoded_objects:
                    rospy.loginfo("Decoding QR code...")
                    qr_data = json.loads(obj.data.decode('utf-8'))
                    room_number = qr_data.get('Room')
                    rospy.loginfo(f"Decoded QR code with room number: {room_number}")

                    if room_number and str(room_number).strip() == target_room_number:
                        rospy.loginfo(f"Scanned QR code matches the target room number: {target_room_number}. Destination reached.")
                    elif room_number:
                        rospy.loginfo(f"Scanned QR code does not match the target room number: {target_room_number}.")
                    else:
                        rospy.loginfo("QR code does not contain room information.")
            #else:
                #rospy.loginfo("No QR code detected.")

            cv2.waitKey(1)  # Required to update the display
            rospy.sleep(0.1)  # Sleep briefly to reduce CPU usage

    except KeyboardInterrupt:
        rospy.loginfo("Shutting down QR code scanner node.")
    finally:
        # Stop the RealSense pipeline and release resources
        pipeline.stop()
        cv2.destroyAllWindows()

if __name__ == '__main__':
    main()

