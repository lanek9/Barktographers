#!/usr/bin/env python3

import cv2
import json
import numpy as np
import os

# Load metadata from a JSON file
def load_metadata(json_file):
    with open(json_file, 'r') as file:
        data = json.load(file)
    return data["tags"]  # Adjusted to match the JSON structure
    
    
def add_white_border(img, border_size=10):
    """
    Add a white border around the image.
    :param img: The original image.
    :param border_size: The size of the border to add around the image.
    :return: The new image with a white border.
    """
    height, width = img.shape[:2]
    new_width = width + 2 * border_size
    new_height = height + 2 * border_size
    # Create a new image with white background
    img_with_border = np.ones((new_height, new_width), dtype=np.uint8) * 255
    # Place the original image in the center
    img_with_border[border_size:border_size+height, border_size:border_size+width] = img
    return img_with_border  


# Generate ArUco tags and associate them with metadata
def generate_aruco_tags_with_metadata(metadata, num_tags=None, aruco_dict_type=cv2.aruco.DICT_6X6_250, tag_size=500):

    # Initialize the ArUco dictionary
    aruco_dict = cv2.aruco.Dictionary_get(aruco_dict_type)
    tags_with_metadata = []
    num_tags_to_generate = num_tags if num_tags and num_tags <= len(metadata) else len(metadata)
    
    border_size = 10
    for i in range(num_tags_to_generate):
        tag_id = i + 1
        img = np.zeros((tag_size, tag_size), dtype=np.uint8)
        img = cv2.aruco.drawMarker(aruco_dict, tag_id, tag_size, img, 1)
        # Add a white border around the ArUco tag
        img_with_border = add_white_border(img, border_size=border_size)
        tag_metadata = metadata[i]
        tags_with_metadata.append({'tag_id': tag_metadata['id'], 'tag_image': img_with_border, 'metadata': tag_metadata})
    return tags_with_metadata
    

# Example usage
if __name__ == '__main__':
    json_file = '/home/lane/catkin_ws/src/Barktographers/camera_test/json/aruco_tags_info.json'  #
    metadata = load_metadata(json_file)
    
    # Specify the number of tags to generate
    num_tags = 6  # Update this value as needed

    # Generate ArUco tags with metadata
    tags_with_metadata = generate_aruco_tags_with_metadata(metadata, num_tags=num_tags)

    # Specify the output folder
    output_folder = '/home/lane/catkin_ws/src/Barktographers/camera_test/aruco_tags'
    
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Save generated ArUco tags as images in the output folder
    for tag in tags_with_metadata:
        filename = os.path.join(output_folder, f"tag_{tag['tag_id']}.png")
        cv2.imwrite(filename, tag['tag_image'])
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

