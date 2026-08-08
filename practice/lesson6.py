import cv2

# Open webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Error: Could not open webcam.")
    exit()

print("Camera opened...")

# Read one frame
success, frame = camera.read()

if success:
    # Save the image
    cv2.imwrite("images/captured_photo.jpg", frame)
    print("Photo captured successfully!")

    # Show the photo for 2 seconds
    cv2.imshow("Captured Photo", frame)
    cv2.waitKey(2000)

else:
    print("Failed to capture photo.")

# Release webcam
camera.release()

# Close all windows
cv2.destroyAllWindows()