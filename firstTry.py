import threading
import time
def func1():
	print("Test1")

def func2():
	print("Test2")

def main():
	thread = threading.Thread(target=get_input, daemon=True).start()
	print("main")
	for i in range(100):
		print("Ncice")
		time.sleep(1)


def get_input():
	while True:
		x = input("Terminal: ")
		if x == "func1":
			func1()
		elif x == "func2":
			func2()
if __name__ == "__main__":
	main()