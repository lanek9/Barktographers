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

# ------------- SETUP FOR PULLING OBJECT DISTANCE -------------
# Define a callback function to handle incoming messages
def distance_callback(msg):
  # Function will be called whenever a new message is received
  min_distance = msg.data
  print("Min center distanceL",min_distance)

def main():
  rospy.init_node('distance_subscriber') # Initialize ROS node
  rospy.Subscriber('min_distance_in_roi_meters', Float32, distance_callback)
  rospy.spin()

if __name__ == '__main__':
  main()


while True:

  print(min_distance)
  
  if min_distance < 0.4
    print('min distance is:',min_distance)
  
  sleep(1)
