
import json
from pathlib import Path

from PIL import Image, ImageDraw
import cv2

from preprocessing import preprocess_prescription
from ocr import extract_text
from gemini_extraction import extract_prescription


def create_synthetic_prescription(path):
    """Create a fictional prescription for testing."""

    image = Image.new("RGB", (1000, 650), "white")
    draw = ImageDraw.Draw(image)

    draw.text((50, 35), "SYNTHETIC TEST PRESCRIPTION", fill="black")
    draw.text((50, 100), "Patient: Test Patient", fill="black")
    draw.text((50, 145), "Prescription ID: TEST-001", fill="black")
    draw.text((50, 220), "Rx", fill="black")
    draw.text((50, 280), "Medicine: Amoxicillin 500 mg", fill="black")
    draw.text((50, 330), "Dosage: 1 capsule", fill="black")
    draw.text((50, 380), "Frequency: Twice daily", fill="black")
    draw.text((50, 430), "Duration: 5 days", fill="black")
    draw.text((50, 480), "Instruction: After food", fill="black")
    draw.text((50, 570), "FICTIONAL DATA - NOT FOR MEDICAL USE", fill="black")

    image.save(path)


def main():

    original_image = Path("/tmp/dawaai_synthetic_prescription.png")
    processed_image = Path("/tmp/dawaai_processed_prescription.png")
    output_file = Path("/tmp/dawaai_extraction_result.json")

    print("1. Creating synthetic prescription...")
    create_synthetic_prescription(original_image)

    print("2. Preprocessing image...")
    processed = preprocess_prescription(str(original_image))
    cv2.imwrite(str(processed_image), processed)

    print("3. Running EasyOCR...")
    ocr_result = extract_text(str(processed_image))

    print("\nOCR extracted text:")
    print(ocr_result["extracted_text"])

    print("\n4. Sending image and OCR text to Gemini...")
    result = extract_prescription(
        str(processed_image),
        "TEST-001",
        ocr_text=ocr_result["extracted_text"]
    )

    print("5. Saving extracted JSON...")
    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(result, file, indent=4)

    print("\nSUCCESS! Extraction completed.")
    print("\nExtracted prescription:")
    print(json.dumps(result, indent=4))
    print(f"\nSaved result to: {output_file}")


if __name__ == "__main__":
    main()

