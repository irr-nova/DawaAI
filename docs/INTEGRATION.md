# DawaAI - Integration Guide

Version: 1.2

## 1. Purpose

This document explains how the five DawaAI development modules
work independently and integrate into one application.

The objective is to allow each team member to develop and test
their module without waiting for the other modules to be completed.

## 2. Project structure

DawaAI/
│
├── frontend/
├── ocr-engine/
├── backend/
├── visual-voice/
├── adaption-testing/
│
├── shared/
│   ├── prescription_schema.json
│   ├── visual_plan_schema.json
│   └── sample_data/
│
├── docs/
│   ├── API_CONTRACT.md
│   └── INTEGRATION.md
│
└── README.md

This is the intended repository layout. Add implementation files
within the relevant module folders as work begins.

## 3. User roles

### Patient

The patient is the primary user of DawaAI.

The patient should be able to:
- upload or provide a prescription;
- select a preferred language;
- view the medication plan using pictures, colours and symbols;
- listen to spoken instructions;
- configure reminder preferences using accessible controls;
- receive reminder notifications;
- acknowledge reminders and record completion.

The patient must not need a paid caregiver to use the application.

### Trusted helper

A trusted helper may be a family member, friend or another person
chosen by the patient.

The helper is optional.

The helper may assist with:
- uploading a prescription;
- setting up the application;
- selecting a language;
- configuring notification preferences;
- helping the patient use the application;
- recording completion if the patient requests assistance.

A trusted helper cannot approve medication information solely
because they are helping the patient.

### Healthcare professional

A doctor or pharmacist may verify the extracted prescription
information within their professional scope.

Responsibilities include:
- checking extracted medicine names and strengths;
- checking dosage, frequency and duration;
- confirming or clarifying medication periods;
- resolving uncertain or incorrectly extracted information;
- approving, rejecting or requesting clarification.

Only an authenticated and authorized professional may approve
the prescription in the application.

For a real deployment, professional verification should ideally
be integrated into the prescription issuance or dispensing workflow.

For the hackathon prototype, use synthetic prescriptions and
clearly identified professional-review test data. Do not present
a simulated reviewer as a real healthcare professional.

## 4. Team responsibilities

### Member 1 - Frontend

Folder: frontend/

Responsibilities:
- Build the React + Vite application.
- Create prescription upload interface.
- Create professional verification interface.
- Create patient-facing visual medication plan.
- Create language selection interface.
- Create accessible reminder configuration interface.
- Create notification permission and device registration flow.
- Create reminder acknowledgement interface.
- Connect frontend to backend APIs.

Important:
- Patient-facing medication instructions must contain zero written text.
- Internal professional screens may contain text.
- Patient controls should support audio guidance.
- Caregiver/helper access is optional.
- Do not assume every patient has a helper.
- Do not display a reminder as successfully enabled if notification
  permission or device registration has failed.

### Member 2 - OCR and Gemini extraction

Folder: ocr-engine/

Responsibilities:
- Preprocess prescription images using OpenCV.
- Extract text using PaddleOCR or Tesseract.
- Use Gemini API to structure extracted information.
- Validate structured output.
- Return prescription data following the shared prescription schema.

Suggested files:

ocr-engine/
├── main.py
├── preprocessing.py
├── ocr.py
├── gemini_extraction.py
├── schemas.py
└── requirements.txt

Important:
- Gemini must not guess missing dosage, frequency or timing.
- Uncertain values must be flagged for professional review.
- time_slots represent broad medication periods, not exact clock times.
- OCR or Gemini output is not professional verification.

### Member 3 - Backend and database

Folder: backend/

Responsibilities:
- Build the main FastAPI backend.
- Store prescription records.
- Coordinate OCR and extraction.
- Handle professional verification and authorization.
- Enforce prescription approval before plan generation and reminder creation.
- Integrate visual-voice and reminder modules.
- Expose endpoints defined in API_CONTRACT.md.
- Persist reminder configurations and individual occurrences.
- Manage notification device registrations.
- Coordinate notification scheduling and delivery.
- Record reminder status changes.

Suggested files:

backend/
├── main.py
├── routes/
├── services/
├── models/
├── database.py
├── schemas.py
└── requirements.txt

Important:
- Backend must independently check verification status and permissions.
- A frontend-only approval restriction is insufficient.
- A trusted helper must not be granted professional approval permissions.
- Notification delivery must be handled through a supported provider
  or device/browser notification mechanism.

### Member 4 - Visual plan and voice

Folder: visual-voice/

Responsibilities:
- Create a library of visual symbols and icons.
- Map approved medication information to visual instructions.
- Represent dosage using appropriate visual quantities.
- Represent confirmed medication periods.
- Represent food instructions.
- Generate spoken instructions in the selected language.
- Connect generated audio to the visual plan.
- Provide audio that can be accessed from reminder notifications.

Supported languages:
- English
- Hindi
- Tamil
- Marathi

Important:
- Do not infer timings from frequency alone.
- Do not convert unclear dosage instructions into assumed quantities.
- Use generic medicine illustrations unless the medicine image is verified.
- Internal audio scripts must never be displayed as patient-facing text.
- Do not turn a patient-selected notification time into a prescribed time.
- Spoken instructions must only use professionally approved information.

### Member 5 - Adaption, reminders and testing

Folder: adaption-testing/

Responsibilities:
- Explore the Adaption platform.
- Develop a suitable model experiment, subject to available capabilities.
- Evaluate medicine package image classification or catalogue matching
  if supported.
- Develop reminder scheduling/business logic.
- Develop recurring reminder occurrence handling.
- Coordinate reminder integration with Member 3.
- Prepare test cases for the complete application.
- Help with final integration and demo preparation.

Development approach:
- Begin with mock professionally approved prescriptions.
- Build reminder logic using reviewed medication periods.
- Treat patient-selected notification times as reminder preferences.
- Keep the Adaption experiment separate from prescription approval.
- Test with synthetic prescription and reminder data.

Important:
- Medicine package recognition must not determine dosage or replace
  professional verification.
- Reminder creation requires an approved prescription and a reviewed
  medicine/slot combination.
- A reminder occurrence must have its own status.
- Completing one occurrence must not complete future occurrences.
- Do not generate missed-dose or extra-dose medical advice.

## 5. End-to-end application workflow

1. Patient or trusted helper uploads a doctor's prescription.
2. OCR engine extracts text from the prescription.
3. Gemini structures the extracted information.
4. Backend stores the extracted prescription as pending verification.
5. An authorized healthcare professional checks the extracted information.
6. Professional approves, rejects or requests clarification.
7. Only an approved prescription can generate the patient plan.
8. Visual-voice generates the text-free visual plan and spoken instructions.
9. Patient selects a language and configures preferred reminder times.
10. Backend validates reminder configuration and schedules occurrences.
11. The notification system sends alerts to registered devices.
12. Patient listens to the instructions and acknowledges the reminder.
13. Backend records completion or skipped status for that occurrence.

A trusted helper may assist with steps 1, 9 and 12, but is not
required for the patient to use DawaAI.

## 6. Reminder and notification integration

### Reminder logic

Member 5 develops the reminder business logic independently
using mock approved prescription data.

Member 3 integrates the logic into the main FastAPI application.

A reminder must be linked to:
- prescription_id;
- medicine_id;
- reviewed medication slot;
- patient-selected notification time;
- timezone;
- enabled status.

The medication slot and notification time must remain separate fields.

### Notification delivery

Member 3 coordinates notification delivery and backend scheduling.

Member 1 handles:
- requesting notification permission;
- registering the device/browser;
- showing notification status;
- allowing the patient to configure preferences;
- providing accessible acknowledgement controls.

Member 4 supplies spoken instructions or audio references
for the notification experience.

The implementation must account for:
- notification permission;
- supported browser/device capabilities;
- device registration;
- background delivery;
- timezone handling;
- disabled reminders;
- failed or unavailable notification delivery.

A normal browser page cannot be assumed to deliver scheduled
notifications while closed. Use a supported push-notification
implementation, such as a service worker and push provider,
where the target platform supports it.

For the hackathon prototype, the team may demonstrate the
notification flow using the available platform. Clearly distinguish
a working background push notification from a foreground-only
demo notification.

### Reminder status

Each scheduled occurrence has an independent status:
- pending
- completed
- skipped

The backend stores the status and who recorded it.

Do not use one permanent status for a recurring reminder.

## 7. Git collaboration

Each member should work on a separate feature branch.

Suggested branches:
- feature/frontend
- feature/ocr-gemini
- feature/backend
- feature/visual-voice
- feature/adaption-testing

Workflow:

1. Pull the latest main branch.
2. Create or switch to your feature branch.
3. Implement and test your module.
4. Commit changes with a meaningful message.
5. Push your branch to GitHub.
6. Create a pull request into main.
7. Review and test changes before merging.

Do not work directly on main.

Do not commit:
- API keys
- passwords
- .env files
- real patient information
- unnecessary generated files

Use .gitignore to exclude sensitive and unnecessary files.

## 8. Integration sequence

### Phase 1 - Independent development

Each member develops their assigned module using mock data
and shared schemas.

### Phase 2 - Backend and OCR integration

Connect prescription upload, OCR extraction, Gemini structuring
and backend storage.

### Phase 3 - Professional verification

Connect the professional verification interface to the backend.

Test that:
- only authorized professionals can approve prescriptions;
- patients and ordinary helpers cannot approve prescriptions;
- rejected and unverified prescriptions cannot generate a plan;
- unclear information is sent for clarification.

### Phase 4 - Visual and voice integration

Connect approved prescription data to visual-voice.

Test supported languages and ensure the patient-facing plan
contains no written text.

### Phase 5 - Reminder integration

Member 5 hands the tested reminder service/interface to Member 3.

Member 3 integrates it into the main FastAPI application.

Connect the frontend reminder configuration and acknowledgement
interfaces to the API.

Test reminder scheduling, recurrence, device registration,
notification delivery and occurrence status updates.

### Phase 6 - Final testing

Run the complete workflow from prescription upload to
patient-facing medication plan and reminder notifications.

## 9. Testing checklist

### OCR and extraction
- [ ] Prescription image uploads successfully.
- [ ] Text extraction works on sample prescriptions.
- [ ] Structured output follows the shared schema.
- [ ] Missing or uncertain values are flagged.
- [ ] Incorrect extraction can be corrected during professional review.
- [ ] OCR/Gemini output is never treated as approval.

### Professional verification
- [ ] Authorized professional can review extracted information.
- [ ] Reviewer identity and role are recorded.
- [ ] Ordinary helpers cannot approve prescriptions.
- [ ] Patients cannot approve their own extracted prescriptions.
- [ ] Rejected prescriptions cannot generate plans or reminders.
- [ ] Unverified prescriptions cannot generate plans or reminders.
- [ ] Reviewed medication periods are preserved correctly.

### Visual and voice
- [ ] Visual plan follows the approved prescription.
- [ ] Dosage is represented correctly or safely left unspecified.
- [ ] Only confirmed medication periods are displayed.
- [ ] Food instructions are represented correctly.
- [ ] Audio plays in the selected language.
- [ ] Patient-facing plan contains no written text.
- [ ] No exact medication time is invented from a broad period.

### Reminders and notifications
- [ ] Reminder creation requires an approved prescription.
- [ ] Reminder medicine belongs to that prescription.
- [ ] Reminder slot exists in reviewed time_slots.
- [ ] Notification time is stored separately from medication slot.
- [ ] Patient can configure reminder preferences independently.
- [ ] Trusted helper access is optional.
- [ ] Device registration works.
- [ ] Notification permission denial is handled.
- [ ] Notifications can be delivered through the supported platform.
- [ ] Disabled reminders are not scheduled.
- [ ] Recurrence respects the approved schedule and duration.
- [ ] Each occurrence has an independent status.
- [ ] Completion and skipped status updates persist.
- [ ] Failed notification delivery is not reported as successful.
- [ ] No missed-dose or extra-dose medical advice is generated.

### Complete application
- [ ] All modules communicate correctly.
- [ ] Invalid or incomplete data is handled safely.
- [ ] No API keys are exposed.
- [ ] The complete workflow works using synthetic data.

## 10. Final integration objective

DawaAI should convert a doctor's prescription into a medication
plan that a patient who cannot read can follow independently
using pictures, colours, sounds and spoken instructions in
their selected language.

An authorized healthcare professional verifies the extracted
medication information before the plan is activated.

Patients can configure accessible medication reminders and
receive recurring notifications without needing a paid caregiver.

Trusted helpers may assist when the patient wants or needs help,
but they are not a mandatory part of the workflow.

The patient-facing medication plan must communicate instructions
without written text.