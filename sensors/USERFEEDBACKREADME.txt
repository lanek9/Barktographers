Last Updated: 06 April 2024

Explanation of scripts
	rightAllSensors_v1.py - script for RIGHT IR sensor, buzzer, and picospeaker
	leftAllSensors_v1.py - script for LEFT IR sensor, buzzer, and picospeaker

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
		lSpeak = GPIO pin 14 - GPIO pins for LEFT picospeaker
		rSpeak = GPIO pin 15 - GPIO pins for RIGHT picospeaker
		lPicoSpeak - controls GPIO.PWM activation for lSpeak
		rPicoSpeak - controls GPIO.PWM activation for rSpeak
		freqL = ### - frequency for LEFT picospeaker
		freqR = ### - frequency for RIGHT picospeaker
		
	IR sensors
		sensorR = MCP3008(0) - collects RIGHT IR sensor input from channel 0 of the MCP3008 ADC
		sensorL = MCP3008(1) - collects LEFT IR sensor input from channel 1 of the MCP3008 ADC
		
	
