Last Updated: 18 April 2024

Explanation of scripts
  sensorRL_v1.py - script to run, BOTH IR sensors, alerts right, left, and both R and L obstacles with audio and haptic
  sensorRL_Test_v1.py - runs right,left, and center buzzers and picospeakers WITHOUT IR
  centerTest.py - test script for pulling the min_distance_in_ROI_meters variable
  sensorCenter_v1.py - runs object detection for center with audio and haptic, also prints to screen the object distance (alerts to less than 0.35 m)

Explanation of variables for user haptic and audio feedback

Variables
	Haptic Buzzers
		lBuzz = GPIO pin 17 - LEFT most buzzer
		lmBuzz = GPIO pin 27 - LEFT middle buzzer
		rmBuzz = GPIO pin 22 - RIGHT middle buzzer
		rBuzz = GPIO pin 23 - RIGHT most buzzer
		
	GPIO Ground pins
		ground1 = GPIO pin 16
		ground2 = GPIO pin 20
		ground3 = GPIO pin 21
		ground4 = GPIO pin 19
		
	PicoSpeakers
		lSpeak = GPIO pin 14 - GPIO pins for LEFT and RIGHT picospeaker
		cSpeak = GPIO pin 15 - GPIO pins for CENTER picospeaker
		lPicoSpeak - controls GPIO.PWM activation for lSpeak
		cPicoSpeak - controls GPIO.PWM activation for cSpeak
		freqL = 261 # middle C - frequency for left
		freqR = 130.81 # C below middle C - frequency for right
		freqB = 174.6 # F below middle C - frequency for both left and right
		freqC = 392 # G above middle C - frequency for center

	IR sensors
		sensorR = MCP3008(0) - collects RIGHT IR sensor input from channel 0 of the MCP3008 ADC
		sensorL = MCP3008(1) - collects LEFT IR sensor input from channel 1 of the MCP3008 ADC
		
	
