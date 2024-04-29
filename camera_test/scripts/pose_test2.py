#!/usr/bin/env python3

"""
Project: Barktographers - Sensor Payload for Robotic Quadruped
Description: Pose Estimation for Localization additional Testing
Version 2.0
Author: Katie Lane - 2023-2024 Senior Design - ERAU ME Robotics
Date: 2024-04-29
"""

import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge, CvBridgeError
import cv2
import numpy as np
from geometry_msgs.msg import PoseStamped, TransformStamped
from visualization_msgs.msg import Marker
from scipy.spatial.transform import Rotation as R
import math
import cv2.aruco as aruco
import sys
import yaml
import tf2_ros
import tf2_geometry_msgs
import json

"""
Script to estimate pose of robot using ArUco tags, transforms the coordinate frame from aruco to camera, camera to world
publishes the transform, and estimated pose as an arrow in RVIZ display as /aruco_markers topic

Script needs follow on work - issues remain in that the camera stream from the RealSense never 
moves from the original spawn point to that estimated robot pose. Also, the transforms between ArUco tag, 
RVIZ, and the camera_link need to be revisited - the robot model blinks, appears twisted at the wrong 
orientation, and flashes between two locations once it has been moved to the estimated pose.
"""

# Define a function to normalize quaternions, ensuring stable and accurate rotational data.
def normalize_quaternion(q):
    norm = np.linalg.norm(q)
    if norm == 0:
        return q  # Avoid division by zero
    return q / norm


# Implements a moving average filter to smooth out pose estimates over time
class MovingAverageFilter:
    def __init__(self, window_size=10):
        self.window_size = window_size
        self.translations = np.zeros((window_size, 3), dtype=np.float32)
        self.rotations = np.zeros((window_size, 4), dtype=np.float32)  # For quaternions
        self.index = 0
        self.full = False

    def add_sample(self, translation, rotation):
        # Add new sample to the buffer for averaging
        print(f"Adding sample to buffer at index {self.index}: {translation}, {rotation}")
        self.translations[self.index, :] = translation
        self.rotations[self.index, :] = rotation
        self.index = (self.index + 1) % self.window_size
        if self.index == 0:
            self.full = True

    def get_average(self):
        # Compute average only if buffer has at least one sample
        if self.full or self.index > 0:
            avg_translation = np.mean(self.translations[:self.index if not self.full else None], axis=0)
            avg_rotation = np.mean(self.rotations[:self.index if not self.full else None], axis=0)
            # Print computed averages
            print(f"Computed average translation: {avg_translation}, rotation: {avg_rotation}")
            return avg_translation, avg_rotation
        return np.zeros(3), np.zeros(4)  # Default to zero vectors if no samples


# Handles pose estimation for ArUco markers
class ArucoMarkerPoseEstimator:
    def __init__(self):
        rospy.loginfo("Initializing PoseEstimator...")
        rospy.init_node('aruco_marker_pose_estimator', anonymous=True)

        # Define Frame Names
        self.camera_frame = "camera_link"  # Frame of the Intel RealSense D455 camera
        self.aruco_frame = "aruco_tag"  # Frame of the ArUco tag
        self.world_frame = "map"  # Frame of the world in RViz

        # Load metadata for ArUco tags
        self.metadata = self.load_metadata('/home/barktographers/catkin_ws/src/Barktographers/camera_test/json/aruco_tags_info.json')
        self.camera_calibration_parameters_filename = '/home/barktographers/catkin_ws/src/Barktographers/camera_test/yaml/calibration_chessboard2.yaml'
        self.mtx, self.dist = self.load_camera_calibration()

        # Initialize ROS bridge
        self.bridge = CvBridge()

        # Subscribe to camera image topic
        self.image_sub = rospy.Subscriber("/camera/color/image_raw", Image, self.image_callback)

        # ROS publishers for pose and marker visualization
        self.pose_publisher = rospy.Publisher('aruco_marker_pose', PoseStamped, queue_size=10)
        self.marker_publisher = rospy.Publisher('aruco_markers', Marker, queue_size=10)

        # Initialize TF buffer and listener
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer)
        self.br = tf2_ros.TransformBroadcaster()

        # Initialize moving average filter for smoothing poses
        self.filter = MovingAverageFilter(window_size=5)

        # ArUco parameters
        self.aruco_dictionary_name = cv2.aruco.DICT_6X6_250
        self.aruco_marker_side_length = 0.09525  # meters
        #self.offset_correction = 0.0762

    def load_metadata(self, json_file):
        rospy.loginfo(f"Attempting to load initial tag positions from {json_file}")
        try:
            with open(json_file, 'r') as file:
                data = json.load(file)
                tag_poses = {int(item["id"]): np.array(item["coordinates"]) for item in data["tags"]}
                rospy.loginfo(f"Loaded initial tag positions: {tag_poses}")
                return tag_poses
        except Exception as e:
            rospy.logerr(f"Failed to load initial tag positions: {e}")
            return {}

    # Load camera calibration parameters
    def load_camera_calibration(self):
        try:
            with open(self.camera_calibration_parameters_filename, 'r') as file:
                calib_data = yaml.safe_load(file)
                mtx = np.array(calib_data['K']['data']).reshape(calib_data['K']['rows'], calib_data['K']['cols'])
                dist = np.array(calib_data['D']['data']).reshape(1, calib_data['D']['cols'])
                return mtx, dist
        except FileNotFoundError as e:
            rospy.logerr("Camera calibration file not found: {}".format(e))
            rospy.signal_shutdown("Camera calibration file not found.")
        except Exception as e:
            rospy.logerr("Error loading camera calibration data: {}".format(e))
            rospy.signal_shutdown("Error loading camera calibration data.")
            return None, None

    def image_callback(self, data):
        try:
            cv_image = self.bridge.imgmsg_to_cv2(data, "bgr8")
        except CvBridgeError as e:
            rospy.logerr(e)

        self.detect_and_publish_aruco_markers(cv_image)


    # Detect ArUco markers in the image and publish their pose
    def detect_and_publish_aruco_markers(self, image):
        aruco_dict = cv2.aruco.Dictionary_get(self.aruco_dictionary_name)
        parameters = cv2.aruco.DetectorParameters_create()
        corners, ids, rejected = cv2.aruco.detectMarkers(image, aruco_dict, parameters=parameters)

        if ids is not None:
            for i, marker_id in enumerate(ids.flatten()):
                initial_pose = self.metadata.get(marker_id, np.zeros(3))
                rospy.loginfo(f"Initial pose for marker {marker_id}: {initial_pose}")
                rvecs, tvecs, _ = cv2.aruco.estimatePoseSingleMarkers(corners[i], self.aruco_marker_side_length, self.mtx, self.dist)
                for rvec, tvec in zip(rvecs, tvecs):
                    rvec_euler = self.convert_rotation_vector_to_euler(rvec)
                    rospy.loginfo(f"Detected marker ID: {marker_id}, Euler Angles: {rvec_euler}, Translation Vectors: {tvec}")
                    estimated_pose = initial_pose + tvec.flatten()
                    rospy.loginfo(f"Estimated Pose for marker {marker_id}: {estimated_pose}")
                    self.publish_pose(marker_id, estimated_pose, rvec_euler)
                    self.publish_marker(marker_id, estimated_pose, rvec_euler)
                    self.publish_aruco_transform(tvec[0], rvec[0], marker_id)

    # Convert rotation vector to Euler angles
    def convert_rotation_vector_to_euler(self, rvec):
        r = R.from_rotvec(rvec.reshape(-1))
        euler = r.as_euler('xyz', degrees=True)
        return euler


    # Get transformation matrix from ArUco tag to camera frame
    def get_transform_matrix_aruco_to_camera(self):
        # Define the rotation matrix to transform from ArUco tag to camera frame
        R_aruco_to_camera = np.array([[1, 0, 0],
                                    [0, 0, 1],
                                    [0, -1, 0]])

        # Define the translation vector (adjust as needed)
        T_aruco_to_camera = np.array([[0],
                                    [0],
                                    [0]])

        # Combine rotation and translation to form the transformation matrix (4x4)
        transform_matrix_aruco_to_camera = np.hstack((R_aruco_to_camera, T_aruco_to_camera))
        bottom_row_aruco_to_camera = np.array([0, 0, 0, 1]).reshape(1, 4)
        transform_matrix_aruco_to_camera = np.vstack((transform_matrix_aruco_to_camera, bottom_row_aruco_to_camera))

        rospy.loginfo(f"Transformation Matrix from ArUco tag to camera: {transform_matrix_aruco_to_camera}")
        return transform_matrix_aruco_to_camera
    
    def camera_to_world_transform():
        # - Aligns camera's X (up) with world's Z (up)
        # - Aligns camera's Z (out) with world's X (forward)
        # - Aligns camera's Y (right) with world's Y (right)
        cos_angle = np.cos(-np.pi / 2)
        sin_angle = np.sin(-np.pi / 2)
        rotation_matrix = np.array([
        [cos_angle,  0, -sin_angle, 0],  # cos(90), 0, -sin(90)
        [0,          1, 0,          0],  # 0, 1, 0
        [sin_angle,  0, cos_angle,  0],  # sin(90), 0, cos(90)
        [0,          0, 0,          1]
    ])
        return rotation_matrix

    def broadcast_transform(self, translation, rotation):
        """ Broadcasts the transform based on the provided translation and rotation. """
 
        transform = TransformStamped()
        transform.header.stamp = rospy.Time.now()
        transform.header.frame_id = "odom"
        transform.child_frame_id = "base_link"
        transform.transform.translation.x = translation[0]  # Directly use marker position
        transform.transform.translation.y = translation[1]
        transform.transform.translation.z = translation[2]
        transform.transform.rotation.x = rotation[0]
        transform.transform.rotation.y = rotation[1]
        transform.transform.rotation.z = rotation[2]
        transform.transform.rotation.w = rotation[3]

        self.br.sendTransform(transform)

    # Broadcast transform from ArUco marker to camera
    def publish_aruco_transform(self, translation, rotation, marker_id):
            t = TransformStamped()
            t.header.stamp = rospy.Time.now()
            t.header.frame_id = self.camera_frame  # the frame of the camera
            t.child_frame_id = f"aruco_marker_{marker_id}"
            t.transform.translation.x = translation[0]
            t.transform.translation.y = translation[1]
            t.transform.translation.z = translation[2]
            quaternion = self.euler_to_quaternion(*rotation)
            t.transform.rotation.x = quaternion[0]
            t.transform.rotation.y = quaternion[1]
            t.transform.rotation.z = quaternion[2]
            t.transform.rotation.w = quaternion[3]
            self.br.sendTransform(t)
            rospy.loginfo(f"Broadcasting TF from {t.header.frame_id} to {t.child_frame_id}")

            
    # Publish pose of ArUco marker
    def publish_pose(self, marker_id, translation, euler_angles):

        quaternion = self.euler_to_quaternion(*euler_angles)
        self.filter.add_sample(translation, quaternion)
        filtered_translation, filtered_quaternion = self.filter.get_average()
        pose_camera_frame = np.array([translation[0], translation[1], translation[2], 1])
        # After publishing pose, broadcast the transform
        self.broadcast_transform(translation, quaternion)

        filtered_quaternion = normalize_quaternion(filtered_quaternion)

        # Log the start of the pose publishing process for debugging.
        rospy.loginfo("Starting to publish pose for marker ID: {}".format(marker_id))

        rospy.loginfo(f"Euler Angles: {euler_angles}")
        rospy.loginfo(f"Quaternion: {quaternion}")
        

        # Define the pose in the ArUco tag's frame
        pose_aruco_frame = np.array([[translation[0]],
                                    [translation[1]],
                                    [translation[2]],
                                    [1]])
        rospy.loginfo("Pose in ArUco frame: {}".format(pose_aruco_frame))

        # Calculate the pose in the camera frame using the transformation matrix
        try:
            transform_matrix_aruco_to_camera = self.get_transform_matrix_aruco_to_camera()
            pose_camera_frame = np.dot(transform_matrix_aruco_to_camera, pose_aruco_frame)
            rospy.loginfo("Transformation Matrix from ArUco tag to camera: {}".format(transform_matrix_aruco_to_camera))
            rospy.loginfo("Pose in camera frame: {}".format(pose_camera_frame))
        except Exception as e:
            rospy.logerr("Failed to calculate camera frame pose: {}".format(e))
            return

        # Extract the translation in camera frame
        translation_camera_frame = pose_camera_frame[:3].flatten()
        rospy.loginfo("Translation in camera frame: {}".format(translation_camera_frame))

        # Create a PoseStamped message and publish it
        pose_msg = PoseStamped()
        pose_msg.header.stamp = rospy.Time.now()
        pose_msg.header.frame_id = self.camera_frame  # Ensure this is the correct frame ID
        pose_msg.pose.position.x = translation_camera_frame[0]
        pose_msg.pose.position.y = translation_camera_frame[1]
        pose_msg.pose.position.z = translation_camera_frame[2]
        pose_msg.pose.orientation.x = filtered_quaternion[0]
        pose_msg.pose.orientation.y = filtered_quaternion[1]
        pose_msg.pose.orientation.z = filtered_quaternion[2]
        pose_msg.pose.orientation.w = filtered_quaternion[3]

        

        # Publish the pose
        rospy.loginfo("Publishing Pose: {}".format(pose_msg))
        self.pose_publisher.publish(pose_msg)
        rospy.loginfo("Pose published successfully.")

        self.broadcast_transform(translation_camera_frame, quaternion)


    # Convert Euler angles to quaternion
    def euler_to_quaternion(self, roll, pitch, yaw):
        cy = math.cos(yaw * 0.5)
        sy = math.sin(yaw * 0.5)
        cp = math.cos(pitch * 0.5)
        sp = math.sin(pitch * 0.5)
        cr = math.cos(roll * 0.5)
        sr = math.sin(roll * 0.5)

        w = cy * cp * cr + sy * sp * sr
        x = cy * cp * sr - sy * sp * cr
        y = sy * cp * sr + cy * sp * cr
        z = sy * cp * cr - cy * sp * sr

        rospy.loginfo(f"From EULER to quat function  x,y,z,w: {x}, {y}, {z}, {w}")

        return [x, y, z, w]

    # Publish ArUco visualization marker
    def publish_marker(self, marker_id, translation, euler_angles):
        marker_msg = Marker()
        marker_msg.header.frame_id = self.camera_frame
        marker_msg.header.stamp = rospy.Time.now()
        marker_msg.ns = "aruco_markers"
        marker_msg.id = marker_id
        marker_msg.type = Marker.ARROW
        marker_msg.action = Marker.ADD
        marker_msg.pose.position.x = translation[0]
        marker_msg.pose.position.y = translation[1]
        marker_msg.pose.position.z = translation[2]
        quaternion = self.euler_to_quaternion(*euler_angles)
        marker_msg.pose.orientation.x = quaternion[0]
        marker_msg.pose.orientation.y = quaternion[1]
        marker_msg.pose.orientation.z = quaternion[2]
        marker_msg.pose.orientation.w = quaternion[3]
        marker_msg.scale.x = 0.5
        marker_msg.scale.y = self.aruco_marker_side_length
        marker_msg.scale.z = self.aruco_marker_side_length
        marker_msg.color.a = 1.0
        marker_msg.color.r = 1.0
        marker_msg.color.g = 0.0
        marker_msg.color.b = 0.0
        self.marker_publisher.publish(marker_msg)



if __name__ == '__main__':
    estimator = ArucoMarkerPoseEstimator()
    rospy.loginfo("PoseEstimator node is running")
    rospy.spin()
