import time
import cv2
import os
from datetime import datetime

from src.camera.camera import Camera
from src.recognition.recognizer import FaceRecognizer
from src.utils.helpers import compare_embeddings
from src.liveness.liveness import LivenessDetector
from src.logger.logger import attendance_logger
from src.database.employee import get_all_embeddings
from src.database.attendance_log import mark_attendance
from src.database.unknown import save_unknown

from src.config import SIMILARITY_THRESHOLD, CAPTURE_DELAY
from src.config import (
    SIMILARITY_THRESHOLD,
    CAPTURE_DELAY,
    UNKNOWN_IMAGE_DIR,
    LIVENESS_THRESHOLD,
)


def auto_verify_employee():
    # -------------------------
    # Load Employee
    # -------------------------
    employees = get_all_embeddings()

    if not employees:
        return {
            "success": False,
            "message": "No Employees Registered"
    }

    camera = Camera()
    recognizer = FaceRecognizer()
    liveness = LivenessDetector()

    stable_start = None

    try:
        while True:

            frame = camera.read()

            if frame is None:
                continue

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

                cv2.imshow("Attendance Verification", frame)

                if cv2.waitKey(1) == 27:
                    attendance_logger.warning(
                        f"Employee={employee_id} | Verification Cancelled"
                    )
                    return {
                        "success": False,
                        "message": "Verification Cancelled"
                    }

                continue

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

                cv2.imshow("Attendance Verification", frame)

                if cv2.waitKey(1) == 27:
                    attendance_logger.warning(
                        f"Employee={employee_id} | Verification Cancelled"
                    )
                    return {
                        "success": False,
                        "message": "Verification Cancelled"
                    }

                continue

            # -------------------------
            # Single Face
            # -------------------------
            x1, y1, x2, y2 = map(int, face.bbox)

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2,
            )

            h, w = frame.shape[:2]

            x1 = max(0, x1)
            y1 = max(0, y1)
            x2 = min(w, x2)
            y2 = min(h, y2)

            face_crop = frame[y1:y2, x1:x2]

            if face_crop.size == 0:
                stable_start = None
                continue

            # -------------------------
            # Liveness Detection
            # -------------------------
            liveness_result = liveness.verify(face_crop)

            if (not liveness_result["is_real"]or liveness_result["real_score"] < LIVENESS_THRESHOLD):

                stable_start = None

                attendance_logger.warning(
                    f"Employee={employee_id} | Fake Face Detected"
                )

                cv2.putText(
                    frame,
                    "Fake Face Detected",
                    (20, 80),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 0, 255),
                    2,
                )

                cv2.imshow("Attendance Verification", frame)

                if cv2.waitKey(1) == 27:
                    return {
                        "success": False,
                        "message": "Verification Cancelled"
                    }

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
                f"Verifying in {countdown}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255, 255, 0),
                2,
            )

            cv2.imshow("Attendance Verification", frame)

            if cv2.waitKey(1) == 27:
                attendance_logger.warning(
                    f"Employee={employee_id} | Verification Cancelled"
                )
                return {
                    "success": False,
                    "message": "Verification Cancelled"
                }

            # -------------------------
            # Verify Face
            # -------------------------
            if elapsed >= CAPTURE_DELAY:

                live_embedding = face.embedding.tolist()
                best_similarity = 0.0
                best_employee = None

                for employee in employees:

                    similarity = compare_embeddings(
                            employee["embedding"],
                            live_embedding
                    )

                    if similarity > best_similarity:

                        best_similarity = similarity
                        best_employee = employee   

                similarity = compare_embeddings(
                    stored_embedding,
                    live_embedding
                )

                similarity = round(similarity, 4)

                # -------------------------
                # Match Found
                # -------------------------
                if best_similarity >= SIMILARITY_THRESHOLD:

                    attendance_logger.info(
                        f"Employee={employee_id} | VERIFIED | Similarity={similarity}"
                    )

                    attendance_type = mark_attendance(
                        employee_id=employee_id,
                        similarity=similarity
                    )

                    return {
                            "success": True,
                            "employee_id": best_employee["employee_id"],
                            "name": best_employee["name"],
                            "attendance": attendance_type,
                            "similarity": round(best_similarity, 4)
                           }
                # -------------------------
                # Unknown Person
                # -------------------------
                attendance_logger.warning(
                    f"Employee={employee_id} | UNKNOWN PERSON | Similarity={similarity}"
                )

                os.makedirs("images/unknown", exist_ok=True)

                filename = (
                            f"{employee_id}_"
                            f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                )

                image_path = os.path.join(
                    "images",
                    "unknown",
                    filename
                )

                cv2.imwrite(image_path, face_crop)

                save_unknown(
                    employee_id=employee_id,
                    image_path=image_path,
                    similarity=similarity
                )
                attendance_logger.info(
                        f"Unknown visitor image saved: {image_path}"
                )

                attendance_logger.warning(
                    f"Unknown Person | Similarity={best_similarity}"
                )

                save_unknown(
                    employee_id="UNKNOWN",
                    image_path=image_path,
                    similarity=best_similarity
                )
    except Exception as e:

        attendance_logger.exception(
            f"Employee={employee_id} | Verification Error | {str(e)}"
        )

        return {
            "success": False,
            "message": str(e)
        }

    finally:

        camera.release()
        cv2.destroyAllWindows()