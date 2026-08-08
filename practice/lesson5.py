import cv2

# Read image
image = cv2.imread("images/gudu pho2.jpg")

if image is None:
    print("Image not found!")
    exit()

# Draw rectangle
cv2.rectangle(
    image,
    (70, 40),        # Top-left corner
    (240, 280),      # Bottom-right corner
    (0, 255, 0),     # Green color (BGR)
    3                # Thickness
)
cv2.putText(
    image,
    "Sanjib",
    (70,30),
    cv2.FONT_HERSHEY_SIMPLEX,
    1,
    (0,0,255),
    2
)

cv2.imshow("Rectangle", image)

cv2.waitKey(0)

cv2.destroyAllWindows()