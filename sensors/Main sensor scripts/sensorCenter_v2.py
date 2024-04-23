# Script for center obstacle detection
# Draws info from object_distance.py

# sudo apt-get install python-rpi.gpio python3-rpi.gpio
# sudo apt install python3-gpiozero
# To install python3 gpio library

# Script for center obstacle detection
# Draws info from object_distance.py

# sudo apt-get install python-rpi.gpio python3-rpi.gpio
# sudo apt install python3-gpiozero
# To install python3 gpio library

import rospy
from std_msgs.msg import Float32
import time
import RPi.GPIO as GPIO # Import Raspberry Pi GPIO library
from time import sleep # Import the sleep function from the time module
from gpiozero import MCP3008 # Import MCP3008 library


# ---------------------- BUZZER SETUP -------------------------

# L Buzz - 17, LM Buzz - 27, RM Buzz - 22, R Buzz - 23 - buzzer pin definitions
lBuzz = 17
lmBuzz = 27
rmBuzz = 22
rBuzz = 23

# GPIO Ground pins
ground1 = 16
ground2 = 20
ground3 = 21
ground4 = 19

GPIO.setwarnings(False) # Ignore warning
GPIO.setmode(GPIO.BCM) # Use physical pin numbering

# Set pin to be an output and set initial value to low (off)
GPIO.setup(lBuzz, GPIO.OUT, initial =GPIO.LOW) 
GPIO.setup(lmBuzz, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(rmBuzz, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(rBuzz, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(ground1, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(ground2, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(ground3, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(ground4, GPIO.OUT, initial =GPIO.LOW)

# ---------------------- SPEAKER SETUP ------------------------
# Define GPIO pins for picospeaker
lSpeak = 14  # Assigned according to GPIO numbering
cSpeak = 15

# Set pin to be an output and set initial value to low (off)
GPIO.setup(lSpeak, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(cSpeak, GPIO.OUT, initial =GPIO.LOW) 

global lPicoSpeak
global rPicoSpeak
global cPicoSpeak
freqL = 261 # middle C
freqR = 130.81 # C below middle C
freqB = 174.6 # F below middle C
freqC = 392 # G above middle C
lPicoSpeak=GPIO.PWM(lSpeak,freqL)
cPicoSpeak=GPIO.PWM(cSpeak,freqC)

cPicoSpeak.stop(50)
lPicoSpeak.stop(50)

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
        # print("Min center distance", min_distance)

        #while True:
        rospy.loginfo(f'{min_distance:.2f} meters')
        #print('This loop is running')
  
        if min_distance < 0.35 and min_distance > 0.01:
            rospy.loginfo(f'Center Object Detected at: {min_distance:.3f} meters')
            rospy.loginfo('BUZZERS AND SPEAKERS ACTIVATED')
            
            GPIO.output(rmBuzz, GPIO.HIGH) # Turn on
            GPIO.output(lmBuzz, GPIO.HIGH) # Turn on
            GPIO.output(rBuzz, GPIO.HIGH) # Turn on
            GPIO.output(lBuzz, GPIO.HIGH) # Turn on
            
            startT = time.time() 
            count = 0
            while count<5:
                cPicoSpeak.start(50)   
                cPicoSpeak.ChangeFrequency(freqC)
                lPicoSpeak.start(50)   
                lPicoSpeak.ChangeFrequency(freqC)
                endT = time.time()
                if (endT-startT)>.5:
                    count+=1
                    startT = time.time()
                    while (endT-startT)<.1:
                        endT = time.time()
                        lPicoSpeak.stop(50)
                        cPicoSpeak.stop(50)
        else:
 	    # Turn off buzzers and picospeakers
            GPIO.output(rmBuzz, GPIO.LOW) # Turn off
            GPIO.output(lmBuzz, GPIO.LOW) # Turn off
            GPIO.output(rBuzz, GPIO.LOW) # Turn off
            GPIO.output(lBuzz, GPIO.LOW) # Turn off
 
            lPicoSpeak.stop(50)
            cPicoSpeak.stop(50)
  
        #    sleep(1)

if __name__ == '__main__':
    centerTest_node = centerTestNode()
    try:
        rospy.spin()
    except rospy.ROSInterruptException:
        rospy.loginfo("center test node shut down.")
 

