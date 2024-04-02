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
        
        # Get the room number from ROS parameter, set via the launch file
        rospy.loginfo("Fetching parameters...")
        self.target_room_number = str(rospy.get_param('/plan_path4/room_number', '1'))
        rospy.loginfo(f"Room Number: {self.target_room_number}")
        self.scanned_coordinates = None  # Initialize scanned_coordinates here
        


    def image_callback(self, msg):
        cv_image = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        corners, ids, _ = aruco.detectMarkers(cv_image, self.aruco_dict, parameters=self.aruco_params)
        
        if ids is not None:
            for i, tag_id in enumerate(ids.flatten()):
                tag_id_str = str(tag_id)
                
                if tag_id_str in self.metadata:
                    tag_metadata = self.metadata[tag_id_str]
                    corner = corners[i][0]
                    top_left = tuple(corner[0].astype(int))
                    cv2.putText(cv_image, f"ID: {tag_id}, Desc: {tag_metadata['description']}", top_left, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                    rospy.loginfo(f"Annotated Tag ID: {tag_id}, Description: {tag_metadata['description']}")
                    
                # Compare the coordinates of the scanned tag with the target room coordinates
                    self.scanned_coordinates = np.array(tag_metadata['coordinates'])
                    target_coordinates = np.array(self.metadata[self.target_room_number]['coordinates'])
                    if np.allclose(self.scanned_coordinates, target_coordinates):
                        rospy.loginfo("Goal Reached: Detected target ArUco tag with matching coordinates.")
                    #else:
                        #rospy.loginfo("Goal Not Reached: Detected target ArUco tag, but coordinates do not match.")
                    
        #else:
            #rospy.loginfo("No ArUco tags detected.")
            
        

        annotated_image_msg = self.bridge.cv2_to_imgmsg(cv_image, "bgr8")
        self.annotated_image_pub.publish(annotated_image_msg)
        #rospy.loginfo("Annotated image published")

if __name__ == '__main__':
    rospy.init_node('aruco_annotator')
    annotator = ArucoAnnotator()
    rospy.loginfo("ArucoAnnotator node is running")
    rospy.spin()

