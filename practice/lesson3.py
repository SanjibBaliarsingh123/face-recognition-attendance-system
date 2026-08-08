import cv2

# Read image
image = cv2.imread("images/gudu pho2.jpg")

if image is None:
    print("Image not found!")
else:
    print("Image loaded successfully!")

    # Image dimensions
    print("Shape:", image.shape)

    # Image size
    print("Total Pixels:", image.size)

    # Data type
    print("Data Type:", image.dtype)