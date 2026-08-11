import os
import cv2
import numpy as np
from datetime import datetime

from src.recognition.recognizer import FaceRecognizer
from src.utils.helpers import compare_embeddings
from src.liveness.liveness import LivenessDetector
from src.logger.logger import attendance_logger
from src.database.employee import get_employee
from src.database.attendance_log import mark_attendance
from src.database.unknown import save_unknown

from src.config import (
    SIMILARITY_THRESHOLD,
    UNKNOWN_IMAGE_DIR
)


def verify_employee(employee_id: str, image_bytes: bytes):

    # ======================================================
    # 1. Find Employee
    # ======================================================

    employee = get_employee(employee_id)

    if employee is None:

        attendance_logger.warning(
            f"Employee={employee_id} | Employee Not Found"
        )

        return {
            "success": False,
            "employee_id": employee_id,
            "message": "Employee Not Found"
        }

    stored_embedding = employee["embedding"]

    # ======================================================
    # 2. Validate Camera Image
    # ======================================================

    if not image_bytes:

        return {
            "success": False,
            "employee_id": employee_id,
            "message": "Camera image is required"
        }

    try:

        image_array = np.frombuffer(
            image_bytes,
            dtype=np.uint8
        )

        frame = cv2.imdecode(
            image_array,
            cv2.IMREAD_COLOR
        )

    except Exception as e:

        attendance_logger.exception(
            f"Employee={employee_id} | "
            f"Image Decode Error | {str(e)}"
        )

        return {
            "success": False,
            "employee_id": employee_id,
            "message": "Invalid camera image"
        }

    if frame is None:

        return {
            "success": False,
            "employee_id": employee_id,
            "message": "Unable to read camera image"
        }

    # ======================================================
    # 3. Initialize Recognition
    # ======================================================

    recognizer = FaceRecognizer()
    liveness = LivenessDetector()

    try:

        # ==================================================
        # 4. Detect Face
        # ==================================================

        face, status = recognizer.get_single_face(frame)

        # --------------------------------------------------
        # No Face
        # --------------------------------------------------

        if status == "NO_FACE":

            return {
                "success": False,
                "employee_id": employee_id,
                "message": "No Face Detected"
            }

        # --------------------------------------------------
        # Multiple Faces
        # --------------------------------------------------

        if status == "MULTIPLE_FACES":

            return {
                "success": False,
                "employee_id": employee_id,
                "message": "Multiple Faces Detected"
            }

        # ==================================================
        # 5. Face Bounding Box
        # ==================================================

        x1, y1, x2, y2 = map(
            int,
            face.bbox
        )

        height, width = frame.shape[:2]

        x1 = max(0, x1)
        y1 = max(0, y1)

        x2 = min(width, x2)
        y2 = min(height, y2)

        if x2 <= x1 or y2 <= y1:

            return {
                "success": False,
                "employee_id": employee_id,
                "message": "Invalid Face Region"
            }

        # ==================================================
        # 6. Crop Face
        # ==================================================

        face_crop = frame[
            y1:y2,
            x1:x2
        ]

        if face_crop.size == 0:

            return {
                "success": False,
                "employee_id": employee_id,
                "message": "Unable to crop face"
            }

        # ==================================================
        # 7. Liveness Detection
        # ==================================================

        liveness_result = liveness.verify(
            face_crop
        )

        if not liveness_result.get("is_real", False):

            attendance_logger.warning(
                f"Employee={employee_id} | "
                f"Fake Face Detected"
            )

            return {
                "success": False,
                "employee_id": employee_id,
                "message": "Fake Face Detected",
                "liveness": liveness_result
            }

        # ==================================================
        # 8. Face Embedding
        # ==================================================

        if face.embedding is None:

            return {
                "success": False,
                "employee_id": employee_id,
                "message": "Face Embedding Not Generated"
            }

        live_embedding = face.embedding.tolist()

        # ==================================================
        # 9. Compare Face
        # ==================================================

        similarity = compare_embeddings(
            stored_embedding,
            live_embedding
        )

        similarity = round(
            float(similarity),
            4
        )
        print("=" * 50)
        print(f"EMPLOYEE: {employee_id}")
        print(f"FACE SIMILARITY: {similarity}")
        print(f"THRESHOLD: {SIMILARITY_THRESHOLD}")
        print("=" * 50)

        attendance_logger.info(
            f"Employee={employee_id} | "
            f"Similarity={similarity}"
        )

        # ==================================================
        # 10. MATCH
        # ==================================================

        if similarity >= SIMILARITY_THRESHOLD:

            attendance_type = mark_attendance(
                employee_id=employee_id,
                similarity=similarity
            )

            attendance_logger.info(
                f"Employee={employee_id} | "
                f"VERIFIED | "
                f"Attendance={attendance_type} | "
                f"Similarity={similarity}"
            )

            if attendance_type == "CHECK_IN":

                message = "Attendance Marked Successfully"

            elif attendance_type == "ALREADY_PRESENT":

                message = "Employee Already Present Today"

            else:

                message = "Attendance Already Recorded"


            return {
                    "success": True,
                    "employee_id": employee_id,
                    "name": employee["name"],
                    "attendance": attendance_type,
                    "similarity": similarity,
                    "message": message
                    }

        # ==================================================
        # 11. UNKNOWN PERSON
        # ==================================================

        attendance_logger.warning(
            f"Employee={employee_id} | "
            f"FACE NOT MATCHED | "
            f"Similarity={similarity}"
        )

        os.makedirs(
            UNKNOWN_IMAGE_DIR,
            exist_ok=True
        )

        filename = (
            f"{employee_id}_"
            f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.jpg"
        )

        image_path = os.path.join(
            UNKNOWN_IMAGE_DIR,
            filename
        )

        cv2.imwrite(
            image_path,
            face_crop
        )

        save_unknown(
            employee_id=employee_id,
            image_path=image_path,
            similarity=similarity
        )

        return {
            "success": False,
            "employee_id": employee_id,
            "message": "Face Not Matched",
            "similarity": similarity
        }

    except Exception as e:

        attendance_logger.exception(
            f"Employee={employee_id} | "
            f"Verification Error | {str(e)}"
        )

        return {
            "success": False,
            "employee_id": employee_id,
            "message": "Face Verification Failed"
        }