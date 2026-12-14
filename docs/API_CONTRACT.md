
# DawaAI - API Contract

Version: 1.0

## 1. Overview

This document defines the API communication between the DawaAI frontend, backend, OCR engine, visual-voice module, and reminder system.

Backend: Python + FastAPI

All API endpoints use JSON unless otherwise specified.

Base URL during local development:

http://localhost:8000

Interactive API documentation:

http://localhost:8000/docs

## 2. Common conventions

- All IDs are strings.
- Dates and timestamps use ISO 8601 format.
- Time values use 24-hour HH:MM format.
- Missing or uncertain prescription values must remain null or be explicitly flagged.
- The backend is the source of truth for prescription verification.
- No patient-facing medication plan can be generated from an unapproved prescription.

## 3. Prescription endpoints

### 3.1 Upload prescription

POST /prescriptions/upload

Purpose:
Upload a prescription image.

Request:
Content-Type: multipart/form-data

Fields:
- file: Prescription image
- patient_id: Optional patient identifier

Response:

{
  "prescription_id": "rx_001",
  "extraction_status": "pending",
  "verification_status": "pending",
  "message": "Prescription uploaded successfully."
}

### 3.2 Extract prescription information

POST /prescriptions/{prescription_id}/extract

Purpose:
Process the uploaded image using image preprocessing, OCR, and Gemini structured extraction.

Response:

{
  "prescription_id": "rx_001",
  "extraction_status": "completed",
  "verification_status": "pending",
  "medicines": []
}

The extracted medicine objects must follow shared/prescription_schema.json.

### 3.3 Retrieve prescription

GET /prescriptions/{prescription_id}

Purpose:
Retrieve the complete prescription record, including extracted information and verification status.

Response:
Prescription object following shared/prescription_schema.json.

### 3.4 Verify prescription

PUT /prescriptions/{prescription_id}/verify

Purpose:
Allow a caregiver or qualified professional to review and approve, reject, or request clarification.

Request:

{
  "verification_status": "approved",
  "reviewed_by": "caregiver_001",
  "review_notes": null,
  "medicines": []
}

The medicines field contains the reviewed medicine entries.

Allowed verification statuses:
- approved
- rejected
- needs_clarification

Response:

{
  "prescription_id": "rx_001",
  "verification_status": "approved",
  "message": "Prescription review completed."
}

The backend must validate the review and persist the changes.

## 4. Visual medication plan endpoints

### 4.1 Generate visual plan

GET /prescriptions/{prescription_id}/visual-plan?language=en

Purpose:
Generate or retrieve the patient-facing visual medication plan.

Supported languages:
- en: English
- hi: Hindi
- ta: Tamil
- mr: Marathi

Requirements:
- Prescription must be approved.
- Plan must follow shared/visual_plan_schema.json.
- Patient-facing interface must contain no written text.
- Audio scripts may be stored internally but must not appear as visible patient text.
- Unknown information must not be guessed.

Response:
Visual plan object following shared/visual_plan_schema.json.

If the prescription is not approved, return HTTP 403.

## 5. Audio endpoints

### 5.1 Generate audio instructions

POST /audio/generate

Purpose:
Generate spoken medication instructions using ElevenLabs or the configured fallback TTS engine.

Request:

{
  "prescription_id": "rx_001",
  "medicine_id": "med_001",
  "language": "ta",
  "text": "Approved spoken instruction."
}

Response:

{
  "medicine_id": "med_001",
  "language": "ta",
  "audio_url": "/audio/rx_001/med_001.mp3"
}

Audio must be generated only from reviewed and approved medication information.

## 6. Medicine identification endpoint (optional)

POST /medicines/identify

Purpose:
Match a photographed medicine package against a known medicine catalogue.

Request:
Content-Type: multipart/form-data

Fields:
- file: Medicine package image

Response:

{
  "matches": [
    {
      "catalogue_id": "catalogue_001",
      "medicine_name": "Example medicine",
      "confidence": 0.91
    }
  ]
}

Important:
- This feature is optional.
- Identification is a catalogue matching aid, not medical verification.
- It must never independently determine dosage or administration instructions.
- A package match must not override the approved prescription.

## 7. Reminder endpoints

### 7.1 Create reminders

POST /reminders

Purpose:
Create reminders for an approved medication schedule.

Request:

{
  "prescription_id": "rx_001",
  "medicine_id": "med_001",
  "time": "08:00",
  "enabled": true
}

Response:

{
  "reminder_id": "rem_001",
  "status": "created"
}

Only confirmed medication times may be used.

### 7.2 Retrieve reminders

GET /reminders/{patient_id}

Purpose:
Retrieve reminders associated with a patient.

Response:

{
  "patient_id": "patient_001",
  "reminders": []
}

### 7.3 Update reminder status

PUT /reminders/{reminder_id}/status

Purpose:
Record whether a patient has completed a medication reminder.

Request:

{
  "status": "completed"
}

Allowed statuses:
- pending
- completed
- skipped

Response:

{
  "reminder_id": "rem_001",
  "status": "completed"
}

## 8. Error handling

Use standard HTTP status codes.

- 200: Successful request
- 201: Resource created
- 400: Invalid request
- 401: Authentication required
- 403: Operation not permitted, including unapproved prescription access
- 404: Resource not found
- 422: Validation error
- 500: Internal server error

Example error response:

{
  "detail": "Prescription must be approved before generating a visual plan."
}

## 9. Integration rules

1. Frontend communicates with the backend through API endpoints.
2. OCR engine returns structured extraction data to the backend.
3. Backend validates and stores prescription information.
4. Caregiver verification must happen before plan generation.
5. Visual-voice module receives only approved prescription data.
6. Reminder module uses confirmed medication schedules.
7. All modules must follow the shared JSON schemas.
8. API keys and credentials must remain in environment variables.
9. The backend must validate permissions and approval status independently of frontend checks.

## 10. Shared references

- shared/prescription_schema.json
- shared/visual_plan_schema.json
- docs/INTEGRATION.md
