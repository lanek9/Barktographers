# sudo apt-get install python-rpi.gpio python3-rpi.gpio
# sudo apt install python3-gpiozero
# To install python3 gpio library

# Script to alternate running each buzzer

import RPi.GPIO as GPIO # Import Raspberry Pi GPIO library
from time import sleep # Import the sleep function from the time module

# L Buzz - 17, LM Buzz - 27, RM Buzz - 22, R Buzz - 23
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
GPIO.setmode(GPIO.BCM) # USe physical pin numbering

# Set pin to be an output and set initial value to low (off)
GPIO.setup(lBuzz, GPIO.OUT, initial =GPIO.LOW) 
GPIO.setup(lmBuzz, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(rmBuzz, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(rBuzz, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(ground1, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(ground2, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(ground3, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(ground4, GPIO.OUT, initial =GPIO.LOW)



while True: # Run forever
 GPIO.output(lBuzz, GPIO.HIGH) # Turn on
 sleep(2) # Sleep for 1 second
 GPIO.output(lBuzz, GPIO.LOW) # Turn off
 sleep(1)

 GPIO.output(lmBuzz, GPIO.HIGH) # Turn on
 sleep(2) # Sleep for 1 second
 GPIO.output(lmBuzz, GPIO.LOW) # Turn off
 sleep(1)

 GPIO.output(rmBuzz, GPIO.HIGH) # Turn on
 sleep(2) # Sleep for 1 second
 GPIO.output(rmBuzz, GPIO.LOW) # Turn off
 sleep(1)

 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 sleep(2) # Sleep for 1 second
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 sleep(1) # Sleep for 1 second
