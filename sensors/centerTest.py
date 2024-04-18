# Script for center obstacle detection
# Draws info from object_distance.py

# sudo apt-get install python-rpi.gpio python3-rpi.gpio
# sudo apt install python3-gpiozero
# To install python3 gpio library

import rospy
from std_msgs.msg import Float32

import RPi.GPIO as GPIO # Import Raspberry Pi GPIO library
from time import sleep # Import the sleep function from the time module
from gpiozero import MCP3008 # Import MCP3008 library


class centerTestNode:
    def __init__(self):
	# Initialize ROS node
        rospy.init_node('centerTest', anonymous=True)
        
        # Subscriber to depth image topic
        self.center_subscriber = rospy.Subscriber('/object_distance', Float32, self.distance_callback)
        
        
        # Log initialization message
        rospy.loginfo("Center test node has started")

    # ------------- SETUP FOR PULLING OBJECT DISTANCE -------------
    # Define a callback function to handle incoming messages
    def distance_callback(self, msg):
        min_distance = msg.data
        print("Min center distance", min_distance)

        #while True:
        print(min_distance)
        print('This loop is running')
  
        if min_distance < 0.4:
            print('min distance is:', min_distance)
  
        #    sleep(1)

if __name__ == '__main__':
    centerTest_node = centerTestNode()
    try:
        rospy.spin()
    except rospy.ROSInterruptException:
        rospy.loginfo("center test node shut down.")


