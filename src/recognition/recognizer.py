from insightface.app import FaceAnalysis


class FaceRecognizer:
    def __init__(self):
            self.app = FaceAnalysis(name="buffalo_l")
            self.app.prepare(ctx_id=-1)
    def get_embedding(self, frame):

        face, status = self.get_single_face(frame)

        if status != "SUCCESS":
            return None, status

        return face.embedding.tolist(), "SUCCESS"

    def detect(self, frame)-> list:
        """
        Detect all faces in a frame.
        """
        return self.app.get(frame)

    def get_single_face(self, frame)-> tuple:
        """
        Return exactly one face.
        """

        faces = self.detect(frame)

        if len(faces) == 0:
            return None, "NO_FACE"

        if len(faces) > 1:
            return None, "MULTIPLE_FACES"

        return faces[0], "SUCCESS"