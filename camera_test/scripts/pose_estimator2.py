#!/usr/bin/env python3


import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import cv2.aruco as aruco
import json
import numpy as np
from geometry_msgs.msg import PoseStamped, Quaternion, TransformStamped
from visualization_msgs.msg import Marker
import tf2_ros
import tf2_geometry_msgs
import tf
import tf.transformations
from collections import deque


def load_metadata(json_file):
        with open(json_file, 'r') as file:
            data = json.load(file)
        return {item["id"]: item for item in data["tags"]}

class PoseEstimator:
    def __init__(self):
        rospy.loginfo("Initializing PoseEstimator...")
        self.bridge = CvBridge()
        self.metadata = load_metadata('/home/lane/catkin_ws/src/Barktographers/camera_test/json/aruco_tags_info.json')
        self.image_sub = rospy.Subscriber('/camera/color/image_raw', Image, self.image_callback)
        self.location_pub = rospy.Publisher('/camera_location', PoseStamped, queue_size=10)
        self.marker_pub = rospy.Publisher('/camera_marker', Marker, queue_size=10)
        self.tf_broadcaster = tf2_ros.TransformBroadcaster()
        self.aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_6X6_250)
        self.aruco_params = aruco.DetectorParameters_create()

        # Camera Intrinsics

        
        self.fx = 380.773284912109  # Focal length in x-direction
        self.fy = 379.7900390625    # Focal length in y-direction
        self.cx = 318.193115234375  # Principal point x-coordinate
        self.cy = 238.795227050781  # Principal point y-coordinate
        self.dist_coeffs = np.array([-0.0563062429428101, 0.0664431601762772, -0.00116475310642272, -0.00079997256398, -0.0207314174622297])
        
        '''
        # Static offset between camera_link and base_link
        self.static_offset_x = -0.23
        self.static_offset_y = 0.004
        self.static_offset_z = 0.025
        '''
        
        # Moving Average Filter Parameters
        self.position_buffer = deque(maxlen=5)  # Adjust size to change smoothing intensity
        self.orientation_buffer = deque(maxlen=5)  # Adjust size to change smoothing intensity


    @staticmethod
    def average_quaternions(quaternions):
        quaternions = np.array([q / np.linalg.norm(q) for q in quaternions])
        avg_quaternion = np.mean(quaternions, axis=0)
        return avg_quaternion / np.linalg.norm(avg_quaternion)


    def image_callback(self, msg):
        cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        corners, ids, _ = aruco.detectMarkers(cv_image, self.aruco_dict, parameters=self.aruco_params)

        if ids is not None:
            for idx, corner in enumerate(corners):
                rvec, tvec, _ = aruco.estimatePoseSingleMarkers(corner, 0.05, np.array([[self.fx, 0, self.cx], [0, self.fy, self.cy], [0, 0, 1]]), self.dist_coeffs)

                if rvec is not None and tvec is not None:
                    rospy.loginfo("Estimated Pose: {}".format(tvec.flatten()))
                    rospy.loginfo("RVEC: {}".format(rvec))
                    rospy.loginfo("TVEC: {}".format(tvec))

                    # Convert rotation vector to rotation matrix
                    rmat, _ = cv2.Rodrigues(rvec)

                    rospy.loginfo("Rmat shape: {}".format(rmat.shape))

                    # Reshape tvec to remove the additional dimension
                    tvec = tvec.reshape((3,))

                    # Camera position is the negative of the marker's position in the camera frame
                    camera_position_in_marker_frame = -np.dot(rmat.T, tvec).flatten()

                    # Get tag information for the detected ID
                    tag_id = ids[idx][0]
                    tag_info = self.metadata.get(str(tag_id))

                    if tag_info:
                        # Get tag position from metadata
                        tag_position = np.array(tag_info["coordinates"])

                        # Rotate and translate tag position to camera frame
                        camera_position = np.dot(rmat.T, tag_position) + camera_position_in_marker_frame
                        camera_orientation = np.array([0.0, 0.0, 0.0, 1.0])  # Placeholder for orientation

                        # Smooth the camera position
                        self.position_buffer.append(camera_position)
                        smoothed_position = np.mean(self.position_buffer, axis=0)

                        # Publish camera location
                        self.publish_camera_location(smoothed_position, camera_orientation)
                    else:
                        rospy.logwarn("Tag information not found for ID: {}".format(tag_id))
        else:
            rospy.loginfo("No ArUco markers detected")



    def publish_camera_location(self, position, orientation):
        # Publish camera location as a PoseStamped message
        pose_msg = PoseStamped()
        pose_msg.header.stamp = rospy.Time.now()
        pose_msg.header.frame_id = "map"
        pose_msg.pose.position.x = position[0]
        pose_msg.pose.position.y = position[1]
        pose_msg.pose.position.z = position[2]
        pose_msg.pose.orientation.x = orientation[0]
        pose_msg.pose.orientation.y = orientation[1]
        pose_msg.pose.orientation.z = orientation[2]
        pose_msg.pose.orientation.w = orientation[3]

        self.location_pub.publish(pose_msg)


    def broadcast_transform(self, tvec, quaternion, marker_id):
        transform = TransformStamped()
        transform.header.stamp = rospy.Time.now()
        transform.header.frame_id = "odom"
        transform.child_frame_id = "base_link"
        transform.transform.translation.x = tvec[0]  # Directly use marker position
        transform.transform.translation.y = tvec[1]
        transform.transform.translation.z = tvec[2]
        transform.transform.rotation.x = quaternion[0]
        transform.transform.rotation.y = quaternion[1]
        transform.transform.rotation.z = quaternion[2]
        transform.transform.rotation.w = quaternion[3]
        self.tf_broadcaster.sendTransform(transform)

        self.tf_broadcaster.sendTransform(transform)

        '''
        # Assuming the camera is mounted on the base_link with a static offset
        camera_link_transform = TransformStamped()
        camera_link_transform.header.stamp = rospy.Time.now()
        camera_link_transform.header.frame_id = "base_link"
        camera_link_transform.child_frame_id = "camera_link"
        additional_offset_x = 0.23  # Adjust as needed
        additional_offset_y = 0.004  # Adjust as needed
        additional_offset_z = 0.025 # Adjust as needed
        camera_link_transform.transform.translation.x = self.static_offset_x + additional_offset_x
        camera_link_transform.transform.translation.y = self.static_offset_y + additional_offset_y
        camera_link_transform.transform.translation.z = self.static_offset_z + additional_offset_z
        camera_link_transform.transform.rotation.x = 0
        camera_link_transform.transform.rotation.y = 0
        camera_link_transform.transform.rotation.z = 0
        camera_link_transform.transform.rotation.w = 1
        self.tf_broadcaster.sendTransform(camera_link_transform)
        '''

    def display_marker(self, tvec, marker_id):
        marker = Marker()
        marker.header.frame_id = "map"
        marker.header.stamp = rospy.Time.now()
        marker.id = marker_id
        marker.type = Marker.SPHERE
        marker.action = Marker.ADD
        marker.pose.position.x = tvec[0]
        marker.pose.position.y = tvec[1]
        marker.pose.position.z = tvec[2]
        marker.pose.orientation.w = 1.0
        marker.scale.x = 5
        marker.scale.y = 5
        marker.scale.z = 5
        marker.color.a = 1.0
        marker.color.r = 1.0
        marker.color.g = 0.0
        marker.color.b = 0.0
        self.marker_pub.publish(marker)

if __name__ == '__main__':
    rospy.init_node('pose_estimator')
    estimator = PoseEstimator()
    rospy.loginfo("PoseEstimator node is running")
    rospy.spin()


