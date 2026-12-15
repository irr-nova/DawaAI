"""Local OCR for uploaded prescription images.

OCR is an unverified transcription aid. It never approves a prescription or
turns recognized text into medication instructions; a professional must review
the original image and enter/confirm the structured fields.
"""
from __future__ import annotations

from dataclasses import dataclass
import os
from statistics import mean


@dataclass(frozen=True)
class OCRResult:
    text: str
    confidence: float | None
    available: bool
    message: str


def extract_prescription_text(image_bytes: bytes) -> OCRResult:
    """Preprocess an image with OpenCV and run local Tesseract OCR.

    Returns a clear unavailable result if the optional local OCR runtime is not
    installed. Empty/unclear OCR output remains pending professional review.
    """
    try:
        import cv2
        import numpy as np
        import pytesseract
        from pytesseract import Output
    except ImportError:
        return OCRResult("", None, False, "Local OCR dependencies are not installed.")

    image = cv2.imdecode(np.frombuffer(image_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        return OCRResult("", None, False, "The uploaded image could not be decoded for OCR.")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    height, width = gray.shape[:2]
    if width < 1800:
        scale = 1800 / width
        gray = cv2.resize(gray, (1800, max(1, round(height * scale))), interpolation=cv2.INTER_CUBIC)
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    processed = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 11
    )

    try:
        language = os.getenv("DAWAAI_OCR_LANGUAGE", "eng")
        data = pytesseract.image_to_data(
            processed,
            lang=language,
            config="--psm 6",
            output_type=Output.DICT,
        )
    except pytesseract.TesseractNotFoundError:
        return OCRResult("", None, False, "Tesseract is not installed on this server.")
    except pytesseract.TesseractError as exc:
        return OCRResult("", None, False, f"Tesseract could not process this image: {exc}")

    lines: list[str] = []
    current_key: tuple[int, int, int] | None = None
    words: list[str] = []
    confidences: list[float] = []
    for index, raw_word in enumerate(data["text"]):
        word = raw_word.strip()
        if not word:
            continue
        key = (data["page_num"][index], data["block_num"][index], data["par_num"][index])
        if current_key is not None and key != current_key:
            lines.append(" ".join(words))
            words = []
        current_key = key
        words.append(word)
        try:
            confidence = float(data["conf"][index])
            if confidence >= 0:
                confidences.append(confidence)
        except (TypeError, ValueError):
            pass
    if words:
        lines.append(" ".join(words))

    text = "\n".join(lines).strip()
    average_confidence = round(mean(confidences) / 100, 3) if confidences else None
    if not text:
        return OCRResult("", average_confidence, True, "No readable text was detected; professional review is required.")
    if average_confidence is None or average_confidence < 0.65:
        return OCRResult(
            text,
            average_confidence,
            True,
            "OCR confidence is low or unavailable. Verify every field against the original image before approval.",
        )
    return OCRResult(
        text,
        average_confidence,
        True,
        "OCR transcription is unverified. Check every field against the original image before approval.",
    )
