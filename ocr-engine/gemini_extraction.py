

import json
import os
import mimetypes
from pathlib import Path

from google import genai
from google.genai import types
from dotenv import load_dotenv

from schemas import load_prescription_schema, validate_prescription


# Load the API key from ocr-engine/.env
ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(ENV_PATH)

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from ocr-engine/.env")

client = genai.Client(api_key=API_KEY)


EXTRACTION_PROMPT = """
You are DawaAI's prescription extraction system.

Read the supplied synthetic prescription image and extract its
contents into the exact JSON structure provided by the schema.

STRICT RULES:
1. Never guess medicine names, strengths, dosage or instructions.
2. Use null for missing or unreadable values where permitted.
3. Add uncertainty_flags for unclear or ambiguous information.
4. Never infer morning/night from frequency alone.
5. Only use explicitly stated time_slots.
6. Never modify or recommend medication.
7. Set verification_status to "pending".
8. Set confidence to null unless a defensible confidence score
   is available from the extraction process.
9. Preserve the original wording in source_text.
10. Return JSON only. No Markdown or explanations.

The output must satisfy the supplied JSON schema exactly.
"""


def extract_prescription(image_path, prescription_id, ocr_text=None):

    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    mime_type, _ = mimetypes.guess_type(str(image_path))

    if mime_type not in ("image/jpeg", "image/png", "image/webp"):
        raise ValueError("Please provide a JPEG, PNG or WEBP image.")

    image_bytes = image_path.read_bytes()

    schema = load_prescription_schema()

    prompt = (
    EXTRACTION_PROMPT
    + "\nPrescription ID: "
    + prescription_id
    + "\nOCR-extracted text (may contain recognition errors):\n"
    + (ocr_text or "No OCR text available.")
    + "\nIMPORTANT: Use the supplied image as the primary source. "
    + "Cross-check OCR text against the image. Never assume OCR text "
    + "is correct. Flag unclear details instead of guessing."
    + "\nRequired JSON schema:\n"
    + json.dumps(schema)
)

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=[
            types.Part.from_text(text=prompt),
            types.Part.from_bytes(
                data=image_bytes,
                mime_type=mime_type
            )
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json"
        )
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    result = json.loads(response.text)

    # The model must not mark a prescription as medically approved.
    result["prescription_id"] = prescription_id
    result["verification_status"] = "pending"

    valid, message = validate_prescription(result)

    if not valid:
        raise ValueError(f"Schema validation failed: {message}")

    return result
