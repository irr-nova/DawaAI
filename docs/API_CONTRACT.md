# DawaAI - API Contract

Version: 1.1

## 1. Purpose

This document defines the API interfaces used by the DawaAI modules. The backend is the source of truth for prescription records, verification status and reminder records.

Base URL during local development: `http://localhost:8000`

FastAPI interactive documentation: `http://localhost:8000/docs`

All IDs are strings. Dates and timestamps use ISO 8601. Language codes are `en`, `hi`, `ta` and `mr`.

## 2. Common rules

1. The backend is the source of truth for prescription verification.
2. No patient-facing medication plan or active reminder may be generated from an unapproved prescription.
3. Missing or uncertain prescription values must remain `null` or be explicitly flagged. Do not guess.
4. Medication periods use the shared values `morning`, `afternoon`, `evening`, `night` and `other`.
5. A medication period is not an exact clock time. Do not convert it into an assumed `HH:MM` value.
6. Exact clock times may be stored or displayed only if explicitly prescribed or confirmed during review. Exact clock times are not required by the v1 reminder API.
7. All modules must follow the shared JSON schemas in `shared/`.
8. The backend must validate approval and permissions independently of frontend behaviour.

## 3. Prescription endpoints

### 3.1 Upload prescription

`POST /prescriptions/upload`

Content type: `multipart/form-data`

Request:
- `file`: prescription image
- `patient_id`: optional patient identifier

Response:
```json
{
  "prescription_id": "rx_001",
  "extraction_status": "pending",
  "verification_status": "pending"
}
```

### 3.2 Extract prescription

`POST /prescriptions/{prescription_id}/extract`

Runs OCR and Gemini-assisted structuring. The returned medicine records must follow `shared/prescription_schema.json`.

Unclear or missing medicine details must not be guessed. They must remain unavailable or be flagged for review.

### 3.3 Retrieve prescription

`GET /prescriptions/{prescription_id}`

Returns the prescription record following `shared/prescription_schema.json`.

### 3.4 Verify prescription

`PUT /prescriptions/{prescription_id}/verify`

Caregiver/professional verification request. The backend validates and persists the review.

Request fields:
- `verification_status`: `approved`, `rejected` or `needs_clarification`
- `reviewed_by`
- `review_notes`
- reviewed medicine information, including any corrections and confirmed broad `time_slots`

A broad time slot such as `morning` or `night` is sufficient for the v1 visual plan and reminder workflow. Do not require a precise clock time. Do not invent one.

Only a caregiver or qualified professional with the required permission may approve a prescription.

### 3.5 Generate visual medication plan

`GET /prescriptions/{prescription_id}/visual-plan?language=en`

Supported languages: `en`, `hi`, `ta`, `mr`.

Requirements:
- Prescription must be approved.
- Response must follow `shared/visual_plan_schema.json`.
- Patient-facing plan must contain no written text.
- Audio scripts may be stored internally but must never be displayed as patient-facing text.
- Unknown information must not be guessed.

Returns `403` if the prescription is not approved.

## 4. Audio endpoint

### 4.1 Generate audio

`POST /audio/generate`

Generates spoken instructions only from reviewed and approved information.

Request:
```json
{
  "prescription_id": "rx_001",
  "medicine_id": "med_001",
  "language": "en",
  "text": "Internal spoken instruction generated from approved information."
}
```

Response:
```json
{
  "audio_url": "https://example.invalid/audio/rx_001_med_001_en.mp3"
}
```

The example URL is illustrative. The actual audio provider/storage URL is returned by the implementation. The script must not contain unverified dosage or timing assumptions.

## 5. Optional medicine identification endpoint

### 5.1 Identify medicine package

`POST /medicines/identify`

Accepts a medicine package image and may return catalogue matching suggestions.

This endpoint is optional. Its output:
- is only a catalogue matching suggestion;
- must not determine dosage, frequency or timing;
- must not override the caregiver/professional-approved prescription;
- must not be treated as verification of loose tablets.

## 6. Reminder endpoints

The v1 reminder module is slot-based. It associates a reminder with a broad medication period (for example, morning or night), not an exact clock time.

The v1 scope provides in-app reminder entries that can be viewed and marked by the patient/caregiver. It does not promise push notifications, alarms at a particular clock time, automatic recurrence, missed-dose recommendations or timezone scheduling. Those can be specified in a later version if the team chooses to implement them.

### 6.1 Create reminder

`POST /reminders`

Creates a reminder for a medicine in an approved prescription.

Request:
```json
{
  "prescription_id": "rx_001",
  "medicine_id": "med_001",
  "slot": "morning",
  "enabled": true
}
```

Rules:
- The prescription must exist and have `verification_status: "approved"`.
- The `medicine_id` must belong to that prescription.
- The requested `slot` must be present in that medicine's reviewed `time_slots`.
- `slot` must be one of `morning`, `afternoon`, `evening`, `night` or `other`.
- Do not create a reminder from `frequency` alone.
- Do not convert the slot to a guessed clock time.
- The backend must enforce these rules.

Response (`201 Created`):
```json
{
  "reminder_id": "rem_001",
  "prescription_id": "rx_001",
  "medicine_id": "med_001",
  "slot": "morning",
  "enabled": true,
  "status": "pending"
}
```

### 6.2 Retrieve reminders for a patient

`GET /reminders/{patient_id}`

Returns reminder records associated with the patient.

Response:
```json
{
  "patient_id": "patient_001",
  "reminders": [
    {
      "reminder_id": "rem_001",
      "prescription_id": "rx_001",
      "medicine_id": "med_001",
      "slot": "morning",
      "enabled": true,
      "status": "pending"
    }
  ]
}
```

The `slot` is a broad period, not a clock time. Disabled reminders may be returned with `enabled: false`; clients must not present them as active reminders.

### 6.3 Update reminder status

`PUT /reminders/{reminder_id}/status`

Request:
```json
{
  "status": "completed"
}
```

Allowed statuses:
- `pending`
- `completed`
- `skipped`

Response:
```json
{
  "reminder_id": "rem_001",
  "status": "completed"
}
```

This endpoint records the current status of the reminder record. The v1 contract does not define a dose history, automatic status reset, recurrence or missed-dose handling. Do not infer that a completed status applies to future occurrences.

## 7. Error handling

Use standard HTTP status codes:

| Code | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 400 | Invalid request or business-rule violation |
| 401 | Authentication required |
| 403 | Operation not permitted, including access to an unapproved prescription |
| 404 | Resource not found |
| 422 | Request validation error |
| 500 | Internal server error |

Example:
```json
{
  "detail": "Prescription must be approved before creating a reminder."
}
```

Recommended reminder validation:
- `400` or `403` when the prescription is not approved or the medicine/slot is not eligible, according to the backend's consistent error policy.
- `404` when the prescription, medicine or reminder does not exist.
- `422` when the request body has an invalid field or slot value.

The backend team should use one consistent status-code policy for these cases and document it in the implementation.

## 8. Integration rules

1. Frontend communicates with the backend through the endpoints in this document.
2. OCR returns structured extraction data to the backend.
3. Backend validates and stores prescriptions.
4. Caregiver/professional verification is required before generating a patient plan or creating reminders.
5. Visual-voice receives only approved prescription data.
6. Reminder logic uses reviewed broad `time_slots` and never invents exact clock times.
7. All modules follow the shared JSON schemas.
8. API keys must be stored in environment variables.
9. Backend independently validates permissions and approval; frontend checks alone are insufficient.
10. Member 5 owns reminder business logic and its tests; Member 3 owns the main FastAPI application, API routing, persistence and backend-level authorization. They must agree on the service interface before integration.

## 9. Versioning and change control

This is the v1.1 contract. Shared API fields and behaviour must not be changed independently by individual modules. Proposed changes must be discussed by the team and reflected in the API contract and relevant schemas before implementation.
