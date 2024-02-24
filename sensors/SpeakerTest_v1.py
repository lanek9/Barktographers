# sudo apt install python3-gpiozero

from gpiozero import TonalBuzzer
from time import sleep

buzzer = TonalBuzzer(9)

while True:
    buzzer.play(frequency=1000)  # Send 1KHz sound signal
    sleep(1)                      # ...for 1 sec
    buzzer.stop()                 # Stop sound
    sleep(1)                      # ...for 1 sec
