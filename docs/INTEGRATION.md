
# DawaAI - Integration Guide

Version: 1.0

## 1. Purpose

This document explains how the five development modules of DawaAI will work independently and integrate into one application.

The objective is to allow each team member to develop and test their module without waiting for the other modules to be completed.

## 2. Project structure

The repository follows this structure:

```text
DawaAI/
│
├── frontend/
│
├── ocr-engine/
│
├── backend/
│
├── visual-voice/
│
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
```

Each module must keep its implementation files inside its assigned folder.

Shared schemas and sample data must not be independently redefined by individual modules.

## 3. Team responsibilities

### Member 1 - Frontend

Folder: frontend/

Responsibilities:
- Build the React + Vite application.
- Create the prescription upload interface.
- Create the caregiver verification screen.
- Create the patient-facing visual medication plan.
- Create the language selection interface.
- Create the reminders interface.
- Connect the frontend to backend APIs.

Development approach:
- Begin with mock JSON data.
- Use the shared schemas to structure data.
- Replace mock data with API responses during integration.

Important:
The patient-facing medication plan must contain zero written text. Internal caregiver screens may contain text.

### Member 2 - OCR and Gemini extraction

Folder: ocr-engine/

Responsibilities:
- Preprocess prescription images using OpenCV.
- Extract text using PaddleOCR or Tesseract.
- Use Gemini API to structure the extracted information.
- Validate the structured output.
- Return prescription data in the shared prescription schema format.

Suggested files:

```text
ocr-engine/
├── main.py
├── preprocessing.py
├── ocr.py
├── gemini_extraction.py
├── schemas.py
└── requirements.txt
```

Development approach:
- Start with sample prescription images.
- Test OCR independently.
- Test Gemini extraction independently.
- Return structured JSON to the backend.

Important:
Gemini must not guess missing dosage, frequency, or timing information. Uncertain values must be flagged for review.

### Member 3 - Backend and database

Folder: backend/

Responsibilities:
- Build the FastAPI backend.
- Store prescription records.
- Coordinate the OCR and extraction process.
- Handle caregiver verification.
- Enforce prescription approval before plan generation.
- Connect the visual-voice and reminder modules.
- Expose API endpoints defined in API_CONTRACT.md.

Suggested files:

```text
backend/
├── main.py
├── routes/
├── services/
├── models/
├── database.py
├── schemas.py
└── requirements.txt
```

Development approach:
- Start with dummy prescription JSON.
- Implement the API endpoints.
- Test endpoints using Swagger UI at /docs.
- Integrate the OCR engine and other modules.

Important:
The backend must independently check verification status. Frontend restrictions alone are not sufficient.

### Member 4 - Visual plan and voice

Folder: visual-voice/

Responsibilities:
- Create a library of visual symbols and icons.
- Map approved medication information to visual instructions.
- Represent dosage using appropriate visual quantities.
- Represent confirmed medication timings.
- Represent food instructions.
- Generate spoken instructions in the selected language.
- Connect generated audio to the visual plan.

Supported languages:
- English
- Hindi
- Tamil
- Marathi

Development approach:
- Begin with sample approved prescription JSON.
- Generate a visual plan independently.
- Test audio generation independently.
- Return data following visual_plan_schema.json.

Important:
- Do not infer timings from frequency alone.
- Do not convert unclear dosage instructions into assumed quantities.
- Use generic medicine illustrations unless the medicine image is verified.
- Internal audio scripts must never be displayed as patient-facing text.

### Member 5 - Adaption, reminders and testing

Folder: adaption-testing/

Responsibilities:
- Explore the Adaption platform.
- Develop a suitable model experiment, subject to available model capabilities.
- Evaluate medicine package image classification or catalogue matching if supported.
- Develop the reminder module.
- Prepare test cases for the complete application.
- Help with final integration and demo preparation.

Development approach:
- Begin with a small, labelled sample dataset if using image classification.
- Keep the model experiment separate from prescription extraction.
- Build reminders using mock approved schedules.
- Test the application using synthetic prescription data.

Important:
Medicine package recognition must not determine dosage or replace prescription verification.

## 4. Module communication

The intended workflow is:

```text
Prescription Image
        |
        v
     Frontend
        |
        v
     Backend
        |
        v
    OCR Engine
        |
        v
 Structured Prescription JSON
        |
        v
 Caregiver Verification
        |
        v
 Backend Approval Check
        |
        v
   Approved Prescription
        |
        +--------------------+
        |                    |
        v                    v
 Visual-Voice Module    Reminder Module
        |                    |
        v                    v
 Visual Medication     Patient Reminders
       Plan
        |
        v
 Patient Interface
```

The Adaption experiment is a separate supporting component. If package recognition is implemented, its output must be treated as a catalogue matching suggestion and must not override approved prescription data.

## 5. Shared data rules

All members must use:

- shared/prescription_schema.json
- shared/visual_plan_schema.json

Rules:

1. Do not independently rename shared fields.
2. Do not change field types without informing the team.
3. Use null for unavailable values where permitted by the schema.
4. Preserve uncertainty flags.
5. Use the same medicine_id to link a medicine across modules.
6. Keep sample data synthetic.
7. Update the shared schema only after team agreement.

### Important dosage mapping rule

The prescription schema stores dosage as a string, while the visual plan schema represents dosage using a numeric quantity and optional unit.

The visual-voice module must only convert a dosage into a numeric quantity when the meaning is unambiguous and has been reviewed.

If it cannot be safely converted, it must not invent a quantity. The team should preserve the approved instruction and use an appropriate generic visual or request clarification.

## 6. Git and collaboration workflow

Each member should work on an individual feature branch.

Suggested branch names:

- feature/frontend
- feature/ocr-gemini
- feature/backend
- feature/visual-voice
- feature/adaption-testing

### Basic workflow

1. Pull the latest changes from main.
2. Switch to your assigned feature branch.
3. Implement and test your module.
4. Commit your changes with a meaningful message.
5. Push your branch to GitHub.
6. Create a pull request into main.
7. Review and test changes before merging.

Example commands:

```bash
git checkout main
git pull origin main

git checkout -b feature/frontend

git add .
git commit -m "Add frontend screens"

git push -u origin feature/frontend
```

If the branch already exists, use:

```bash
git checkout feature/frontend
git pull origin main
```

Do not work directly on main.

Do not commit:
- API keys
- Passwords
- .env files
- Personal patient information
- Unnecessary generated files

Use a .gitignore file to exclude sensitive and unnecessary files.

## 7. Integration sequence

Integrate the project in the following order:

### Phase 1 - Independent development

Each member develops their assigned module using mock data.

### Phase 2 - Backend and OCR integration

Connect prescription upload, OCR extraction, Gemini structuring, and backend storage.

### Phase 3 - Verification integration

Connect the caregiver verification screen to the backend approval endpoint.

Test that unapproved prescriptions cannot generate a patient plan.

### Phase 4 - Visual and voice integration

Connect the approved prescription data to the visual-voice module.

Test the supported languages and ensure the patient-facing plan has no written text.

### Phase 5 - Reminder integration

Connect the reminder module to confirmed medication schedules.

### Phase 6 - Final testing

Run the complete workflow from prescription upload to patient-facing medication plan.

## 8. Testing checklist

### OCR and extraction
- [ ] Prescription image uploads successfully.
- [ ] Text extraction works on sample prescriptions.
- [ ] Structured output follows the shared schema.
- [ ] Missing or uncertain values are flagged.
- [ ] Incorrect extraction can be corrected during review.

### Verification
- [ ] Caregiver can review extracted information.
- [ ] Approved prescriptions are stored correctly.
- [ ] Rejected prescriptions cannot generate a patient plan.
- [ ] Unreviewed prescriptions cannot generate a patient plan.

### Visual and voice
- [ ] Visual plan follows the approved prescription.
- [ ] Dosage is represented correctly.
- [ ] Only confirmed timings are displayed.
- [ ] Food instructions are represented correctly.
- [ ] Audio plays in the selected language.
- [ ] Patient-facing plan contains no written text.

### Reminders
- [ ] Reminders use confirmed medication schedules.
- [ ] Patient can mark a reminder as completed.
- [ ] Reminder status updates correctly.

### Complete application
- [ ] All modules communicate correctly.
- [ ] Invalid or incomplete data is handled safely.
- [ ] No API keys are exposed.
- [ ] The complete workflow works using synthetic sample data.

## 9. Final integration objective

The final application should allow a caregiver to upload a prescription, review and approve the extracted medication information, and generate a visual and spoken medication plan in the patient's selected language.

The patient-facing interface must communicate medication instructions through pictures, colours, symbols, and audio without relying on written text.
```
