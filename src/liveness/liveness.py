import cv2
import numpy as np
import onnxruntime as ort

from src.config import LIVENESS_THRESHOLD


class LivenessDetector:

    def __init__(self):

        self.session = ort.InferenceSession(
            "models/anti_spoof/best_model_quantized.onnx",
            providers=["CPUExecutionProvider"]
        )

        self.input_name = self.session.get_inputs()[0].name

    def preprocess(self, face_image):

        face = cv2.cvtColor(face_image, cv2.COLOR_BGR2RGB)

        face = cv2.resize(face, (128, 128))

        face = face.astype(np.float32)

        face = face / 255.0

        face = np.transpose(face, (2, 0, 1))

        face = np.expand_dims(face, axis=0)

        return face

    def predict(self, face_image):

        image = self.preprocess(face_image)

        output = self.session.run(
            None,
            {self.input_name: image}
        )

        return output

    def verify(self, face_image):

        output = self.predict(face_image)

        logits = output[0][0]

        # Convert logits to probabilities
        exp = np.exp(logits - np.max(logits))
        probabilities = exp / np.sum(exp)

        fake_score = float(probabilities[0])
        real_score = float(probabilities[1])

        # Debug (remove these prints in production if you don't need them)
        print("=" * 40)
        print(f"Fake Probability : {fake_score:.4f}")
        print(f"Real Probability : {real_score:.4f}")
        print("=" * 40)

        # Apply configurable threshold
        is_real = real_score >= LIVENESS_THRESHOLD

        return {
            "is_real": is_real,
            "real_score": round(real_score, 4),
            "fake_score": round(fake_score, 4)
        }