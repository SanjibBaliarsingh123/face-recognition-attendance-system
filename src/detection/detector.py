faces = recognizer.detect(frame)

if len(faces) == 0:
    print("No face detected")

elif len(faces) > 1:
    print("Multiple faces detected")

else:
    print("Exactly one face detected")