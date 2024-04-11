# sudo apt-get install python-rpi.gpio python3-rpi.gpio
# sudo apt install python3-gpiozero
# To install python3 gpio library

# Similar to v1 but pulses right most 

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
GPIO.setup(lBuzz, GPIO.OUT, initial =GPIO.LOW) # Set pin to be an output and set initial value to low (off)
GPIO.setup(lmBuzz, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(rmBuzz, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(rBuzz, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(ground1, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(ground2, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(ground3, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(ground4, GPIO.OUT, initial =GPIO.LOW)



while True: # Run forever


 # ------------ Left -------------------
 GPIO.output(lBuzz, GPIO.HIGH) # Turn on
 sleep(.55) 
 GPIO.output(lBuzz, GPIO.LOW) # Turn off
 sleep(.15)
 GPIO.output(lBuzz, GPIO.HIGH) # Turn on
 sleep(.55) 
 GPIO.output(lBuzz, GPIO.LOW) # Turn off
 sleep(.15)
 GPIO.output(lBuzz, GPIO.HIGH) # Turn on
 sleep(.55) 
 GPIO.output(lBuzz, GPIO.LOW) # Turn off
 sleep(1.5)

 # ------------ Right -------------------
 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 sleep(.2) 
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 sleep(.1)
 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 sleep(.55) 
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 sleep(.1)
 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 sleep(.2) 
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 sleep(.1)
 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 sleep(.55) 
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 sleep(.1)
 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 sleep(.2) 
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 sleep(1.5)
 
 # ----------- Both R and L --------------
 GPIO.output(lBuzz, GPIO.HIGH) # Turn on
 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 sleep(.25) 
 GPIO.output(lBuzz, GPIO.LOW) # Turn off
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 sleep(.08)
 GPIO.output(lBuzz, GPIO.HIGH) # Turn on
 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 sleep(.25) 
 GPIO.output(lBuzz, GPIO.LOW) # Turn off
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 sleep(.08)
 GPIO.output(lBuzz, GPIO.HIGH) # Turn on
 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 sleep(.25) 
 GPIO.output(lBuzz, GPIO.LOW) # Turn off 
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 sleep(.08)
 GPIO.output(lBuzz, GPIO.HIGH) # Turn on
 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 sleep(.25) 
 GPIO.output(lBuzz, GPIO.LOW) # Turn off
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 sleep(.08)
 GPIO.output(lBuzz, GPIO.HIGH) # Turn on
 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 sleep(.25) 
 GPIO.output(lBuzz, GPIO.LOW) # Turn off
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 sleep(1.5)
 
 # ------------ Center -------------------
 
 GPIO.output(rmBuzz, GPIO.HIGH) # Turn on
 GPIO.output(lmBuzz, GPIO.HIGH) # Turn on
 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 GPIO.output(lBuzz, GPIO.HIGH) # Turn on
 sleep(2.5) 
 
 
 
 GPIO.output(rmBuzz, GPIO.LOW) # Turn off
 GPIO.output(lmBuzz, GPIO.LOW) # Turn off
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 GPIO.output(lBuzz, GPIO.LOW) # Turn off
 sleep(1.5)

