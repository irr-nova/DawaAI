
import cv2


def preprocess_prescription(image_path):
    # Load the prescription image
    image = cv2.imread(image_path)

    if image is None:
        raise ValueError("Could not load prescription image.")

    # Convert image to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Reduce noise
    denoised = cv2.GaussianBlur(gray, (3, 3), 0)

    # Improve contrast
    enhanced = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8)
    ).apply(denoised)

    return enhanced
