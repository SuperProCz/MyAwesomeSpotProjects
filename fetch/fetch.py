import cv2
import numpy as np

import bosdyn.client
import bosdyn.client.util
from bosdyn.client.image import ImageClient

sdk = bosdyn.client.create_standard_sdk('image_depth_plus_visual')
robot = sdk.create_robot('192.168.80.3')
auth_client = robot.ensure_client(bosdyn.client.auth.AuthClient.default_service_name)
robot.authenticate("admin", '6k1ad7psb2a5')
image_client = robot.ensure_client(ImageClient.default_service_name)

#print(image_client.list_image_sources())
def map_values(value, firstMin, firstMax, secondMin, secondMax):
    #print(value)
    value = float(value)
    firstSpan = firstMax - firstMin
    secondSpan = secondMax - secondMin

    rescaledValue = float(value - firstMin) / float(firstSpan)

    return secondMin + (rescaledValue * secondSpan)

np.set_printoptions(threshold=np.inf)

image_responses = image_client.get_image_from_sources(["frontleft_depth_in_visual_frame", "frontleft_fisheye_image"])
cv_depth = np.frombuffer(image_responses[0].shot.image.data, dtype=np.uint16)
cv_depth = cv_depth.reshape(image_responses[0].shot.image.rows,
                            image_responses[0].shot.image.cols)
remapped_depth = np.zeros((cv_depth.shape[0], cv_depth.shape[1]))
######################################################################################################################
cv_visual = cv2.imdecode(np.frombuffer(image_responses[1].shot.image.data, dtype=np.uint8), -1)

# Convert the visual image from a single channel to RGB so we can add color
visual_rgb = cv_visual if len(cv_visual.shape) == 3 else cv2.cvtColor(
cv_visual, cv2.COLOR_GRAY2RGB)

# Map depth ranges to color

# cv2.applyColorMap() only supports 8-bit; convert from 16-bit to 8-bit and do scaling
min_val = np.min(cv_depth)
max_val = np.max(cv_depth)
depth_range = max_val - min_val
depth8 = (255.0 / depth_range * (cv_depth - min_val)).astype('uint8')
depth8_rgb = cv2.cvtColor(depth8, cv2.COLOR_GRAY2RGB)
depth_color = cv2.applyColorMap(depth8_rgb, cv2.COLORMAP_JET)

# Add the two images together.
out = cv2.addWeighted(visual_rgb, 0.5, depth_color, 0.5, 0)

if image_responses[0].source.name[0:5] == 'front':
    out = cv2.rotate(out, cv2.ROTATE_90_CLOCKWISE)

elif image_responses[0].source.name[0:5] == 'right':
    out = cv2.rotate(out, cv2.ROTATE_180)

filename = "frontleft.jpg"
cv2.imwrite(filename, out)
for row in range(cv_depth.shape[0]):
    for column in range(cv_depth.shape[1]):
        remapped_depth[row][column] = map_values(cv_depth[row][column], 0, 65536, 0, 2)

print(np.min(remapped_depth))
print(np.max(remapped_depth))
some_coords = np.unravel_index(np.argmax(remapped_depth, axis=None), remapped_depth.shape)
print(some_coords)


visual_rgb = cv2.circle(visual_rgb, ((some_coords[0], some_coords[1])), radius=5, color=(0,0,255), thickness=-1)

cv2.imshow("???", visual_rgb)
cv2.waitKey(0)
