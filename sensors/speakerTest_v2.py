# sudo apt-get install python-rpi.gpio python3-rpi.gpio
# To install python3 gpio library

import RPi.GPIO as GPIO #Import Raspberry Pi GPIO library
from time import sleep # Import the sleep function from the time module

GPIO.setwarnings(False) # Ignore warning
GPIO.setmode(GPIO.BCM) # USe physical pin numbering
GPIO.setup(14, GPIO.OUT, initial =GPIO.LOW) # Set pin to be an output and set initial value to low (off)

global Buzz
freq = 440
Buzz=GPIO.PWM(14,440)
Buzz.start(50)

while True:
	Buzz.ChangeFrequency(freq)
