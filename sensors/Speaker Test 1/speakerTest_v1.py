# -*- coding: utf-8 -*-
"""
Created on Sat Apr  6 12:51:26 2024

@author: mkuo2
"""

import threading
import subprocess
from time import sleep # Import the sleep function from the time module

def run_script(script_name):
    subprocess.run(["python3", script_name])

if __name__ == "__main__":
    script1_thread = threading.Thread(target=run_script, args=("rightPico_v1.py",))
    script2_thread = threading.Thread(target=run_script, args=("leftPico_v1.py",))

    script1_thread.start()
    sleep(1)
    script2_thread.start()

    print('TEST 123 TEST 123')

    script1_thread.join()
    script2_thread.join()
    

    print("Both scripts have finished executing.")
