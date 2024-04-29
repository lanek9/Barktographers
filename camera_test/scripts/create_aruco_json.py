#!/usr/bin/env python3

"""
Project: Barktographers - Sensor Payload for Robotic Quadruped
Description: Create JSON for ArUco Tag Data
Version 1.0
Author: Katie Lane - 2023-2024 Senior Design - ERAU ME Robotics
Date: 2024-04-29
"""

import json


"""
Script to create a JSON file with ID numbers, coordinates where the tags will be placed throughout the environment, and description of the location of the tag.
The script saves the data to a file named aruco_tags_info.json.
To run: cd into directory you want the JSON file to be saved in, run command  python3 camera_test create_aruco_json.py
If script will not run due to executable error - cd into directory where create_aruco_json.py is saved, run command chmod +x create_aruco_json.py to make executable
"""



def create_tags_json(filename, tags_data):
    """
    Create a JSON file with predefined data for each ArUco tag.

    Args:
    - filename (str): The path and name of the JSON file to create.
    - tags_data (list): A list of dictionaries, each containing data for a tag.
    """
    with open(filename, 'w') as json_file:
        json.dump({"tags": tags_data}, json_file, indent=4)

if __name__ == "__main__":
    tags_data = [
        {"id": 1, "coordinates": [29.193073272705078, 1.0817703008651733, 0.0], "description": "Robotics Lab"},
        {"id": 2, "coordinates": [31.759374618530273, 9.316162109375, 0.0], "description": "Classroom 135"},
        {"id": 3, "coordinates": [31.6226749420166, 12.395657539367676, 0.0], "description": "Classroom 136"},
        {"id": 4, "coordinates": [24.376575469970703, 15.195796966552734, 0.0002894401550292969], "description": "Test 1"},
        {"id": 5, "coordinates": [-0.7260897159576416, 6.3860392570495605, 0.00218963623046875], "description": "Test 2"},
        {"id": 6, "coordinates": [6.880390167236328, 0.9235687851905823, 0.004384279251098633], "description": "Test 3"},
        # Add more tag data dictionaries as needed
    ]

    filename = "aruco_tags_info.json"
    create_tags_json(filename, tags_data)    # Create the aruco_tags_info.json file

    print(f"Data for ArUco tags has been saved to {filename}")
