import cv2

from camera.camera import Camera
from recognition.recognizer import FaceRecognizer

camera = Camera()
recognizer = FaceRecognizer()

print("Starting face detection...")

while True:
    frame = camera.read()

    faces = recognizer.detect(frame)

    for face in faces:
        x1, y1, x2, y2 = map(int, face.bbox)

        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            (0, 255, 0),
            2
        )

    cv2.imshow("InsightFace Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()