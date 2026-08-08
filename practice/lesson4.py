import cv2

image = cv2.imread("images/gudu pho2.jpg")

if image is None:
    print("Image not found!")
else:
    print("Shape:", image.shape)

    # Read one pixel
    pixel = image[150, 150]

    print("Pixel at (150,150):", pixel)