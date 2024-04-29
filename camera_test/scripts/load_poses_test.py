#!/usr/bin/env python3

"""
Project: Barktographers - Sensor Payload for Robotic Quadruped
Description: Load Camera Poses to Produce Robot Path
Version 1.0
Author: Katie Lane - 2023-2024 Senior Design - ERAU ME Robotics
Date: 2024-04-29
"""

import rospy
from nav_msgs.msg import Path
from geometry_msgs.msg import PoseStamped

"""
Script to load previously saved camera poses. 
Camera poses can be exported from RTAB Mapper when running a new map run - export camera poses into a local folder
This script loads those exported camera poses and publishes on /odometry_path topic to show the path of the robot in RVIZ as Path display
The display in RVIZ shows the robot path taken during the training run from the odometry pose data
"""


def load_poses_from_file(filename):
    """
    Load poses from a specified text file.
    
    Each line in the file should represent a pose with 8 values: timestamp, position (x, y, z), 
    and orientation (x, y, z, w) separated by whitespace.
    """
    poses = []  # Initialize an empty list to store poses
    with open(filename, 'r') as file:  # Open the file for reading
        for line in file:  # Iterate through each line in the file
            if line.startswith('#'):  # Skip any comment lines starting with '#'
                continue
            values = line.strip().split()  # Split the line into values
            if len(values) == 8:  # Ensure there are exactly 8 values per line
                # Convert values to appropriate data types and store in a dictionary
                timestamp = float(values[0])
                position = {'x': float(values[1]), 'y': float(values[2]), 'z': float(values[3])}
                orientation = {'x': float(values[4]), 'y': float(values[5]), 'z': float(values[6]), 'w': float(values[7])}
                pose = {'timestamp': timestamp, 'position': position, 'orientation': orientation}
                poses.append(pose)  # Add the pose to the list
    return poses  # Return the list of poses


def publish_path(poses):
    """
    Publish a series of poses as a Path message in ROS.
    
    The poses are converted to PoseStamped messages and added to a Path message,
    which is then published to a topic.
    """
    rospy.init_node('path_publisher', anonymous=True)  # Initialize the ROS node
    path_publisher = rospy.Publisher('/odometry_path', Path, queue_size=100)  # Create a ROS publisher
    rate = rospy.Rate(10)  # Set the publishing rate to 10 Hz

    path = Path()  # Initialize a Path message
    path.header.frame_id = "map"  # Set the frame ID

    for pose_dict in poses:  # Iterate over each pose
        pose_stamped = PoseStamped()  # Create a PoseStamped message
        pose_stamped.header.frame_id = "map"

        # Set the position and orientation of the PoseStamped
        pose_stamped.pose.position.x = pose_dict['position']['x']
        pose_stamped.pose.position.y = pose_dict['position']['y']
        pose_stamped.pose.position.z = pose_dict['position']['z']
        pose_stamped.pose.orientation.x = pose_dict['orientation']['x']
        pose_stamped.pose.orientation.y = pose_dict['orientation']['y']
        pose_stamped.pose.orientation.z = pose_dict['orientation']['z']
        pose_stamped.pose.orientation.w = pose_dict['orientation']['w']
        path.poses.append(pose_stamped)  # Add the PoseStamped to the Path

    print(f"Poses added to path: {len(path.poses)}")  # Output the number of poses added

    while not rospy.is_shutdown():  # Keep publishing until ROS is shutdown
        path.header.stamp = rospy.Time.now()  # Update the timestamp
        path_publisher.publish(path)  # Publish the Path
        rate.sleep()  # Sleep to maintain the publishing rate


# Main function
if __name__ == '__main__':
    # Update the file path to load poses from
    poses = load_poses_from_file("/home/barktographers/Desktop/Barktographers/camera_test/maps/hallway7_poses.txt")    # Change file path to location where poses were exported to
    # Print the number of poses loaded
    print(f"Loaded {len(poses)} poses")
    # Check if any poses were loaded
    if len(poses) == 0:
        print("No poses loaded.")
    else:
        # Publish the loaded poses as a Path message
        publish_path(poses)

