"""DawaAI OCR server. Run: uvicorn server:app --port 8000  (needs GEMINI_API_KEY)"""
import base64, json, os
import httpx
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

MAX_BYTES = 8_000_000
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
PROMPT = """You are reading a photo of a medical prescription (printed or handwritten). Return ONLY JSON: {"ocr_text":"all text you can read, line by line","medicines":[{"medicine_name":string,"dosage_quantity":number|null,"dosage_unit":"tablet"|"capsule"|null,"time_slots":["morning"|"afternoon"|"evening"|"night"],"food_instruction":"before_food"|"after_food"|null,"duration_days":number|null,"confidence":0-1}]}. Rules: copy medicine names exactly as written; if a name is illegible use your best reading with confidence below 0.5. Never invent or assume a dose, a duration or a food rule. Include strength in medicine_name when written (e.g. Paracetamol 500mg). Map explicit patterns: 1-0-1 = morning and night, 1-1-1 = morning, afternoon and night, 0-0-1 = night, 1-0-0 = morning; dosage_quantity is the units per intake (1-0-1 means 1). Tab/Tablet = tablet, Cap = capsule. AC = before_food, PC = after_food. duration like x5d or 5 days = 5. Do NOT infer slots from words like twice daily, BD, OD or TDS; leave time_slots empty for those. Use null when unclear."""
app = FastAPI(title="DawaAI OCR")

def sniff(data: bytes):
    if data.startswith(b"\xff\xd8\xff"): return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"): return "image/png"
    return None

def call_gemini(data: bytes, mime: str) -> dict:
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise HTTPException(500, "GEMINI_API_KEY is not set on the server.")
    body = {"contents": [{"parts": [{"text": PROMPT}, {"inline_data": {"mime_type": mime, "data": base64.b64encode(data).decode()}}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
    try:
        r = httpx.post(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                       headers={"x-goog-api-key": key}, json=body, timeout=60)
    except httpx.HTTPError as e:
        raise HTTPException(502, f"Could not reach Gemini: {type(e).__name__}")
    if r.status_code != 200:
        raise HTTPException(502, f"Gemini returned HTTP {r.status_code}")
    try:
        return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
    except (KeyError, IndexError, ValueError, TypeError):
        raise HTTPException(502, "Gemini returned an unusable answer.")

@app.post("/api/ocr")
async def ocr(file: UploadFile = File(...)):
    data = await file.read(MAX_BYTES + 1)
    if not data: raise HTTPException(400, "The file is empty.")
    if len(data) > MAX_BYTES: raise HTTPException(413, "File is larger than 8 MB.")
    mime = sniff(data)
    if not mime: raise HTTPException(415, "Only JPG or PNG images are supported.")
    return call_gemini(data, mime)  # extraction only; never approves anything

@app.get("/")
def index(): return FileResponse(os.path.join(os.path.dirname(__file__), "static", "index.html"))
