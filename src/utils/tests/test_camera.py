import cv2
from camera.camera import Camera

camera = Camera()

print("Camera started... Press 'q' to quit.")

while True:
    frame = camera.read()

    cv2.imshow("Camera Test", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()