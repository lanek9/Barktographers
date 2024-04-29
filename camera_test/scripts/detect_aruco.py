#!/usr/bin/env python3

import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import cv2.aruco as aruco
import json
import numpy as np

def load_metadata(json_file):
    with open(json_file, 'r') as file:
        data = json.load(file)
    return {item["id"]: item for item in data["tags"]}

class ArucoAnnotator:
    def __init__(self):
        rospy.loginfo("Initializing ArucoAnnotator...")
        self.bridge = CvBridge()
        self.metadata = load_metadata('/home/lane/catkin_ws/src/Barktographers/camera_test/json/aruco_tags_info.json')
        self.image_sub = rospy.Subscriber('/camera/color/image_raw', Image, self.image_callback)
        self.annotated_image_pub = rospy.Publisher('/annotated_image', Image, queue_size=10)
        self.aruco_dict = aruco.getPredefinedDictionary(aruco.DICT_6X6_250)
        self.aruco_params = aruco.DetectorParameters_create()
        
        # Camera matrix and distortion coefficients from Script 1
        self.camera_matrix = np.array([
            [380.773284912109, 0, 318.193115234375],
            [0, 379.7900390625, 238.795227050781],
            [0, 0, 1]
        ], dtype=np.float32)
        self.dist_coeffs = np.array([-0.0563062429428101, 0.0664431601762772, 
                                     -0.00116475310642272, -0.00079997256398, 
                                     -0.0207314174622297], dtype=np.float32)
        
        # ArUco marker size in meters and offset correction from Script 1
        self.marker_length = 0.09525
        self.offset_correction = 0.0762    #0.0254

    def image_callback(self, msg):
        cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        corners, ids, _ = aruco.detectMarkers(cv_image, self.aruco_dict, parameters=self.aruco_params)
        
        if ids is not None:
            aruco.drawDetectedMarkers(cv_image, corners, ids)
            rvecs, tvecs, _ = aruco.estimatePoseSingleMarkers(corners, self.marker_length, self.camera_matrix, self.dist_coeffs)
            for i, (rvec, tvec) in enumerate(zip(rvecs, tvecs)):
                cv2.drawFrameAxes(cv_image, self.camera_matrix, self.dist_coeffs, rvec, tvec, self.marker_length * 0.5)
                distance_meters = np.linalg.norm(tvec) - self.offset_correction
                distance_inches = distance_meters * 39.3701
                cv2.putText(cv_image, f"ID {ids[i][0]} Dist: {distance_inches:.2f}in", 
                            (int(corners[i][0][0][0]), int(corners[i][0][0][1]) - 15), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
                # Optional: Include metadata annotation if needed

        annotated_image_msg = self.bridge.cv2_to_imgmsg(cv_image, "bgr8")
        self.annotated_image_pub.publish(annotated_image_msg)

if __name__ == '__main__':
    rospy.init_node('aruco_annotator')
    annotator = ArucoAnnotator()
    rospy.loginfo("ArucoAnnotator node is running")
    rospy.spin()

