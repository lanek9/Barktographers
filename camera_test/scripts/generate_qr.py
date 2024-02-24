#!/usr/bin/env python3

import yaml
import pyqrcode
from PIL import Image
import os
import json

def load_coordinates_from_yaml(file_path):
    with open(file_path, 'r') as file:
        coordinates = yaml.safe_load(file)
    return coordinates

def generate_qr_code(data, file_path):
    qr_code = pyqrcode.create(data)
    qr_code.png(file_path, scale=10)  # Save QR code as PNG image

def main():
    yaml_file = "/home/lane/catkin_ws/src/Barktographers/camera_test/yaml/qr_coordinates.yaml"
    output_folder = "/home/lane/catkin_ws/src/Barktographers/camera_test/qr_codes/"

    # Load coordinates from YAML file
    coordinates = load_coordinates_from_yaml(yaml_file)

    # Create the output folder if it does not exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Generate QR code for each coordinate
    for room, coords in coordinates['rooms'].items():
        data = json.dumps({"Room": room, "Coordinates": coords})
        file_path = os.path.join(output_folder, f"{room}_qr_code.png")
        generate_qr_code(data, file_path)
        print(f"QR code generated for Room {room}")
        print(f"Coordinates: {coords}")

    # Generate QR code for the start point
    start_point_data = json.dumps({"Start Point": coordinates['start_point']})
    start_point_file_path = os.path.join(output_folder, "start_point_qr_code.png")
    generate_qr_code(start_point_data, start_point_file_path)
    print("QR code generated for the start point.")
    print(f"Start Point Coordinates: {coordinates['start_point']}")

    print("QR code generation complete.")

if __name__ == "__main__":
    main()

