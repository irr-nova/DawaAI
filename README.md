
# DawaAI 💊
### Making medication instructions understandable without reading.

DawaAI is a healthcare assistance application designed for patients who cannot read or understand written medical prescriptions.

It converts a doctor's prescription into a simple, visual and audio-based medication plan using pictures, colours, symbols and spoken instructions in the patient's preferred language.

The goal is to help patients follow their medication instructions more independently while allowing caregivers to review and verify the information before it reaches the patient.

## The Problem

Many patients who cannot read struggle to understand handwritten or printed prescriptions.

This can lead to:
- Confusion between different medicines.
- Incorrect medication timings.
- Difficulty understanding dosage instructions.
- Dependence on caregivers for every medication.
- Missed or incorrectly followed medication schedules.

Existing written prescriptions are not always accessible to these patients.

## Our Solution

DawaAI transforms prescription information into an accessible medication plan that does not require reading.

### How it works

1. **Prescription Upload:** A caregiver uploads or photographs the doctor's prescription.
2. **Text Extraction:** OpenCV preprocessing and OCR extract information from the prescription.
3. **AI Structuring:** Gemini converts the extracted information into structured prescription data.
4. **Caregiver Verification:** A caregiver or appropriately qualified professional reviews and corrects the extracted information.
5. **Visual Plan Generation:** Approved medication instructions are converted into pictures, colours and symbols.
6. **Voice Instructions:** The patient can listen to spoken instructions in their preferred language.
7. **Reminders:** The application helps patients keep track of their medication schedule.

### Supported Languages

- English
- Hindi
- Tamil
- Marathi

### Key Features

- Prescription image upload.
- OCR-based prescription text extraction.
- AI-assisted structured information extraction.
- Caregiver verification before plan generation.
- Visual medication instructions using symbols and colours.
- Multilingual audio instructions.
- Medication reminders and completion tracking.
- Optional medicine package catalogue matching.

**Important:** The patient-facing medication plan is designed to contain no written text. Caregiver and administrative screens may contain text.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, Vite, Tailwind CSS |
| Backend | Python, FastAPI |
| Image Processing | OpenCV |
| OCR | PaddleOCR / Tesseract |
| AI Extraction | Gemini API |
| Database | Supabase PostgreSQL / SQLite for local development |
| Visual Interface | React, SVG icons |
| Text-to-Speech | ElevenLabs / Browser SpeechSynthesis |
| Model Experiment | Adaption |
| Version Control | Git, GitHub |
| Deployment | Vercel, Render |

Technologies may be adjusted during implementation depending on compatibility and available time.

## System Architecture

```text
        Prescription Image
                |
                v
          React Frontend
                |
                v
          FastAPI Backend
                |
                v
           OCR Engine
                |
                v
       Gemini Information
           Extraction
                |
                v
      Structured Prescription
                |
                v
       Caregiver Verification
                |
                v
        Backend Approval
                |
                v
       Approved Prescription
                |
          +-----+------+
          |            |
          v            v
     Visual Plan    Reminders
       Engine       Module
          |
          v
      Voice Engine
          |
          v
    Patient Interface
```

The Adaption model experiment is a supporting component. If implemented, medicine package matching will provide catalogue suggestions and will not replace prescription verification.

## Repository Structure

```text
DawaAI/
│
├── frontend/
│   └── React application
│
├── ocr-engine/
│   └── OCR and Gemini extraction
│
├── backend/
│   └── FastAPI application
│
├── visual-voice/
│   └── Visual plan and audio generation
│
├── adaption-testing/
│   └── Model experiment, reminders and testing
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

## Getting Started

The project is under development. The following setup instructions describe the planned local development environment.

### Prerequisites

Install the following:

- Python 3.10 or later
- Node.js and npm
- Git
- A code editor such as VS Code

### 1. Clone the repository

```bash
git clone https://github.com/irr-nova/DawaAI.git
cd DawaAI
```

### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The Vite development server will display the local URL in the terminal.

### 3. Backend Setup

Open another terminal:

```bash
cd backend

python -m venv venv
```

Activate the virtual environment.

Windows Git Bash:

```bash
source venv/Scripts/activate
```

Windows Command Prompt:

```bash
venv\Scripts\activate
```

Install dependencies once `requirements.txt` has been created:

```bash
pip install -r requirements.txt
```

Start the FastAPI server:

```bash
uvicorn main:app --reload
```

Open the API documentation:

http://localhost:8000/docs

### 4. Environment Variables

Create a `.env` file inside the relevant module directory when API integrations are implemented.

Example:

```env
GEMINI_API_KEY=your_gemini_api_key
ELEVENLABS_API_KEY=your_elevenlabs_api_key

DATABASE_URL=your_database_url
```

Use only the variables required by your implementation.

Never commit `.env` files or expose API keys in the repository.

## Shared Documentation

Before implementing or integrating modules, refer to:

- `shared/prescription_schema.json` - Standard prescription data format.
- `shared/visual_plan_schema.json` - Standard visual medication plan format.
- `docs/API_CONTRACT.md` - API endpoints and communication formats.
- `docs/INTEGRATION.md` - Team responsibilities and integration workflow.

All modules should follow the shared schemas and API contract.

## Safety and Reliability

DawaAI is designed as a medication instruction accessibility tool, not a medical decision-making system.

The following safeguards are important:

- AI extraction must not invent missing prescription information.
- Uncertain information must be flagged for human review.
- A prescription must be reviewed and approved before generating a patient-facing plan.
- Dosage and timing must not be inferred from incomplete information.
- Medicine package matching must not determine dosage.
- The visual and audio instructions must preserve the approved prescription information.
- Synthetic prescription data should be used during development and demonstrations.

The application does not replace a doctor's prescription or professional medical guidance.

## Team

Developed by a five-member student team from VIT Chennai for **Unscripted 2026 - HealthTech Buildathon**.

Track: 02 - Care for Patients Who Can't Read

## Project Status

Currently under development.

The project is being developed as separate modules and will be integrated into one application.

## License

To be decided.
