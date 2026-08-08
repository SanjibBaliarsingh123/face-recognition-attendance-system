import cv2

from src.camera.camera import Camera
from src.recognition.recognizer import FaceRecognizer
from src.liveness.liveness import LivenessDetector

camera = Camera()
recognizer = FaceRecognizer()
liveness = LivenessDetector()

print("Show your face...")

while True:

    frame = camera.read()

    face, status = recognizer.get_single_face(frame)

    if status == "SUCCESS":

        x1, y1, x2, y2 = map(int, face.bbox)

        face_crop = frame[y1:y2, x1:x2]

        result = liveness.verify(face_crop)

        print(result)

        break

camera.release()
cv2.destroyAllWindows()