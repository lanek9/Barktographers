# Integrates only Left side

# To install python3 gpio library
# sudo apt-get install python-rpi.gpio python3-rpi.gpio
# sudo apt install python3-gpiozero

import RPi.GPIO as GPIO # Import Raspberry Pi GPIO library
from time import sleep # Import the sleep function from the time module
from gpiozero import MCP3008

# ---------------------- IR SENSOR SETUP ----------------------
sensor = MCP3008(0)

# ---------------------- BUZZER SETUP -------------------------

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

# ---------------------- SPEAKER SETUP ------------------------
lSpeak = 14  # Assigned according to GPIO numbering
rSpeak = 15

# Set pin to be an output and set initial value to low (off)
GPIO.setup(lSpeak, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(rSpeak, GPIO.OUT, initial =GPIO.LOW) 

global BuzzL # Define global variables
global BuzzR
freqL = 261 # middle C
freqR = 175 # F below middle C
BuzzL=GPIO.PWM(lSpeak,freqL)  # Define output frequency
BuzzR=GPIO.PWM(rSpeak,freqR)


while True: # Run forever
 BuzzR.stop(50)

 if sensor.value >0.5:
   print(sensor.value)
   print("Left")
   # ------------- LEFT -----------------
   GPIO.output(lBuzz, GPIO.HIGH) # Turn on	buzzer
   BuzzL.start(50)               # Turn on L picospeaker
   BuzzL.ChangeFrequency(freqL) 
   sleep(.5) 
   GPIO.output(lBuzz, GPIO.LOW) # Turn off buzzer
   BuzzL.stop(50)               # Stop L picospeaker
   sleep(.1)
 
   GPIO.output(lBuzz, GPIO.HIGH) # Turn on buzzer
   BuzzL.start(50)               # Turn on L picospeaker
   BuzzL.ChangeFrequency(freqL)
   sleep(.5) 
   GPIO.output(lBuzz, GPIO.LOW) # Turn off buzzer
   BuzzL.stop(50)               # Stop L picospeaker
   sleep(.1)
 
   GPIO.output(lBuzz, GPIO.HIGH) # Turn on buzzer
   BuzzL.start(50)               # Turn on L picospeaker
   BuzzL.ChangeFrequency(freqL)
   sleep(.5) 
   GPIO.output(lBuzz, GPIO.LOW) # Turn off buzzer
   BuzzL.stop(50)               # Stop L picospeaker
   sleep(1.5)

 
 
 # sleep(2.5) 
 GPIO.output(rmBuzz, GPIO.LOW) # Turn off
 GPIO.output(lmBuzz, GPIO.LOW) # Turn off
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 GPIO.output(lBuzz, GPIO.LOW) # Turn off
 
 BuzzL.stop(50)
 BuzzR.stop(50)
 
 sleep(1.5)

