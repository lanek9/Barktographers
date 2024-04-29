#!/usr/bin/env python3

"""
Project: Barktographers - Sensor Payload for Robotic Quadruped
Description: Generate ArUco Tags
Version 1.0
Author: Katie Lane - 2023-2024 Senior Design - ERAU ME Robotics
Date: 2024-04-29
"""

import cv2
import json
import numpy as np
import os

"""
Script to generate unique ArUco tags. 
Json_file should be changed to correct file path where aruco tag JSON is located. 
Update num_tags variable to number of tags to generate
"""

# Load metadata from JSON file
def load_metadata(json_file):
    """
    Open and read metadata from a JSON file, returning a list of tags.
    :param json_file: The file path to the JSON file containing metadata.
    :return: A list of metadata items for each tag.
    """
    with open(json_file, 'r') as file:
        data = json.load(file)
    return data["tags"]  # Extract and return only the 'tags' part of the JSON.

# Function to add a white border around an image
def add_white_border(img, border_size=10):
    """
    Adds a white border around an existing image.
    :param img: The original image array.
    :param border_size: Integer defining the thickness of the border to add on all sides.
    :return: The new image with a white border.
    """
    height, width = img.shape[:2]  # Get the dimensions of the original image
    new_width = width + 2 * border_size  # Calculate the new width including the border
    new_height = height + 2 * border_size  # Calculate the new height including the border
    # Create a new white image of calculated dimensions
    img_with_border = np.ones((new_height, new_width), dtype=np.uint8) * 255
    # Insert the original image in the center of the new white image
    img_with_border[border_size:border_size + height, border_size:border_size + width] = img
    return img_with_border  # Return the image with the added border


# Generate ArUco tags and associate them with metadata
def generate_aruco_tags_with_metadata(metadata, num_tags=None, aruco_dict_type=cv2.aruco.DICT_6X6_250, tag_size=500):
    """
    Generate a specified number of ArUco tags based on provided metadata and optional constraints.
    :param metadata: List of metadata entries to associate with each ArUco tag.
    :param num_tags: Optional number of tags to generate; defaults to the length of metadata if not specified.
    :param aruco_dict_type: The type of ArUco tag dictionary to use.
    :param tag_size: The size of each tag in pixels.
    :return: A list of dictionaries, each containing an ArUco tag image, its metadata, and its ID.
    """
    # Initialize the ArUco dictionary from OpenCV's ArUco module
    aruco_dict = cv2.aruco.Dictionary_get(aruco_dict_type)
    tags_with_metadata = []
    # Determine how many tags to generate based on the provided number or the length of metadata
    num_tags_to_generate = num_tags if num_tags and num_tags <= len(metadata) else len(metadata)

    border_size = 10  # Set the border size for each tag
    for i in range(num_tags_to_generate):
        tag_id = i + 1  # Set tag ID starting from 1
        img = np.zeros((tag_size, tag_size), dtype=np.uint8)  # Create a blank image for the tag
        # Draw the ArUco tag on the blank image
        img = cv2.aruco.drawMarker(aruco_dict, tag_id, tag_size, img, 1)
        # Add a white border around the generated tag
        img_with_border = add_white_border(img, border_size=border_size)
        # Retrieve corresponding metadata
        tag_metadata = metadata[i]
        # Append the tag with its metadata to the list
        tags_with_metadata.append({'tag_id': tag_metadata['id'], 'tag_image': img_with_border, 'metadata': tag_metadata})
    return tags_with_metadata  # Return the list of tags with their associated metadata
    

# Example usage
if __name__ == '__main__':
    json_file = '/home/barktographers/catkin_ws/src/Barktographers/camera_test/json/aruco_tags_info.json'  # Change to correct file path of JSON file
    # Load metadata from the specified JSON file
    metadata = load_metadata(json_file)
    
    # Specify the number of tags to generate
    num_tags = 7  # Update this value as needed

    # Generate ArUco tags with metadata
    tags_with_metadata = generate_aruco_tags_with_metadata(metadata, num_tags=num_tags)

    # Specify the output folder for the aruco tags
    output_folder = '/home/barktographers/catkin_ws/src/Barktographers/camera_test/aruco_tags'
    
   # Create the output folder if it doesn't already exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Save each generated ArUco tag image to a file and log the creation
    for tag in tags_with_metadata:
        filename = os.path.join(output_folder, f"tag_{tag['tag_id']}.png")
        # Save the image using OpenCV
        cv2.imwrite(filename, tag['tag_image'])
        # Print a message indicating the tag ID, associated metadata, and file save location
        print(f"Generated tag {tag['tag_id']} with metadata: {tag['metadata']} and saved to {filename}")


























'''
import cv2
import json
import os

def generate_aruco_tag(tag_id, tag_size=200):
    """
    Generate an ArUco tag with a given ID and size.

    Args:
    - tag_id (int): The ID of the ArUco tag to generate.
    - tag_size (int): The size (in pixels) of the generated ArUco tag.

    Returns:
    - numpy.ndarray: The generated ArUco tag image.
    """
    # Access the ArUco module's dictionary for ArUco markers
    aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)

    # Generate the ArUco marker image
    tag_image = cv2.aruco.drawMarker(aruco_dict, tag_id, tag_size)
    
    arucoParams = cv2.aruco.DetectorParameters_create()
    
    (corners, ids, rejected) = cv2.aruco.detectMarkers(tag_image, aruco_dict,
	parameters=arucoParams)
	
	# Print the detected corners
    print("Detected corners:", corners)

    # Print the detected tag IDs
    print("Detected IDs:", ids)

    # Print the rejected image points
    print("Rejected image points:", rejected)
    
    return tag_image
    

def generate_and_save_tags(start_id, end_id, tags_metadata, tag_size=200, folder_path="."):
    """
    Generate and save a series of ArUco tags to the specified folder.

    Args:
    - start_id (int): The starting ID of the ArUco tag series to generate.
    - end_id (int): The ending ID of the ArUco tag series to generate (inclusive).
    - tag_size (int): The size (in pixels) of each generated ArUco tag.
    - folder_path (str): The folder where the generated ArUco tag images will be saved.
    """
    for tag in tags_metadata:
        tag_id = int(tag["id"])
        tag_image = generate_aruco_tag(tag_id, tag_size)
        filename = f"{folder_path}/aruco_tag_{tag_id}.png"
        cv2.imwrite(filename, tag_image)
        print(f"Saved ArUco Tag {tag_id} to {filename}")
        
        
if __name__ == "__main__":
    try:
        # Load JSON metadata from file
        with open("/home/lane/catkin_ws/src/Barktographers/camera_test/aruco_tags_info.json", "r") as file:
            tags_metadata = json.load(file)["tags"]

        # Ensure the output folder exists
        output_folder = "/home/lane/catkin_ws/src/Barktographers/camera_test/aruco_tags"
        
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
            
        # Example: Generate and save tags with IDs 1 through 6
        generate_and_save_tags(1, 6, tags_metadata, 500, output_folder)
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
    except KeyboardInterrupt:
        print("\nInterrupted by user. Exiting...")
'''

