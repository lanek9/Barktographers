#!/usr/bin/env python3

import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import cv2.aruco as aruco
import json
import numpy as np
from geometry_msgs.msg import PoseStamped
from visualization_msgs.msg import Marker
import tf2_ros
import tf2_geometry_msgs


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
        self.pose_pub = rospy.Publisher('/transformed_pose', PoseStamped, queue_size=10)
        self.aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_6X6_250)
        self.aruco_params = aruco.DetectorParameters_create()
        
        # Camera Intrinsics
        self.fx = 380.773284912109  # Focal length in x-direction
        self.fy = 379.7900390625    # Focal length in y-direction
        self.cx = 318.193115234375  # Principal point x-coordinate
        self.cy = 238.795227050781  # Principal point y-coordinate
        
        # Distortion Coefficients
        self.dist_coeffs = np.array([-0.0563062429428101, 0.0664431601762772, -0.00116475310642272,
                                     -0.00079997256398, -0.0207314174622297])

        # ArUco tag ID to use for pose estimation
        self.target_tag_id = None  # Change this to the desired tag ID
        
        # Coordinates of the target ArUco tag
        self.target_tag_coordinates = None
        
        # Camera pose estimation result
        self.camera_pose = None
        
        
    def image_callback(self, msg):
        rospy.loginfo("Received image message")

        cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        corners, ids, _ = aruco.detectMarkers(cv_image, self.aruco_dict, parameters=self.aruco_params)
        
        #rospy.loginfo(f"Input image shape: {cv_image.shape}, channels: {cv_image.shape[2]}")
        #rospy.loginfo(f"Camera matrix (fx, fy, cx, cy): {self.fx}, {self.fy}, {self.cx}, {self.cy}")
        #rospy.loginfo(f"Distortion coefficients: {self.dist_coeffs}")
        
        if self.target_tag_id is not None and id_of_current_marker == self.target_tag_id:
            rospy.loginfo(f"Found priority tag ID: {id_of_current_marker}")

        if ids is not None:
            for idx, corner in enumerate(corners):
                id_of_current_marker = ids[idx][0]
                rospy.loginfo(f"Processing tag ID: {id_of_current_marker}")
                corner = corner.reshape(-1, 2).astype(np.float32)  # Ensure proper format
                corner = np.expand_dims(corner, axis=0)  # Add an extra dimension to match OpenCV expectations

                camera_matrix = np.array([[self.fx, 0, self.cx],
                                      [0, self.fy, self.cy],
                                      [0, 0, 1]], dtype=np.float32)

                rvec, tvec, _ = aruco.estimatePoseSingleMarkers(corner, 0.1, camera_matrix, self.dist_coeffs)
            
                rospy.loginfo(f"Rotation Vector (rvec) for Tag ID {id_of_current_marker}: {rvec}")
                rospy.loginfo(f"Translation Vector (tvec) for Tag ID {id_of_current_marker}: {tvec}")
            
                self.estimate_camera_pose(corner[0], id_of_current_marker, rvec, tvec)  # Process pose estimation for this tag
        else:
            rospy.loginfo("No ArUco markers detected")

        

    def estimate_camera_pose(self, tag_center, tag_id, rvec, tvec):
        rospy.loginfo("Estimating camera pose...")
        #corner = corner.reshape(1, -1, 2).astype(np.float32)
        #rvec, tvec, _ = aruco.estimatePoseSingleMarkers(corner, 0.05, (self.fx, self.fy), (self.cx, self.cy), self.dist_coeffs)

        if rvec is not None and tvec is not None:
            rospy.loginfo(f"Pose estimated for tag ID: {tag_id}")

            # Example: Publishing the camera's estimated pose as a PoseStamped message
            pose_msg = PoseStamped()
            pose_msg.header.stamp = rospy.Time.now()
            pose_msg.header.frame_id = "map"
            pose_msg.pose.position.x = tvec[0][0][0]
            pose_msg.pose.position.y = tvec[0][0][1]
            pose_msg.pose.position.z = tvec[0][0][2]
            # Assuming quaternion from rvec for simplicity; consider using a proper conversion
            pose_msg.pose.orientation.x = 0.0
            pose_msg.pose.orientation.y = 0.0
            pose_msg.pose.orientation.z = 0.0
            pose_msg.pose.orientation.w = 1.0
            self.location_pub.publish(pose_msg)
            
            # Print out the estimated camera pose
            rospy.loginfo(f"Estimated Camera Pose: Position - x: {pose_msg.pose.position.x}, y: {pose_msg.pose.position.y}, z: {pose_msg.pose.position.z}")
            #rospy.loginfo(f"Orientation - Assuming fixed orientation for simplicity in this example")

            # Publishing a marker for visualization
            marker = Marker()
            marker.header.stamp = rospy.Time.now()
            marker.header.frame_id = "map"
            marker.id = tag_id  # Using tag_id to differentiate markers for each tag
            marker.type = Marker.ARROW
            marker.action = Marker.ADD
            marker.pose.position.x = tvec[0][0][0]
            marker.pose.position.y = tvec[0][0][1]
            marker.pose.position.z = tvec[0][0][2]
            marker.pose.orientation.x = 0.0  # These orientation values might need adjustments
            marker.pose.orientation.y = 0.0
            marker.pose.orientation.z = 0.0
            marker.pose.orientation.w = 1.0
            marker.scale.x = 0.2  # Customize these values as needed
            marker.scale.y = 0.05
            marker.scale.z = 0.05
            marker.color.a = 1.0  # Don't forget to set the alpha!
            marker.color.r = 1.0
            marker.color.g = 1.0
            marker.color.b = 0.0
            self.marker_pub.publish(marker)
        else:
            rospy.loginfo(f"Failed to estimate pose for tag ID: {tag_id}")
        
            
if __name__ == '__main__':
    rospy.init_node('pose_estimator')
    estimator = PoseEstimator()
    rospy.loginfo("PoseEstimator node is running")
    rospy.spin()
 

