# sudo apt-get install python-rpi.gpio python3-rpi.gpio
# sudo apt install python3-gpiozero
# To install python3 gpio library

# Similar to v1 but pulses right most 

import RPi.GPIO as GPIO # Import Raspberry Pi GPIO library
from time import sleep # Import the sleep function from the time module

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

global BuzzL
global BuzzR
freqL = 261 # middle C
freqR = 175 # F below middle C
BuzzL=GPIO.PWM(lSpeak,freqL)
BuzzR=GPIO.PWM(rSpeak,freqR)


while True: # Run forever
 BuzzR.stop(50)

 # ------------- LEFT -----------------
 GPIO.output(lBuzz, GPIO.HIGH) # Turn on	
 BuzzL.start(50)
 BuzzL.ChangeFrequency(freqL)
 sleep(.5) 
 GPIO.output(lBuzz, GPIO.LOW) # Turn off
 BuzzL.stop(50)
 sleep(.1)
 
 GPIO.output(lBuzz, GPIO.HIGH) # Turn on
 BuzzL.start(50)
 BuzzL.ChangeFrequency(freqL)
 sleep(.5) 
 GPIO.output(lBuzz, GPIO.LOW) # Turn off
 BuzzL.stop(50)
 sleep(.1)
 
 GPIO.output(lBuzz, GPIO.HIGH) # Turn on
 BuzzL.start(50)
 BuzzL.ChangeFrequency(freqL)
 sleep(.5) 
 GPIO.output(lBuzz, GPIO.LOW) # Turn off
 BuzzL.stop(50)
 sleep(1.5)

 # ------------- RIGHT -----------------
 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 BuzzR.start(50)
 BuzzR.ChangeFrequency(freqR)
 sleep(.2) 
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 BuzzR.stop(50)
 sleep(.1)
 
 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 BuzzR.start(50)
 BuzzR.ChangeFrequency(freqR)
 sleep(.55) 
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 BuzzR.stop(50)
 sleep(.1)
 
 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 BuzzR.start(50)
 BuzzR.ChangeFrequency(freqR)
 sleep(.2) 
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 BuzzR.stop(50)
 sleep(.1)
 
 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 BuzzR.start(50)
 BuzzR.ChangeFrequency(freqR)
 sleep(.55) 
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 BuzzR.stop(50)
 
 sleep(1.5)
 
 # ------------- CENTER -----------------
 GPIO.output(rmBuzz, GPIO.HIGH) # Turn on
 GPIO.output(lmBuzz, GPIO.HIGH) # Turn on
 GPIO.output(rBuzz, GPIO.HIGH) # Turn on
 GPIO.output(lBuzz, GPIO.HIGH) # Turn on
 
 BuzzR.stop(50)
 BuzzL.start(50)
 BuzzL.ChangeFrequency(freqL)
 sleep(0.5)
 BuzzR.start(50)
 BuzzR.ChangeFrequency(freqR)
 BuzzL.stop(50)
 sleep(0.5)
 BuzzR.stop(50)
 BuzzL.start(50)
 BuzzL.ChangeFrequency(freqL)
 sleep(0.5)
 BuzzR.start(50)
 BuzzR.ChangeFrequency(freqR)
 BuzzL.stop(50)
 sleep(0.5)
 BuzzR.stop(50)
 BuzzL.start(50)
 BuzzL.ChangeFrequency(freqL)
 sleep(0.5)

 
 # sleep(2.5) 
 GPIO.output(rmBuzz, GPIO.LOW) # Turn off
 GPIO.output(lmBuzz, GPIO.LOW) # Turn off
 GPIO.output(rBuzz, GPIO.LOW) # Turn off
 GPIO.output(lBuzz, GPIO.LOW) # Turn off
 
 BuzzL.stop(50)
 BuzzR.stop(50)
 
 sleep(1.5)

