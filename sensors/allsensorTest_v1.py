# Tests that the IR sensor, buzzers, and speakers all work
# Alternates between the L and R speaker while also alternating between each of the buzzers

# ---- Buzzer and Speaker Setup ----
import RPi.GPIO as GPIO #Import Raspberry Pi GPIO library

# ---- IR Sensor Setup ----
from gpiozero import MCP3008
from time import sleep # Import the sleep function from the time module

sensor = MCP3008(0)   # Define ir sensor read in

# ---- Buzzers Setup ----
lBuzz = 17    # Assigned according to GPIO numbering
lmBuzz = 27
rmBuzz = 22
rBuzz = 23

# GPIO Ground pins
ground1 = 16   # Assigned according to GPIO numbering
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


# ---- Speaker Setup and Pin Designation ----
lSpeak = 14  # Assigned according to GPIO numbering
rSpeak = 15

GPIO.setwarnings(False) # Ignore warning
GPIO.setmode(GPIO.BCM) # USe physical pin numbering

# Set pin to be an output and set initial value to low (off)
GPIO.setup(lSpeak, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(rSpeak, GPIO.OUT, initial =GPIO.LOW) 

global BuzzL
global BuzzR
freqL = 261 # middle C
freqR = 175 # F below middle C
BuzzL=GPIO.PWM(lSpeak,freqL)
BuzzR=GPIO.PWM(rSpeak,freqR)

if sensor.value < 0.9:

   while True:
       print(sensor.value)
	
       # --- Play Left Speaker ---	
       BuzzL.start(50)
       BuzzL.ChangeFrequency(freqL)
       BuzzR.stop(50)
   
       GPIO.output(lBuzz, GPIO.HIGH) # Turn on
       GPIO.output(lmBuzz, GPIO.HIGH) # Turn on
       sleep(1) # Sleep for 1 second
       GPIO.output(lBuzz, GPIO.LOW) # Turn off
       GPIO.output(lmBuzz, GPIO.LOW) # Turn off
       
       print(sensor.value)
       
       GPIO.output(lmBuzz, GPIO.HIGH) # Turn on
       sleep(1) # Sleep for 1 second
       GPIO.output(lmBuzz, GPIO.LOW) # Turn off
   
       sleep(1)
       
       print(sensor.value)
       
       # --- Play Right Speaker ---
       BuzzL.stop(50)
       BuzzR.start(50)
       BuzzR.ChangeFrequency(freqR)
   
       GPIO.output(rmBuzz, GPIO.HIGH) # Turn on
       sleep(1) # Sleep for 1 second
       GPIO.output(rmBuzz, GPIO.LOW) # Turn off
   
       print(sensor.value)
        
       GPIO.output(rBuzz, GPIO.HIGH) # Turn on
       sleep(1) # Sleep for 1 second
       GPIO.output(rBuzz, GPIO.LOW) # Turn off
   
       sleep(1)
   
