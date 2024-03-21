#!/usr/bin/env python3

import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from geometry_msgs.msg import Pose, Point, Quaternion, Twist
from actionlib_msgs.msg import GoalStatus
import yaml
import tf2_ros
import tf

class MoveBaseSeq:
    def __init__(self):
        rospy.init_node('move_base_sequence')
        self.client = actionlib.SimpleActionClient('move_base', MoveBaseAction)
        rospy.loginfo("Waiting for move_base action server...")
        self.client.wait_for_server()
        rospy.loginfo("Connected to move base server")

        # Load goals from YAML
        with open("/home/lane/catkin_ws/src/Barktographers/camera_test/yaml/qr_coordinates.yaml", 'r') as stream:
            self.yaml_data = yaml.safe_load(stream)

        # Get the room number from the parameter server
        self.room_number = rospy.get_param("~room_number")
        rospy.loginfo(f"Room Number: '{self.room_number}' ")
        
        # Get the robot's current position from TF
        self.robot_current_position = None
        self.get_robot_position()
        
    def send_velocity_command(self, linear_velocity=0.0, angular_velocity=0.0):
        """
        Sends a velocity command to the robot.
        :param linear_velocity: Linear velocity in m/s
        :param angular_velocity: Angular velocity in rad/s
        """
        vel_cmd = Twist()
        vel_cmd.linear.x = linear_velocity
        vel_cmd.angular.z = angular_velocity
        self.cmd_vel_publisher.publish(vel_cmd)
        rospy.loginfo(f"Sent velocity command: Linear {linear_velocity} m/s, Angular {angular_velocity} rad/s")
        
    def get_robot_position(self):
        tf_buffer = tf2_ros.Buffer()
        listener = tf2_ros.TransformListener(tf_buffer)
        try:
            # Wait for the "map" frame to become available
            tf_buffer.lookup_transform("base_link", "map", rospy.Time(), rospy.Duration(10.0))
    
            # Once "map" frame is available, lookup transform between 'map' and 'base_link' frames
            transform = tf_buffer.lookup_transform("map", "base_link", rospy.Time())
    
            # Extract robot's position from the transform
            self.robot_current_position = [transform.transform.translation.x,
                                    transform.transform.translation.y,
                                    tf.transformations.euler_from_quaternion([
                                        transform.transform.rotation.x,
                                        transform.transform.rotation.y,
                                        transform.transform.rotation.z,
                                        transform.transform.rotation.w
                                    ])[2]]
        
            # Create the start pose from the robot's current position
            rospy.loginfo(f"Robot current position:  '{self.robot_current_position}' ")

        except (tf2_ros.LookupException, tf2_ros.ConnectivityException, tf2_ros.ExtrapolationException) as e:
            rospy.logerr("Failed to get robot position: %s" % e)  

    def move_to_goal(self, goal_number):
        goal_points = self.yaml_data['rooms']

        # Check if the goal number exists in the YAML file
        if goal_number not in goal_points:
            rospy.logerr(f"Goal '{goal_number}' not found in YAML file.")
            return
        
        # Ensure robot's current position is available
        if self.robot_current_position is None:
            rospy.logerr("Robot's current position is not available.")
            return
        
        # Ensure robot's current position is available
        if self.robot_current_position is None or len(self.robot_current_position) != 3:
            rospy.logerr("Invalid robot position or position not available.")
            return

        # Create the start pose from the robot's current position
        start_pose = Pose(Point(self.robot_current_position[0], self.robot_current_position[1], 0), 
                  Quaternion(0, 0, self.robot_current_position[2], 1))

        # Get the goal coordinates
        goal_coords = goal_points[goal_number]
        goal_pose = Pose(Point(*goal_coords[:3]), Quaternion(0, 0, 0, 1))  # Assuming the YAML coords are [x, y, z]

        move_goal = MoveBaseGoal()
        move_goal.target_pose.header.frame_id = "map"
        move_goal.target_pose.header.stamp = rospy.Time.now()
        move_goal.target_pose.pose = goal_pose  # Goal pose
        #move_goal.start_pose = start_pose  # Start pose

        rospy.loginfo("Sending goal to move_base")
        self.client.send_goal(move_goal, self.done_cb)

        rospy.loginfo(f"Sending goal: {goal_number}")
        rospy.loginfo(f"Goal Coordinates: {goal_pose}")
        rospy.loginfo(f"Start Coordinates: {start_pose}")
        ##self.client.send_goal(move_goal)
        rospy.loginfo("Sending goal to move_base")
        self.client.send_goal(move_goal, self.done_cb)
        rospy.loginfo(f"Goal: {move_goal}")
        
        '''
        rospy.loginfo("Waiting for result...")
        self.client.wait_for_result()
        result = self.client.get_state()
        rospy.loginfo(f"RESULT: {result}")
        if result == GoalStatus.SUCCEEDED:
            rospy.loginfo("Goal reached successfully!")
        else:
            rospy.logerr(f"Failed to reach the goal. Status: {result}")
        '''    
            
    def feedback_cb(self, feedback):
        rospy.loginfo("Current location: %s" % str(feedback.base_position.pose))

        self.client.send_goal(goal, done_cb=self.done_cb, feedback_cb=self.feedback_cb,      active_cb=self.active_cb)

    def done_cb(self, status, result):
        if status == GoalStatus.SUCCEEDED:
            rospy.loginfo("Goal reached")
        else:
            rospy.logwarn(f"Goal was not reached, status: {status}")

if __name__ == '__main__':
    try:
        # Create an instance of the class
        navigator = MoveBaseSeq()
        # Call the move_to_goal method on this instance, passing the room number
        navigator.move_to_goal(navigator.room_number)
    except rospy.ROSInterruptException:
        rospy.loginfo("Navigation finished.")

