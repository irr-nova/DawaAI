# DawaAI - API Contract

Version: 1.2

## 1. Purpose

This document defines the API interfaces used by the five DawaAI modules.

The backend is the source of truth for prescription records, professional
verification, reminder schedules, notification delivery and completion records.

Base URL during local development: http://localhost:8000

FastAPI interactive documentation: http://localhost:8000/docs

All IDs are strings. Dates use ISO 8601. Clock times use HH:MM (24-hour).
Language codes are en, hi, ta and mr.

## 2. Common rules

1. The backend is the source of truth for prescription verification.
2. A prescription must be professionally verified before a patient-facing
   medication plan or active reminders can be generated.
3. Only an authorized healthcare professional may approve extracted
   medication information.
4. A family member, friend or other trusted helper may assist with app
   usage but cannot approve medication information solely by being a caregiver.
5. Missing or uncertain prescription values must remain null or be flagged.
   The system must never guess.
6. Medication periods use morning, afternoon, evening, night and other.
7. A medication period is not an exact clock time.
8. A patient-selected notification time is a reminder preference, not a
   prescribed medication time.
9. If medication timing is unclear or clinically important, it must be
   clarified by an appropriate healthcare professional.
10. Reminder schedules must not change the prescribed dose, frequency,
    duration or instructions.
11. The patient-facing medication plan must contain no written text.
12. The backend must validate permissions independently of frontend behaviour.

## 3. Prescription endpoints

### 3.1 Upload prescription

POST /prescriptions/upload

Content type: multipart/form-data

Request:
- file: prescription image
- patient_id: optional patient identifier

The upload may be initiated by the patient or an authorized helper.

Response:
{
  "prescription_id": "rx_001",
  "extraction_status": "pending",
  "verification_status": "pending"
}

### 3.2 Extract prescription

POST /prescriptions/{prescription_id}/extract

Runs OCR and Gemini-assisted structuring.

The returned medicine records must follow
shared/prescription_schema.json.

Unclear or missing medicine details must not be guessed.
They must remain unavailable or be flagged for professional review.

### 3.3 Retrieve prescription

GET /prescriptions/{prescription_id}

Returns the prescription record following
shared/prescription_schema.json.

### 3.4 Professionally verify prescription

PUT /prescriptions/{prescription_id}/verify

This endpoint is restricted to an authenticated and authorized
healthcare professional.

Permitted reviewer roles in this project:
- physician
- pharmacist

The reviewer must act within their professional scope.

Request:
{
  "verification_status": "approved",
  "reviewed_by": "professional_001",
  "reviewer_role": "pharmacist",
  "review_notes": "Extracted information checked against the prescription.",
  "reviewed_medicines": []
}

Allowed verification_status values:
- approved
- rejected
- needs_clarification

The reviewed_medicines field contains the corrected or confirmed
medicine information following the shared prescription schema.

Rules:
- A patient cannot approve their own extracted prescription.
- A trusted helper cannot approve a prescription solely because
  they are helping the patient.
- A reviewer must be authenticated and authorized.
- Confirmed time_slots must reflect the prescription or professional
  clarification.
- A broad period such as morning or night is sufficient when that
  is all the prescription establishes.
- Do not invent an exact clock time.
- Unresolved uncertainty must prevent approval of the affected
  medication instructions.

The backend records reviewer identity, role and review timestamp.

### 3.5 Generate visual medication plan

GET /prescriptions/{prescription_id}/visual-plan?language=en

Supported languages:
- en
- hi
- ta
- mr

Requirements:
- Prescription must be approved.
- Response must follow shared/visual_plan_schema.json.
- Patient-facing plan must contain no written text.
- Audio scripts may be stored internally but must never be displayed
  as patient-facing text.
- Unknown information must not be guessed.

Returns 403 if the prescription is not approved.

## 4. Audio endpoint

### 4.1 Generate audio

POST /audio/generate

Generates spoken instructions only from professionally reviewed
and approved information.

Request:
{
  "prescription_id": "rx_001",
  "medicine_id": "med_001",
  "language": "ta",
  "text": "Spoken instruction generated from approved information."
}

Response:
{
  "audio_url": "https://example.invalid/audio/rx_001_med_001_ta.mp3"
}

The example URL is illustrative.

The spoken script must not introduce unverified dosage,
frequency or timing assumptions.

## 5. Optional medicine identification endpoint

POST /medicines/identify

Accepts a medicine package image and may return catalogue
matching suggestions.

Its output:
- is only a catalogue matching suggestion;
- must not determine dosage, frequency or timing;
- must not override the approved prescription;
- must not be treated as verification of loose tablets.

## 6. Reminder and notification endpoints

### 6.1 Reminder model

A reminder is associated with:
- an approved prescription;
- a medicine belonging to that prescription;
- a professionally confirmed medication period;
- a patient-selected notification time;
- a timezone;
- a notification preference.

The medication period and notification time have different meanings.

For example:
- Medication period: morning
- Notification time: 08:00
- Timezone: Asia/Kolkata

08:00 is the patient's selected reminder preference. It must not
be represented as a time prescribed by the doctor unless it was
explicitly prescribed or professionally confirmed.

The patient may configure reminders independently using
accessible controls. A trusted helper may assist, but is optional.

If a timing instruction is unclear or clinically important,
the system must request professional clarification instead of
allowing an unsafe assumption.

### 6.2 Create reminder

POST /reminders

Creates a recurring reminder for a medicine in an approved prescription.

Request:
{
  "prescription_id": "rx_001",
  "medicine_id": "med_001",
  "slot": "morning",
  "notification_time": "08:00",
  "timezone": "Asia/Kolkata",
  "enabled": true
}

Rules:
- Prescription must exist and be professionally approved.
- Medicine must belong to that prescription.
- Slot must be present in the medicine's reviewed time_slots.
- Slot must be morning, afternoon, evening, night or other.
- notification_time is a patient-selected reminder preference.
- Do not infer notification_time from the medication period.
- Do not infer frequency or number of doses from a broad time slot.
- Do not create a reminder if the medication instructions are unresolved.
- The backend must validate all conditions.

Response (201 Created):
{
  "reminder_id": "rem_001",
  "prescription_id": "rx_001",
  "medicine_id": "med_001",
  "slot": "morning",
  "notification_time": "08:00",
  "timezone": "Asia/Kolkata",
  "enabled": true
}

### 6.3 Retrieve reminders for a patient

GET /reminders/{patient_id}

Returns reminder configurations associated with the patient.

Response:
{
  "patient_id": "patient_001",
  "reminders": [
    {
      "reminder_id": "rem_001",
      "prescription_id": "rx_001",
      "medicine_id": "med_001",
      "slot": "morning",
      "notification_time": "08:00",
      "timezone": "Asia/Kolkata",
      "enabled": true
    }
  ]
}

Disabled reminders may be returned but must not be scheduled.

### 6.4 Update reminder configuration

PUT /reminders/{reminder_id}

Allows the patient or an authorized helper to update reminder
preferences, subject to access permissions.

Request:
{
  "notification_time": "08:30",
  "timezone": "Asia/Kolkata",
  "enabled": true
}

Changing a reminder preference must not change the approved
prescription or its medication instructions.

### 6.5 Retrieve reminder occurrences

GET /reminders/{reminder_id}/occurrences

Returns individual scheduled reminder occurrences and their statuses.

Response:
{
  "reminder_id": "rem_001",
  "occurrences": [
    {
      "occurrence_id": "occ_001",
      "scheduled_at": "2026-12-15T08:00:00+05:30",
      "status": "pending"
    }
  ]
}

Each occurrence represents one scheduled reminder instance.
Completing one occurrence must not complete future occurrences.

### 6.6 Update occurrence status

PUT /reminders/{reminder_id}/occurrences/{occurrence_id}/status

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
  "occurrence_id": "occ_001",
  "status": "completed"
}

A patient or authorized helper may record the status.
The system must record who performed the action.

Do not interpret skipped or missed doses as permission to take
an additional dose or change medication instructions.

### 6.7 Register notification device

POST /notifications/devices

Registers a device or browser for push notifications.

Request:
{
  "patient_id": "patient_001",
  "device_token": "example_device_token",
  "platform": "web"
}

Supported platform values depend on the implementation,
for example web or android.

Response:
{
  "device_id": "device_001",
  "status": "registered"
}

The backend must associate the device with the correct patient
and protect notification tokens.

### 6.8 Remove notification device

DELETE /notifications/devices/{device_id}

Removes a device registration.

Response:
{
  "device_id": "device_001",
  "status": "removed"
}

### 6.9 Notification delivery

The backend schedules notifications using the reminder configuration.

Notifications should:
- be sent at the configured notification time;
- respect the configured timezone;
- recur only while the reminder is enabled and applicable;
- provide an audible alert where supported;
- provide an accessible spoken instruction or a way to play it;
- avoid exposing unnecessary sensitive medication information
  on a locked screen.

The notification should direct the patient to the relevant
text-free visual and audio instructions.

The system must not claim that a notification was delivered
unless the delivery provider confirms it.

If permission is denied, a device is unavailable or delivery fails,
the application must indicate that notifications may not be working.

A notification is not proof that the patient took the medicine.

### 6.10 Recurrence and duration

Reminder occurrences may recur according to the approved
medication schedule and configured reminder preferences.

The system must:
- use professionally reviewed medication frequency and duration;
- never derive a number of doses from a broad time slot alone;
- avoid scheduling beyond a known prescribed end date;
- allow reminders to be disabled;
- avoid automatically extending a medication course;
- avoid giving missed-dose or extra-dose advice.

If the prescribed duration or schedule is unclear, the reminder
must not be configured using an assumed schedule.

## 7. Error handling

Use standard HTTP status codes:

| Code | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 400 | Invalid request or business-rule violation |
| 401 | Authentication required |
| 403 | Operation not permitted |
| 404 | Resource not found |
| 422 | Request validation error |
| 500 | Internal server error |

Example:
{
  "detail": "Prescription must be professionally approved before creating a reminder."
}

The backend must consistently distinguish invalid input,
missing resources and permission failures.

## 8. Integration rules

1. Frontend communicates with the backend through these endpoints.
2. OCR returns structured extraction data to the backend.
3. Backend validates and stores prescriptions.
4. An authorized healthcare professional must verify extracted
   medication information.
5. Visual-voice receives only approved prescription data.
6. Patients may configure reminder preferences without requiring
   a caregiver.
7. Trusted helpers may assist with non-clinical app tasks but
   cannot approve prescriptions solely because they are caregivers.
8. Reminder logic uses reviewed medication periods and patient-selected
   notification preferences.
9. Notification delivery must be handled by a supported device/browser
   notification mechanism.
10. Member 5 owns reminder scheduling/business logic and its tests.
    Member 3 owns the main FastAPI application, API routing,
    persistence and backend authorization.
11. Member 1 owns reminder configuration and acknowledgement interfaces.
12. All modules must follow the shared JSON schemas.

## 9. Versioning and change control

This is the v1.2 contract.

Shared API fields and behaviour must not be changed independently
by individual modules. Proposed changes must be discussed by the
team and reflected in this document and relevant schemas.