import RPi.GPIO as GPIO
import time
from test import *
GPIO.setmode(GPIO.BCM)
touchPin1 = 23
touchPin2 = 24
GPIO.setup(touchPin, GPIO.IN)
GPIO.setup(touchPin2, GPIO.IN)
def touch_loop():
	while True:
		if analyze() == "up":
			for i in range(40):
				if analyze() == "up":
					print("double")
					break
				elif i == 39:
					print("single")
				time.sleep(0.01)
		time.sleep(0.1)
def analyze():
	activated1 = False
	activated2 = False
	action = ""
	touchState1 = GPIO.input(touchPin1)
	touchState2 = GPIO.input(touchPin2)
	if touchState1 == 1 and activated1 == False:
		activated1 = True
		return "down1"
	elif touchState1 == 0 and activated1 == True:
		activated1 = False
		return "up1"
	if touchState1 == 1 and activated1 == False:
		activated1 = True
		return "down1"
	elif touchState1 == 0 and activated1 == True:
		activated1 = False
		return "up1"
if __name__ == "__main__":
	touch_loop()