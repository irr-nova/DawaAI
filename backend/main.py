"""DawaAI local demonstration API. Synthetic mode is clearly identified."""
from __future__ import annotations
import json, os, re, sys, uuid
from datetime import datetime, timezone
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException, Header
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool
from backend import database
from backend.ocr_processing import extract_prescription_text
from backend.schemas import VerificationRequest, ReminderRequest, StatusRequest, AccessibilityFeedback
from backend.services.recommendation_service import recommend_presentation_mode

ROOT=Path(__file__).resolve().parents[1]
ADAPTION=ROOT/"adaption-testing"
sys.path.insert(0,str(ADAPTION))
from reminder_engine import generate_occurrences, update_occurrence_status, ReminderValidationError

app=FastAPI(title="DawaAI Demo API",version="1.0.0",description="Local demonstration. OCR is best-effort; professional sign-in and Gemini are not configured.")
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
DATA_DIR=Path(os.getenv("DAWAAI_DATA_DIR", ROOT/"backend"/"data"))
UPLOADS=Path(os.getenv("DAWAAI_UPLOAD_DIR", DATA_DIR/"uploads"))
UPLOADS.mkdir(parents=True,exist_ok=True)
app.mount("/uploads",StaticFiles(directory=UPLOADS),name="uploads")
FRONTEND_DIST=ROOT/"frontend"/"dist"
if (FRONTEND_DIST/"assets").exists():
    app.mount("/assets",StaticFiles(directory=FRONTEND_DIST/"assets"),name="frontend-assets")
database.initialize()

@app.get("/",include_in_schema=False)
def serve_frontend():
    if not (FRONTEND_DIST/"index.html").exists():
        raise HTTPException(404,"Frontend is not built. Run npm install and npm run build in frontend/.")
    return FileResponse(FRONTEND_DIST/"index.html")

def now(): return datetime.now(timezone.utc).isoformat()
def safe_prescription(record):
    result=dict(record); result.pop("image_path",None); return result

def extraction_status(ocr):
    return "completed" if ocr.text and ocr.confidence is not None and ocr.confidence >= 0.65 else "needs_review"

def require_demo_professional(value):
    if value != "true": raise HTTPException(403,"Demo verification requires X-Demo-Professional: true. This is not real professional authentication.")

@app.get("/health")
def health(): return {"status":"ok","storage":"local-sqlite-demo","ocr":"local-tesseract-best-effort","gemini":"not-configured-professional-structuring-required","professional_auth":"simulated-demo-only","push_notifications":"not-configured"}

@app.get("/prescriptions")
def prescriptions(): return [safe_prescription(r) for r in database.list_prescriptions()]

@app.post("/prescriptions/upload",status_code=201)
async def upload_prescription(file: UploadFile=File(...)):
    if file.content_type not in {"image/jpeg","image/png"}: raise HTTPException(400,"Upload a JPG or PNG image.")
    contents=await file.read()
    if not contents or len(contents)>8*1024*1024: raise HTTPException(400,"Image must be non-empty and no larger than 8 MB.")
    ext=".png" if file.content_type=="image/png" else ".jpg"
    pid="rx_"+uuid.uuid4().hex[:12]; path=UPLOADS/(pid+ext); path.write_bytes(contents)
    ocr=await run_in_threadpool(extract_prescription_text,contents)
    record={"prescription_id":pid,"patient_id":None,"prescription_image":"/uploads/"+path.name,"extracted_text":ocr.text,"extraction_status":extraction_status(ocr),"verification_status":"pending","reviewed_by":None,"reviewer_role":None,"reviewed_at":None,"review_notes":ocr.message,"medicines":[],"created_at":now(),"updated_at":now(),"image_path":str(path),"demo":True}
    database.save_prescription(record); return safe_prescription(record)

@app.post("/prescriptions/{prescription_id}/extract")
async def extract_existing_prescription(prescription_id:str):
    """Run local OCR again; the output remains pending professional review."""
    item=database.get_prescription(prescription_id)
    if not item: raise HTTPException(404,"Prescription not found")
    if item["verification_status"]=="approved": raise HTTPException(409,"Approved prescriptions cannot be re-extracted; create a new review record instead.")
    image_path=item.get("image_path")
    if not image_path or not Path(image_path).is_file(): raise HTTPException(404,"Prescription image is unavailable")
    ocr=await run_in_threadpool(extract_prescription_text,Path(image_path).read_bytes())
    item.update({"extracted_text":ocr.text,"extraction_status":extraction_status(ocr),"review_notes":ocr.message,"updated_at":now()})
    database.save_prescription(item)
    return safe_prescription(item)

@app.post("/demo/prescription",status_code=201)
def create_demo_prescription():
    pid="rx_demo_"+uuid.uuid4().hex[:8]; mid="med_demo_"+uuid.uuid4().hex[:8]
    record={"prescription_id":pid,"patient_id":None,"prescription_image":None,"extracted_text":"SYNTHETIC DEMO: sample medicine, dosage and schedule require professional review.","extraction_status":"completed","verification_status":"pending","reviewed_by":None,"reviewer_role":None,"reviewed_at":None,"review_notes":None,"medicines":[{"medicine_id":mid,"name":"Synthetic Demo Medicine","strength":None,"dosage":"1 tablet","frequency":"once daily","time_slots":["morning"],"time_instructions":None,"food_instruction":"not_specified","duration":{"value":3,"unit":"days"},"route":None,"source_text":"Synthetic demonstration data; not a real prescription.","confidence":1.0,"uncertainty_flags":[]}],"created_at":now(),"updated_at":now(),"demo":True}
    database.save_prescription(record); return safe_prescription(record)

@app.get("/prescriptions/{prescription_id}")
def get_prescription(prescription_id:str):
    item=database.get_prescription(prescription_id)
    if not item: raise HTTPException(404,"Prescription not found")
    return safe_prescription(item)

@app.put("/prescriptions/{prescription_id}/verify")
def verify_prescription(prescription_id:str,request:VerificationRequest,x_demo_professional:str|None=Header(default=None,alias="X-Demo-Professional")):
    require_demo_professional(x_demo_professional)
    item=database.get_prescription(prescription_id)
    if not item: raise HTTPException(404,"Prescription not found")
    medicines=request.reviewed_medicines if request.reviewed_medicines is not None else item["medicines"]
    if request.verification_status=="approved":
        if not medicines: raise HTTPException(400,"Cannot approve because no medicine details are available for review.")
        for med in medicines:
            if med.get("uncertainty_flags"):
                raise HTTPException(400,"Resolve uncertainty before approval or mark the prescription as needing clarification.")
    item.update({"verification_status":request.verification_status,"reviewed_by":request.reviewed_by,"reviewer_role":request.reviewer_role,"review_notes":request.review_notes,"reviewed_at":now(),"medicines":medicines,"updated_at":now(),"demo_professional":True})
    database.save_prescription(item); return safe_prescription(item)

@app.get("/prescriptions/{prescription_id}/visual-plan")
def visual_plan(prescription_id:str,language:str="en"):
    item=database.get_prescription(prescription_id)
    if not item: raise HTTPException(404,"Prescription not found")
    if item["verification_status"]!="approved": raise HTTPException(403,"Prescription must be approved by a professional before plan generation.")
    if language not in {"en","hi","ta","mr"}: raise HTTPException(400,"Unsupported language")
    meals={"before_food":"fork_before","after_food":"fork_after","with_food":"plate","empty_stomach":"empty_plate","not_specified":"unknown","unclear":"unknown"}
    meds=[]
    for m in item["medicines"]:
        # Only carry a count when the approved dosage text states one explicitly.
        dosage=m.get("dosage") or ""
        quantity_match=re.match(r"^\s*(\d+(?:\.\d+)?)\s*(tablet|tablets|capsule|capsules|ml)?\s*$",dosage,re.I)
        quantity=float(quantity_match.group(1)) if quantity_match else None
        unit=quantity_match.group(2).lower() if quantity_match and quantity_match.group(2) else None
        meds.append({"medicine_id":m["medicine_id"],"medicine_image":None,"dosage_visual":{"icon":"tablet","quantity":quantity,"unit":unit},"time_slots":[{"slot":slot,"icon":slot} for slot in m.get("time_slots",[])],"food_visual":meals.get(m.get("food_instruction"),"unclear"),"audio_instruction":{"language":language,"audio_url":None,"text":None}})
    return {"plan_id":"plan_"+item["prescription_id"],"prescription_id":prescription_id,"verification_status":"approved","language":language,"medicines":meds,"reminders_enabled":any(r["prescription_id"]==prescription_id and r["enabled"] for r in database.list_reminders()),"created_at":now()}

@app.post("/audio/generate")
def audio_generate(body:dict):
    item=database.get_prescription(body.get("prescription_id",""))
    if not item or item["verification_status"]!="approved": raise HTTPException(403,"Approved prescription required")
    med=next((m for m in item["medicines"] if m["medicine_id"]==body.get("medicine_id")),None)
    if not med: raise HTTPException(404,"Medicine not found")
    return {"audio_url":None,"text":None,"speech_source":"browser-speech-synthesis","language":body.get("language","en"),"medicine_id":med["medicine_id"]}

@app.post("/accessibility/recommendation")
def accessibility_recommendation(request:AccessibilityFeedback):
    database.save_feedback(request.model_dump())
    mode=recommend_presentation_mode(request.icon_visibility,request.layout_difficulty)
    return {"recommended_mode":mode,"baseline":"deterministic-prototype","final_selected_mode":None}

@app.post("/reminders",status_code=201)
def create_reminder(request:ReminderRequest):
    item=database.get_prescription(request.prescription_id)
    if not item: raise HTTPException(404,"Prescription not found")
    if item["verification_status"]!="approved": raise HTTPException(403,"Only approved prescriptions can have reminders.")
    medicine=next((m for m in item["medicines"] if m["medicine_id"]==request.medicine_id),None)
    if not medicine: raise HTTPException(404,"Medicine does not belong to this prescription")
    if request.slot not in medicine.get("time_slots",[]): raise HTTPException(400,"Slot is not professionally confirmed for this medicine")
    if medicine.get("frequency") is None or medicine.get("duration",{}).get("value") is None or medicine.get("duration",{}).get("unit")!="days": raise HTTPException(400,"A clear professionally confirmed frequency and end date are required for daily recurrence.")
    try:
        from zoneinfo import ZoneInfo
        ZoneInfo(request.timezone)
        if not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d",request.notification_time): raise ValueError("time")
    except Exception: raise HTTPException(400,"Invalid patient-selected notification time or IANA timezone")
    if request.end_date < request.start_date: raise HTTPException(400,"end_date precedes start_date")
    duration_days=medicine.get("duration",{}).get("value")
    if duration_days is not None and medicine.get("duration",{}).get("unit")=="days":
        from datetime import timedelta
        if (request.end_date-request.start_date).days >= duration_days: raise HTTPException(400,"Reminder end date exceeds the professionally confirmed course duration.")
    reminder={"reminder_id":"rem_"+uuid.uuid4().hex[:12],"prescription_id":request.prescription_id,"medicine_id":request.medicine_id,"slot":request.slot,"notification_time":request.notification_time,"timezone":request.timezone,"enabled":request.enabled,"start_date":request.start_date.isoformat(),"end_date":request.end_date.isoformat()}
    try: occurrences=generate_occurrences({"prescription_id":request.prescription_id,"medicine_id":request.medicine_id,"verification_status":"approved","schedule":{"type":"daily_slots","confirmed_slots":medicine["time_slots"],"start_date":reminder["start_date"],"end_date":reminder["end_date"]},"reminders":[{"reminder_id":reminder["reminder_id"],"slot":request.slot,"notification_time":request.notification_time,"timezone":request.timezone,"enabled":request.enabled}]})
    except ReminderValidationError as exc: raise HTTPException(400,str(exc))
    database.save_reminder(reminder); database.save_occurrences(reminder["reminder_id"],occurrences)
    return reminder

@app.get("/reminders/{patient_id}")
def get_reminders(patient_id:str): return {"patient_id":patient_id,"reminders":database.list_reminders()}

@app.get("/reminders/{reminder_id}/occurrences")
def get_occurrences(reminder_id:str):
    if not any(r["reminder_id"]==reminder_id for r in database.list_reminders()): raise HTTPException(404,"Reminder not found")
    return {"reminder_id":reminder_id,"occurrences":database.list_occurrences(reminder_id)}

@app.put("/reminders/{reminder_id}/occurrences/{occurrence_id}/status")
def update_status(reminder_id:str,occurrence_id:str,request:StatusRequest):
    entries=database.list_occurrences(reminder_id)
    if not entries: raise HTTPException(404,"Reminder occurrence not found")
    try: updated=update_occurrence_status(entries,occurrence_id,request.status,updated_at=datetime.now(timezone.utc),updated_by=request.updated_by)
    except KeyError: raise HTTPException(404,"Reminder occurrence not found")
    except ReminderValidationError as exc: raise HTTPException(400,str(exc))
    target=next(x for x in updated if x["occurrence_id"]==occurrence_id); database.update_occurrence(target)
    return {"reminder_id":reminder_id,"occurrence_id":occurrence_id,"status":request.status}

@app.put("/reminders/{reminder_id}")
def update_reminder(reminder_id:str,body:dict):
    all_reminders=database.list_reminders(); reminder=next((r for r in all_reminders if r["reminder_id"]==reminder_id),None)
    if not reminder: raise HTTPException(404,"Reminder not found")
    for key in ("notification_time","timezone","enabled"):
        if key in body: reminder[key]=body[key]
    # Revalidate by regenerating and replacing only pending occurrences; completed records remain intact.
    if not isinstance(reminder["enabled"],bool): raise HTTPException(400,"enabled must be a boolean")
    try:
        generated=generate_occurrences({"prescription_id":reminder["prescription_id"],"medicine_id":reminder["medicine_id"],"verification_status":"approved","schedule":{"type":"daily_slots","confirmed_slots":[reminder["slot"]],"start_date":reminder["start_date"],"end_date":reminder["end_date"]},"reminders":[{"reminder_id":reminder_id,"slot":reminder["slot"],"notification_time":reminder["notification_time"],"timezone":reminder["timezone"],"enabled":reminder["enabled"]}]},database.list_occurrences(reminder_id))
    except ReminderValidationError as exc: raise HTTPException(400,str(exc))
    database.save_reminder(reminder); database.save_occurrences(reminder_id,generated); return reminder

