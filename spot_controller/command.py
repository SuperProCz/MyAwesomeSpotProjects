import bosdyn.client
import argparse
import os
import sys
import time
import bosdyn.client.util
import bosdyn.client.lease
import bosdyn.client.auth
from bosdyn.client.robot_command import RobotCommandBuilder, RobotCommandClient, blocking_stand
from bosdyn.client.image import ImageClient
from bosdyn.client.robot_state import RobotStateClient
import bosdyn.geometry
#import cv2 as cv
import io
import numpy as np
import threading
#import stitch_front_images
from playsound import playsound
import RPi.GPIO as GPIO
import time
prevCircle = None

GPIO.setmode(GPIO.BCM)
touchPin = 23
GPIO.setup(touchPin, GPIO.IN)
activated = False

def detect_circles(frame, return_center=False):
	global prevCircle
	dist = lambda x1, y1, x2, y2: (x1-x2)**2 + (y1-y2)**2
	circles = cv.HoughCircles(frame, cv.HOUGH_GRADIENT_ALT, 1.5, 100, param1=300, param2=0.8, minRadius=65, maxRadius=400)
	if circles is not None:
		circles = np.uint16(np.around(circles))
		chosen = None
		for i in circles[0, :]:
			if chosen is None: chosen = i
			if prevCircle is not None:
				if dist(chosen[0], chosen[1], prevCircle[0], prevCircle[1]) <= dist(i[0], i[1], prevCircle[0], prevCircle[1]):
					chosen = i

		cv.circle(frame, (chosen[0], chosen[1]), 1, (0,0,255), 3)
		cv.circle(frame, (chosen[0], chosen[1]), chosen[2], (0,255,0))
		prevCircle = chosen
	if return_center:
		return frame, (chosen[0], chosen[1])
	else:
		return frame


def main(argv):
	global command_client
	
	sdk = bosdyn.client.create_standard_sdk('FesidyPejsek')
	robot = sdk.create_robot('192.168.80.3')

	auth_client = robot.ensure_client(bosdyn.client.auth.AuthClient.default_service_name)
	robot.authenticate("admin", '6k1ad7psb2a5')

	robot.time_sync.wait_for_sync()

	robot_state_client = robot.ensure_client(RobotStateClient.default_service_name)


	estop_client = robot.ensure_client('estop')
	estop_endpoint = bosdyn.client.estop.EstopEndpoint(client=estop_client, name='my_estop', estop_timeout=9.0)
	estop_endpoint.force_simple_setup()
	estop_keep_alive = bosdyn.client.estop.EstopKeepAlive(estop_endpoint)

	lease = robot.ensure_client(bosdyn.client.lease.LeaseClient.default_service_name)

	with bosdyn.client.lease.LeaseKeepAlive(lease, must_acquire=True, return_at_exit=True):
		robot.power_on()

		command_client = robot.ensure_client(RobotCommandClient.default_service_name)

		blocking_stand(command_client, timeout_sec=10)

		time.sleep(3)

		#footprint_R_body = bosdyn.geometry.EulerZXY(yaw=0.0, roll=0.0, pitch=0.5)
		#cmd = RobotCommandBuilder.synchro_stand_command(footprint_R_body=footprint_R_body)
		#command_client.robot_command(cmd)

		#image_client = robot.ensure_client(ImageClient.default_service_name)
		threading.Thread(target=touch_sensor, daemon=True).start()
		#touch = threading.Thread(target=touch_loop, daemon=True)
		#touch.start()
		while True:
			x = input("Terminal: ")
			if x == "sit":
				sit()
			elif x == "lay" or x == "down":
				lay_down()
			elif x == "stand":
				stand_up()
			elif x == "twerk":
				twerk()
			elif x == "swing":
				swing_tail()
			elif x == "bark":
				bark()
			elif x == "fun":
				fun()
			else:
				print("Invalid command!!")

			#sources = image_client.list_image_sources()

			#front_left_cam = image_client.get_image_from_sources(['frontleft_fisheye_image'])
			#front_right_cam = image_client.get_image_from_sources(['frontright_fisheye_image'])

			#dtype = np.uint8

			#front_left_img = np.frombuffer(front_left_cam[0].shot.image.data, dtype=dtype)
			#front_left_img = cv.imdecode(front_left_img, -1)
			#front_left_img = cv.rotate(front_left_img, cv.ROTATE_90_CLOCKWISE)

			#front_right_img = np.frombuffer(front_right_cam[0].shot.image.data, dtype=dtype)
			#front_right_img = cv.imdecode(front_right_img, -1)
			#front_right_img = cv.rotate(front_right_img, cv.ROTATE_90_CLOCKWISE)
			#print(touch.join())
			#front_img = cv.hconcat([front_right_img, front_left_img])
			#cv.imshow("spot cam", detect_circles(front_img))

			#if cv.waitKey(1) & 0xFF == ord('q'): break  
def sit():
	footprint_R_body = bosdyn.geometry.EulerZXY(yaw=0.0, roll=0.0, pitch=-0.6)
	cmd = RobotCommandBuilder.synchro_stand_command(footprint_R_body=footprint_R_body)
	command_client.robot_command(cmd)

def rotate(angle):
	command_client.robot_command(command=RobotCommandBuilder.synchro_velocity_command(v_x=None, v_y=None, v_rot=angle), end_time_secs=time.time() + 0.6)
def walk(direction):
	if direction == 'forward':
		command_client.robot_command(command=RobotCommandBuilder.synchro_velocity_command(v_x=1, v_y=None, v_rot=None), end_time_secs=time.time() + 0.6)
	elif direction == 'backwards':
		command_client.robot_command(command=RobotCommandBuilder.synchro_velocity_command(v_x=-1, v_y=None, v_rot=None), end_time_secs=time.time() + 0.6)
	elif direction == 'right':
		command_client.robot_command(command=RobotCommandBuilder.synchro_velocity_command(v_x=None, v_y=-1, v_rot=None), end_time_secs=time.time() + 0.6)
	elif direction == 'left':
		command_client.robot_command(command=RobotCommandBuilder.synchro_velocity_command(v_x=None, v_y=1, v_rot=None), end_time_secs=time.time() + 0.6)
	else:
		print("Invalid move command!")
def lay_down():
	command_client.robot_command(RobotCommandBuilder.synchro_sit_command(),None)

def stand_up():
	command_client.robot_command(RobotCommandBuilder.synchro_stand_command(), None)

def bark():
	playsound("bark.mp3")

def twerk():
	for i in range(10):
		sit()
		time.sleep(0.3)
		stand_up()
		time.sleep(0.3)
def swing_tail():
	left_turn = bosdyn.geometry.EulerZXY(yaw=0.2, roll=0.0, pitch=0.0)
	right_turn = bosdyn.geometry.EulerZXY(yaw=-0.2, roll=0.0, pitch=0.0)

	left_cmd = RobotCommandBuilder.synchro_stand_command(footprint_R_body=left_turn)
	right_cmd = RobotCommandBuilder.synchro_stand_command(footprint_R_body=right_turn)
	for i in range(5):
		command_client.robot_command(left_cmd)
		time.sleep(0.3)
		command_client.robot_command(right_cmd)
		time.sleep(0.3)

def fun():
	thread = threading.Thread(target=twerk, daemon=True)
	thread.start()
	while thread.is_alive():
		bark()
def touch_sensor():
	global activated
	while True:
		touchState = GPIO.input(touchPin)
		if touchState == 1:
			activated = True
		if activated == True:
			activated = False
			if touchState == 1:
				time.sleep(0.1)
				for i in range(50):
					touchState = GPIO.input(touchPin)
					if touchState == True:
						stand_up()
						break
					elif i == 49 and touchState == False:
						sit()
					time.sleep(0.01)

		time.sleep(0.1)

if __name__ == "__main__":
	if not main(sys.argv[1:]):
		sys.exit(1)
