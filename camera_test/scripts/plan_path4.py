#!/usr/bin/env python3

import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from geometry_msgs.msg import Pose, Point, Quaternion
import json
import tf2_ros
import tf

def load_metadata(json_file):
    """
    Load metadata from a JSON file.
    """
    with open(json_file, 'r') as file:
        data = json.load(file)
    return {item["id"]: item for item in data["tags"]}

class MoveBaseSeq:
    def __init__(self):
        rospy.init_node('move_base_sequence')
        self.client = actionlib.SimpleActionClient('move_base', MoveBaseAction)
        rospy.loginfo("Waiting for move_base action server...")
        self.client.wait_for_server()
        rospy.loginfo("Connected to move base server")

        # Load goals from JSON
        self.metadata = load_metadata("/home/lane/catkin_ws/src/Barktographers/camera_test/json/aruco_tags_info.json")

        # Get the room number from the parameter server
        self.room_number = str(rospy.get_param("~room_number"))
        rospy.loginfo(f"Room Number: '{self.room_number}' ")

        # Get the robot's current position from TF
        self.robot_current_position = None
        self.get_robot_position()

    def get_robot_position(self):
        tf_buffer = tf2_ros.Buffer()
        listener = tf2_ros.TransformListener(tf_buffer)
        try:
            # Wait for the "map" frame to become available
            transform = tf_buffer.lookup_transform("map", "base_link", rospy.Time(0), rospy.Duration(10.0))
    
            # Extract robot's position from the transform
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

    def move_to_goal(self):
        if self.room_number not in self.metadata:
            rospy.logerr(f"Room number '{self.room_number}' not found in the provided JSON.")
            return

        goal_info = self.metadata[self.room_number]
        goal_coords = goal_info["coordinates"]
        goal_pose = Pose(Point(goal_coords[0], goal_coords[1], 0), Quaternion(0, 0, 0, 1))
        
        # Print statement to display the goal room number and its coordinates
        rospy.loginfo(f"Room Number ID: '{self.room_number}', Goal Coordinates: {goal_coords}")

        move_goal = MoveBaseGoal()
        move_goal.target_pose.header.frame_id = "map"
        move_goal.target_pose.header.stamp = rospy.Time.now()
        move_goal.target_pose.pose = goal_pose

        rospy.loginfo(f"Sending goal: {self.room_number} with coordinates: {goal_coords}")
        self.client.send_goal(move_goal, done_cb=self.done_cb)

        rospy.loginfo("Waiting for result...")
        self.client.wait_for_result()
        result = self.client.get_state()
        rospy.loginfo(f"Result: {result}")
        if result == actionlib.GoalStatus.SUCCEEDED:
            rospy.loginfo("Goal reached successfully!")
        else:
            rospy.logerr("Failed to reach the goal.")

    def done_cb(self, status, result):
        if status == actionlib.GoalStatus.SUCCEEDED:
            rospy.loginfo("Goal reached successfully!")
        else:
            rospy.logwarn(f"Goal was not reached, status: {status}")

if __name__ == '__main__':
    try:
        navigator = MoveBaseSeq()
        navigator.move_to_goal()
        rospy.spin()
    except rospy.ROSInterruptException:
        rospy.loginfo("Navigation interrupted.")


