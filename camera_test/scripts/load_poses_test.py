#!/usr/bin/env python3

# Importing required libraries
import rospy
from nav_msgs.msg import Path
from geometry_msgs.msg import PoseStamped

# Function to load poses from a file
def load_poses_from_file(filename):
    poses = []  # Initialize an empty list to store poses
    with open(filename, 'r') as file:
        # Iterate through each line in the file
        for line in file:
            # Skip comment lines
            if line.startswith('#'):
                continue
            # Split the line into values separated by whitespace
            values = line.strip().split()
            # Check if the line has the correct number of values
            if len(values) == 8:
                # Convert values from strings to appropriate types
                timestamp = float(values[0])
                position = {'x': float(values[1]), 'y': float(values[2]), 'z': float(values[3])}
                orientation = {'x': float(values[4]), 'y': float(values[5]), 'z': float(values[6]), 'w': float(values[7])}
                pose = {'timestamp': timestamp, 'position': position, 'orientation': orientation}
                # Append the pose to the list of poses
                poses.append(pose)
    return poses

# Function to publish poses as a Path message
def publish_path(poses):
    # Initialize the ROS node
    rospy.init_node('path_publisher', anonymous=True)
    # Create a publisher for the Path messages
    path_publisher = rospy.Publisher('/odometry_path', Path, queue_size=100)
    # Set the publishing rate
    rate = rospy.Rate(10)  # 10 Hz

    # Create a Path message
    path = Path()
    # Set the frame ID for the Path message
    path.header.frame_id = "map"  # Adjust according to your TF setup

    # Iterate through each pose dictionary and add them to the Path message
    for pose_dict in poses:
        # Create a PoseStamped message
        pose_stamped = PoseStamped()
        # Set the frame ID for the PoseStamped message
        pose_stamped.header.frame_id = "map"  # Adjust as needed
        # Set the position and orientation for the PoseStamped message
        pose_stamped.pose.position.x = pose_dict['position']['x']
        pose_stamped.pose.position.y = pose_dict['position']['y']
        pose_stamped.pose.position.z = pose_dict['position']['z']
        pose_stamped.pose.orientation.x = pose_dict['orientation']['x']
        pose_stamped.pose.orientation.y = pose_dict['orientation']['y']
        pose_stamped.pose.orientation.z = pose_dict['orientation']['z']
        pose_stamped.pose.orientation.w = pose_dict['orientation']['w']
        # Append the PoseStamped message to the Path message
        path.poses.append(pose_stamped)

    # Print the number of poses added to the path
    print(f"Poses added to path: {len(path.poses)}")

    # Run the loop until ROS shutdown
    while not rospy.is_shutdown():
        # Set the timestamp for the Path message
        path.header.stamp = rospy.Time.now()
        # Publish the Path message
        path_publisher.publish(path)
        # Sleep according to the publishing rate
        rate.sleep()

# Main function
if __name__ == '__main__':
    # Update the file path to load poses from
    poses = load_poses_from_file("/home/lane/Desktop/Barktographers_Files/image_files/hallway3_poses.txt")
    # Print the number of poses loaded
    print(f"Loaded {len(poses)} poses")
    # Check if any poses were loaded
    if len(poses) == 0:
        print("No poses loaded.")
    else:
        # Publish the loaded poses as a Path message
        publish_path(poses)

