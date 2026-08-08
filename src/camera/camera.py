import cv2


class Camera:
    def __init__(self, camera_index=0):
        self.camera = cv2.VideoCapture(camera_index)

        if not self.camera.isOpened():
            raise Exception("Could not open camera")

    def read(self):
        success, frame = self.camera.read()

        if not success:
            raise Exception("Could not read frame")

        return frame

    def release(self):
        self.camera.release()
        cv2.destroyAllWindows()

    def release(self):
        self.camera.release()
        cv2.destroyAllWindows()    