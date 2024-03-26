# sudo apt install python3-gpiozero

from gpiozero import MCP3008
from time import sleep

sensor = MCP3008(0)

while True:
  print(sensor.value)
  sleep(0.2)
