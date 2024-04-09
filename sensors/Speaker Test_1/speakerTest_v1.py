# -*- coding: utf-8 -*-
"""
Created on Sat Apr  6 12:51:26 2024

@author: mkuo2
"""

import threading
import subprocess
from time import sleep # Import the sleep function from the time module

def run_script(script_name):
    subprocess.run(["python", script_name])

if __name__ == "__main__":
    rightPico_v1_thread = threading.Thread(target=run_script, args=("testScript1.py",))
    leftPico_v1_thread = threading.Thread(target=run_script, args=("testScript2.py",))

    rightPico_v1_thread.start()
    sleep(1)
    leftPico_v1_thread.start()

    print('TEST 123 TEST 123')

    script1_thread.join()
    script2_thread.join()
    

    print("Both scripts have finished executing.")