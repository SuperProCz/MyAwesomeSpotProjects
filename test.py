import threading, time
from touch import *
print(69)
x = threading.Thread(target=touch.touch_loop, daemon=True)
x.start()

def run_me():
	print("ran")

while True:
	print(69)
	time.sleep(1)