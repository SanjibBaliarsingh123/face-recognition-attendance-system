import os
import time
import cv2

from src.camera.camera import Camera
from src.recognition.recognizer import FaceRecognizer
from src.liveness.liveness import LivenessDetector
from src.logger.logger import register_logger
from src.database.employee import (
    save_employee,
    employee_exists
)



CAPTURE_DELAY = 2


def register_employee(employee_id: str, name: str, email: str):

    camera = Camera()
    recognizer = FaceRecognizer()
    liveness = LivenessDetector()

    stable_start = None

    os.makedirs("images/registered", exist_ok=True)

    try:

        while True:

            frame = camera.read()

            face, status = recognizer.get_single_face(frame)

            # -------------------------
            # No Face
            # -------------------------

            if status == "NO_FACE":

                stable_start = None

                cv2.putText(
                    frame,
                    "No Face Detected",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 0, 255),
                    2,
                )

            # -------------------------
            # Multiple Faces
            # -------------------------

            elif status == "MULTIPLE_FACES":

                stable_start = None

                cv2.putText(
                    frame,
                    "Multiple Faces Detected",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 0, 255),
                    2,
                )

            # -------------------------
            # One Face Detected
            # -------------------------

            else:

                x1, y1, x2, y2 = map(int, face.bbox)

                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (0, 255, 0),
                    2,
                )

                # Face Crop
                face_crop = frame[y1:y2, x1:x2]

                if face_crop.size == 0:
                    stable_start = None
                    continue

                # -------------------------
                # Liveness Detection
                # -------------------------

                liveness_result = liveness.verify(face_crop)

                if not liveness_result["is_real"]:

                    stable_start = None

                    cv2.putText(
                        frame,
                        "Fake Face Detected",
                        (20, 80),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 0, 255),
                        2,
                    )

                    cv2.imshow("Employee Registration", frame)
                    cv2.waitKey(1)
                    continue

                # -------------------------
                # Stable Countdown
                # -------------------------

                if stable_start is None:
                    stable_start = time.time()

                elapsed = time.time() - stable_start

                countdown = max(0, CAPTURE_DELAY - int(elapsed))

                cv2.putText(
                    frame,
                    f"Capturing in {countdown}",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (255, 255, 0),
                    2,
                )

                # -------------------------
                # Capture
                # -------------------------

                if elapsed >= CAPTURE_DELAY:

                    image_path = f"images/registered/{employee_id}.jpg"

                    cv2.imwrite(image_path, frame)

                    embedding = face.embedding.tolist()
                    # Check duplicate employee

                    if employee_exists(employee_id):

                        register_logger.warning(
                            f"Employee={employee_id} | Already Exists"
                        )

                        return {
                                "success": False,
                                "message": "Employee already exists"
                                }

                    employee_data = {
                        "employee_id": employee_id,
                        "name": name,
                        "email": email,
                        "image_path": image_path,
                        "embedding": embedding,
                    }

                    # Save to PostgreSQL
                    save_employee(employee_data)

                    register_logger.info(
                        f"Employee={employee_id} | Name={name} | Email={email} | Registration Success"
                    )

                    return {
                        "success": True,
                        "message": "Employee Registered Successfully",
                        "employee_id": employee_id,
                        "name": name,
                        "email": email,
                    }

            cv2.imshow("Employee Registration", frame)

            key = cv2.waitKey(1)

            if key == 27:

                register_logger.warning(
                    f"Employee={employee_id} | Registration Cancelled"
                )

                return {
                    "success": False,
                    "message": "Registration Cancelled"
                }

    except Exception as e:

        register_logger.error(
            f"Employee={employee_id} | Registration Failed | Error={str(e)}"
        )

        return {
            "success": False,
            "message": str(e)
        }

    finally:

        camera.release()
        cv2.destroyAllWindows()