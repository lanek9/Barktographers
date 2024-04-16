# sudo apt-get install python-rpi.gpio python3-rpi.gpio
# sudo apt install python3-gpiozero
# To install python3 gpio library

import RPi.GPIO as GPIO # Import Raspberry Pi GPIO library
from time import sleep # Import the sleep function from the time module
from gpiozero import MCP3008 # Import MCP3008 library

# ---------------------- IR SENSOR SETUP ----------------------
sensorR = MCP3008(0)
sensorL = MCP3008(1)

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
rSpeak = 14
cSpeak = 15

# Set pin to be an output and set initial value to low (off)
GPIO.setup(lSpeak, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(rSpeak, GPIO.OUT, initial =GPIO.LOW) 
GPIO.setup(cSpeak, GPIO.OUT, initial =GPIO.LOW) 

global lPicoSpeak
global rPicoSpeak
global cPicoSpeak
freqL = 261 # middle C
freqR = 130.81 # C below middle C
freqC = 196.0 # G below middle C
lPicoSpeak=GPIO.PWM(lSpeak,freqL)
rPicoSpeak=GPIO.PWM(rSpeak,freqR)
cPicoSpeak=GPIO.PWM(cSpeak,freqC)


while True: # Run forever
  rPicoSpeak.stop(50)
  lPicoSpeak.stop(50)

 # ------------- LEFT -----------------
 # if sensorL.value >0.5:
  print(sensorL.value)
  print("Left")

  GPIO.output(lBuzz, GPIO.HIGH) # Turn on	buzzer
  lPicoSpeak.start(50)               # Turn on L picospeaker
  lPicoSpeak.ChangeFrequency(freqL) 
  sleep(.5) 
  GPIO.output(lBuzz, GPIO.LOW) # Turn off buzzer
  lPicoSpeak.stop(50)               # Stop L picospeaker
  sleep(.1)
  
  GPIO.output(lBuzz, GPIO.HIGH) # Turn on buzzer
  lPicoSpeak.start(50)               # Turn on L picospeaker
  lPicoSpeak.ChangeFrequency(freqL)
  sleep(.5) 
  GPIO.output(lBuzz, GPIO.LOW) # Turn off buzzer
  lPicoSpeak.stop(50)               # Stop L picospeaker
  sleep(.1)
  
  GPIO.output(lBuzz, GPIO.HIGH) # Turn on buzzer
  lPicoSpeak.start(50)               # Turn on L picospeaker
  lPicoSpeak.ChangeFrequency(freqL)
  sleep(.5) 
  GPIO.output(lBuzz, GPIO.LOW) # Turn off buzzer
  lPicoSpeak.stop(50)               # Stop L picospeaker
  sleep(1.5)

# ------------- RIGHT -----------------
 # if sensorR.value >0.5:
  print(sensorR.value)
  print("Right")
  
  GPIO.output(rBuzz, GPIO.HIGH) # Turn on
  rPicoSpeak.start(50)
  rPicoSpeak.ChangeFrequency(freqR)
  sleep(.2) 
  GPIO.output(rBuzz, GPIO.LOW) # Turn off
  rPicoSpeak.stop(50)
  sleep(.1)
 
  GPIO.output(rBuzz, GPIO.HIGH) # Turn on
  rPicoSpeak.start(50)
  rPicoSpeak.ChangeFrequency(freqR)
  sleep(.55) 
  GPIO.output(rBuzz, GPIO.LOW) # Turn off
  rPicoSpeak.stop(50)
  sleep(.1)
 
  GPIO.output(rBuzz, GPIO.HIGH) # Turn on
  rPicoSpeak.start(50)
  rPicoSpeak.ChangeFrequency(freqR)
  sleep(.2) 
  GPIO.output(rBuzz, GPIO.LOW) # Turn off
  rPicoSpeak.stop(50)
  sleep(.1)
 
  GPIO.output(rBuzz, GPIO.HIGH) # Turn on
  rPicoSpeak.start(50)
  rPicoSpeak.ChangeFrequency(freqR)
  sleep(.55) 
  GPIO.output(rBuzz, GPIO.LOW) # Turn off
  rPicoSpeak.stop(50)
  sleep(1.5)
  
 # ----------- Both R and L --------------
  print('Both')
  
  lPicoSpeak.start(50)   
  lPicoSpeak.ChangeFrequency(freqL)
  GPIO.output(lBuzz, GPIO.HIGH) # Turn on
  sleep(.25) 
  GPIO.output(lBuzz, GPIO.LOW) # Turn off
  lPicoSpeak.stop(50)
  sleep(.08)
  
  lPicoSpeak.start(50)   
  lPicoSpeak.ChangeFrequency(freqL)
  GPIO.output(rBuzz, GPIO.HIGH) # Turn on
  sleep(.25)
  GPIO.output(rBuzz, GPIO.LOW) # Turn off  
  lPicoSpeak.stop(50)
  sleep(.08)
  
  lPicoSpeak.start(50)   
  lPicoSpeak.ChangeFrequency(freqL)
  GPIO.output(lBuzz, GPIO.HIGH) # Turn on  
  sleep(.25) 
  GPIO.output(lBuzz, GPIO.LOW) # Turn off
  lPicoSpeak.stop(50)
  sleep(.08)
  
  lPicoSpeak.start(50)   
  lPicoSpeak.ChangeFrequency(freqL)L)
  GPIO.output(rBuzz, GPIO.HIGH) # Turn on 
  sleep(.25) 
  GPIO.output(rBuzz, GPIO.LOW) # Turn off
  lPicoSpeak.stop(50)
  sleep(.08)
  
  lPicoSpeak.start(50)   
  lPicoSpeak.ChangeFrequency(freqL)
  GPIO.output(lBuzz, GPIO.HIGH) # Turn on 
  sleep(.25)
  GPIO.output(lBuzz, GPIO.LOW) # Turn off
  lPicoSpeak.stop(50)
  sleep(0.5)
 
# ------------- CENTER -----------------

# Integrating Intel camera, if an obstacle is within 0.4m alert that there is a center obstacle
# If min_distance_in_roi_meters < 0.4
  GPIO.output(rmBuzz, GPIO.HIGH) # Turn on
  GPIO.output(lmBuzz, GPIO.HIGH) # Turn on
  GPIO.output(rBuzz, GPIO.HIGH) # Turn on
  GPIO.output(lBuzz, GPIO.HIGH) # Turn on
 
  cPicoSpeak.start(50)   
  cPicoSpeak.ChangeFrequency(freqC)
  sleep(.5) 
  cPicoSpeak.stop(50)
  sleep(.1)
  cPicoSpeak.start(50)   
  cPicoSpeak.ChangeFrequency(freqC)
  sleep(.5) 
  cPicoSpeak.stop(50)
  sleep(.1)
  cPicoSpeak.start(50)   
  cPicoSpeak.ChangeFrequency(freqC)
  sleep(.5) 
  cPicoSpeak.stop(50)
  sleep(.1)
  cPicoSpeak.start(50)   
  cPicoSpeak.ChangeFrequency(freqC)
  sleep(.5) 
  cPicoSpeak.stop(50)
  sleep(.1)
  cPicoSpeak.start(50)   
  cPicoSpeak.ChangeFrequency(freqC)
  sleep(.5) 
  cPicoSpeak.stop(50)
  sleep(.1)

 # Turn off buzzers and picospeakers
  GPIO.output(rmBuzz, GPIO.LOW) # Turn off
  GPIO.output(lmBuzz, GPIO.LOW) # Turn off
  GPIO.output(rBuzz, GPIO.LOW) # Turn off
  GPIO.output(lBuzz, GPIO.LOW) # Turn off
 
  lPicoSpeak.stop(50)
  rPicoSpeak.stop(50)
 
  sleep(1.5)
