import cv2 as cv
import numpy as np

videoCapture = cv.VideoCapture(0)
ball_img = cv.imread('ball.jpg', 0)
ball_img = cv.resize(ball_img, (int(ball_img.shape[0] * 0.1), int(ball_img.shape[1] * 0.1)))
ret, frame = videoCapture.read()
frame = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
frame = cv.GaussianBlur(frame, (7,7), cv.BORDER_DEFAULT)
outlines = cv.Canny(frame, 10, 40)

cv.imshow('gg', outlines)
cv.waitKey()

