import cv2

# Read the image
image = cv2.imread("images/gudu pho2.jpg")

# Check if the image was loaded
if image is None:
    print("Error: Image not found!")
else:
    print("Image loaded successfully!")

    # Display the image
    cv2.imshow("My First Image", image)

    # Wait until a key is pressed
    cv2.waitKey(500000)

    # Close the window
    cv2.destroyAllWindows()