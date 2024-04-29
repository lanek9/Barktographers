#!/usr/bin/env python3

"""
Project: Barktographers - Sensor Payload for Robotic Quadruped
Description: Path Planning from Start to User Input Goal
Version 4.0
Author: Katie Lane - 2023-2024 Senior Design - ERAU ME Robotics
Date: 2024-04-29
"""

import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from geometry_msgs.msg import Pose, Point, Quaternion
import json
import tf2_ros
import tf

"""
Script to take in the room number input from the launch command argument, plan a path from the original robot start point
to the room number input goal. 
Script uses the Move Base package to send the goal and plan the path
"""

def load_metadata(json_file):
    """
    Load metadata from a JSON file.
    """
    with open(json_file, 'r') as file:
        data = json.load(file)
    return {item["id"]: item for item in data["tags"]}

# Class for navigating to a sequence of positions using the move_base package.
class MoveBaseSeq:
    def __init__(self):
        # Initialize the ROS node for this process.
        rospy.init_node('move_base_sequence')
        # Connect to the move_base action server.
        self.client = actionlib.SimpleActionClient('move_base', MoveBaseAction)
        rospy.loginfo("Waiting for move_base action server...")
        self.client.wait_for_server()
        rospy.loginfo("Connected to move base server")

        # Load goal data from a JSON file specifying locations for various room numbers. 
        self.metadata = load_metadata("/home/barktographers/catkin_ws/src/Barktographers/camera_test/json/aruco_tags_info.json")   # Update correct file path location

        # Retrieve the room number parameter from the ROS parameter server.
        self.room_number = str(rospy.get_param("~room_number"))
        rospy.loginfo(f"Room Number: '{self.room_number}' ")

        # Get the robot's current position via the TF transform tree.
        self.robot_current_position = None
        self.get_robot_position()

    def get_robot_position(self):
        """
        Obtain the current position of the robot from the TF tree.
        """
        tf_buffer = tf2_ros.Buffer()
        listener = tf2_ros.TransformListener(tf_buffer)
        try:
            # Wait and get the transform from the 'map' frame to the 'base_link' frame.
            transform = tf_buffer.lookup_transform("map", "base_link", rospy.Time(0), rospy.Duration(10.0))

            # Extract the translation and rotation (converted to Euler angles) from the transform.
            self.robot_current_position = [
                transform.transform.translation.x,
                transform.transform.translation.y,
                tf.transformations.euler_from_quaternion([
                    transform.transform.rotation.x,
                    transform.transform.rotation.y,
                    transform.transform.rotation.z,
                    transform.transform.rotation.w
                ])[2]
            ]
            rospy.loginfo(f"Robot current position:  '{self.robot_current_position}' ")
        except (tf2_ros.LookupException, tf2_ros.ConnectivityException, tf2_ros.ExtrapolationException) as e:
            rospy.logerr(f"Failed to get robot position: {e}")

    # Method to send the robot to a specific goal
    def move_to_goal(self):
        # Check if the specified room number is in the metadata
        if self.room_number not in self.metadata:
            rospy.logerr(f"Room number '{self.room_number}' not found in the provided JSON.")
            return

        # Retrieve the goal information from the metadata
        goal_info = self.metadata[self.room_number]
        goal_coords = goal_info["coordinates"]
        # Define the goal pose in the map frame
        goal_pose = Pose(Point(goal_coords[0], goal_coords[1], 0), Quaternion(0, 0, 0, 1))

        rospy.loginfo(f"Room Number ID: '{self.room_number}', Goal Coordinates: {goal_coords}")

        # Set up the move_base goal
        move_goal = MoveBaseGoal()
        move_goal.target_pose.header.frame_id = "map"
        move_goal.target_pose.header.stamp = rospy.Time.now()
        move_goal.target_pose.pose = goal_pose

        # Send the goal to the move_base server and specify a callback for completion
        rospy.loginfo(f"Sending goal: {self.room_number} with coordinates: {goal_coords}")
        self.client.send_goal(move_goal, done_cb=self.done_cb)

        # Wait for the result
        rospy.loginfo("Waiting for result...")
        self.client.wait_for_result()
        result = self.client.get_state()
        rospy.loginfo(f"Result: {result}")
        if result == actionlib.GoalStatus.SUCCEEDED:
            rospy.loginfo("Goal reached successfully!")
        else:
            rospy.logerr("Failed to reach the goal.")


    def done_cb(self, status, result):
        """
        Callback function executed when the move_base action server has completed the goal.

        This method is called automatically by the action client when the move_base server 
        sends a result after processing the sent goal.

        Parameters:
        - status: The status of the goal, indicating whether it succeeded, was aborted, or failed.
        - result: The result of the goal from the move_base action server, typically containing specific
                information about the execution of the movement command, though often not used in simple implementations.

        If the goal was achieved successfully (i.e., the robot reached its designated position without issues),
        a success message is logged. If the goal was not achieved, a warning is logged, indicating that the goal
        was not reached and showing the status code which can help in diagnosing the issue.
        """
        if status == actionlib.GoalStatus.SUCCEEDED:
            # Log a success message if the goal was reached successfully.
            rospy.loginfo("Goal reached successfully!")
        else:
            # Log a warning message with the status code if the goal was not achieved.
            rospy.logwarn(f"Goal was not reached, status: {status}")


if __name__ == '__main__':
    try:
        navigator = MoveBaseSeq()
        navigator.move_to_goal()
        rospy.spin()
    except rospy.ROSInterruptException:
        rospy.loginfo("Navigation interrupted.")


