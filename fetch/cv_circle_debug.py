import cv2 as cv

image = cv.imread("network_compute_server_output.jpg")
#image = cv.circle(image, ((193, 423)), radius=3, color=(0,0,255), thickness=-1)

cv.imshow("Fck", image)
cv.waitKey(0)