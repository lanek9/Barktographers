# sudo apt install python3-gpiozero

from gpiozero import MCP3008
from time import sleep

# Define which sensor is being read through which channel
sensorR = MCP3008(0)
sensorL = MCP3008(1)

while True:
  print("Right value")
  print(sensorR.value)

  print("Left value")
  print(sensorL.value)
  
  if sensorR.value >0.5:
    print("Too Close on Right")

  if sensorL.value >0.5:
    print("Too Close on Left")
   
  sleep(0.2)
