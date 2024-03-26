# sudo apt-get install python-rpi.gpio python3-rpi.gpio
# To install python3 gpio library

import RPi.GPIO as GPIO # Import Raspberry Pi GPIO library
from time import sleep # Import the sleep function from the time module

pin = 17

GPIO.setwarnings(False) # Ignore warning for now
GPIO.setmode(GPIO.BOARD) # Use physical pin numbering
GPIO.setup(pin# sudo apt install python3-gpiozero, GPIO.OUT, initial=GPIO.LOW) # Set pin 8 to be an output pin and set initial value to low (off)

while True: # Run forever
 GPIO.output(pin, GPIO.HIGH) # Turn on
 sleep(1) # Sleep for 1 second
 GPIO.output(pin, GPIO.LOW) # Turn off
 sleep(1) # Sleep for 1 second
