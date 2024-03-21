#!/usr/bin/env python3


import numpy as np
import cv2
import json
import os
import rospy


# Load metadata from JSON
with open('/home/lane/catkin_ws/src/Barktographers/camera_test/json/aruco_tags_info.json', 'r') as file:
    tags_info = json.load(file)["tags"]
    print("Loaded metadata successfully.")
tags_data = {str(tag["id"]): tag for tag in tags_info}  # Ensure tag IDs are used as string keys
#print("Constructed tags_data successfully:", tags_data)

# Set up ArUco detection using the default parameters
aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)

# Assuming you're using a static image for this example
image_path = '/home/lane/catkin_ws/src/Barktographers/camera_test/aruco_tags/tag_2.png'  # Update this path with your image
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

                    # Optional: Drawing text on the frame for demonstration
                    corner = corners[i][0]
                    top_left = tuple(corner[0].astype(int))  # Change to bottom_left for better visibility
                    cv2.putText(frame, f"ID: {tag_id}, Desc: {metadata['description']}", top_left, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 204), 2)
else:
    print("No ArUco tags detected in the image.")


print("Detected IDs:", ids)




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






'''
def load_metadata(json_file):
    """
    Load metadata from a JSON file.
    """
    with open(json_file, 'r') as file:
        data = json.load(file)
    return {item["id"]: item for item in data["tags"]}  # Create a dictionary with ID as key

def detect_and_display_tag_info(image_path, metadata, aruco_dict_type=cv2.aruco.DICT_6X6_250):
    """
    Detect ArUco tags in an image, display their metadata.
    """
    # Load the image
    image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    frame = np.pad(image, pad_width=100, constant_values=255)
    
    if image is None:
        print("Error: Image could not be loaded.")
        return

    # Initialize the ArUco dictionary and parameters
    aruco_dict = cv2.aruco.Dictionary_get(aruco_dict_type)
    parameters = cv2.aruco.DetectorParameters_create()

    # Detect ArUco markers in the image
    corners, ids, rejectedImgPoints = cv2.aruco.detectMarkers(image, aruco_dict, parameters=parameters)

    if ids is not None:
        for i, tag_id in enumerate(ids.flatten()):
            tag_id_str = str(tag_id)
            if tag_id_str in metadata:
                tag_metadata = metadata[tag_id_str]
                print(f"Detected tag {tag_id} with metadata: {tag_metadata}")
            else:
                print(f"Tag ID {tag_id} was detected, but no metadata was found.")
    else:
        print("No ArUco tags detected in the image.")

# Example usage
if __name__ == '__main__':
    json_file = '/home/lane/catkin_ws/src/Barktographers/camera_test/aruco_tags_info.json'  # Path to your JSON file
    image_path = '/home/lane/catkin_ws/src/Barktographers/camera_test/aruco_tags/tag_1.png'  # Path to the ArUco tag image you want to verify

    # Load metadata
    metadata = load_metadata(json_file)

    # Detect ArUco tag in the image and display its metadata
    detect_and_display_tag_info(image_path, metadata)
'''




