# sudo apt-get install python-rpi.gpio python3-rpi.gpio
# To install python3 gpio library

import RPi.GPIO as GPIO #Import Raspberry Pi GPIO library
from time import sleep # Import the sleep function from the time module

GPIO.setwarnings(False) # Ignore warning
GPIO.setmode(GPIO.BCM) # USe physical pin numbering

# ---- Speaker Setup and Pin Designation ----
lSpeak = 14  # Assigned according to GPIO numbering
rSpeak = 15

# Set pin to be an output and set initial value to low (off)
GPIO.setup(lSpeak, GPIO.OUT, initial =GPIO.LOW)
GPIO.setup(rSpeak, GPIO.OUT, initial =GPIO.LOW) 

global BuzzL
global BuzzR
freqL = 261 # middle C
# freqR = 195 # G below middle C
# freqR = 175 # F below middle C
BuzzL=GPIO.PWM(lSpeak,freqL)
BuzzR=GPIO.PWM(rSpeak,freqR)

while True:
   # --- Play Left Speaker ---	
   BuzzL.start(50)
   BuzzL.ChangeFrequency(freqL)
   BuzzR.stop(50)
   
   sleep(0.5)

   # --- Play Right Speaker ---
   BuzzL.stop(50)
   BuzzR.start(50)
   BuzzR.ChangeFrequency(freqR)
   
   sleep(0.5)


