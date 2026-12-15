
import easyocr
from pathlib import Path

# Initialize the OCR reader only when needed
_reader = None


def get_reader():
    global _reader

    if _reader is None:
        print("Initializing EasyOCR (first run may download its model)...")
        _reader = easyocr.Reader(["en"], gpu=False)

    return _reader


def extract_text(image_path):
    """
    Extract text and OCR confidence from a prescription image.
    """

    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    reader = get_reader()
    results = reader.readtext(str(image_path))

    extracted_lines = []

    for bounding_box, text, confidence in results:
        extracted_lines.append({
            "text": text,
            "confidence": round(float(confidence), 3)
        })

    full_text = "\n".join(
        item["text"] for item in extracted_lines
    )

    return {
        "extracted_text": full_text,
        "ocr_results": extracted_lines
    }
