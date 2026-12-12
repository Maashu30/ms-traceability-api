import os
import uuid
import qrcode
from typing import Optional
from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from models import Part, TraceEvent, SessionLocal, init_db

# Initialize database tables and create a folder for QR codes
init_db()
os.makedirs("qr_codes", exist_ok=True)

app = FastAPI(title="Closed-Loop Part Traceability API")
app.mount("/qr_codes", StaticFiles(directory="qr_codes"), name="qr_codes")

# Opens a DB session for each request and closes it automatically when done
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Pydantic Schemas (Validates incoming JSON) ---
class PartCreate(BaseModel):
    part_name: str
    batch_number: str

class EventCreate(BaseModel):
    source_system: str   # PLM, MES, AI_VISION, ERP
    event_type: str      # e.g., 3D_PRINT_COMPLETE, VISION_SCAN, SHIPPED
    result: str          # PASS, FAIL, INFO
    confidence_score: Optional[float] = None
    details: Optional[str] = None

# --- Endpoint 1: Register a New Part + Generate QR Code ---
@app.post("/parts/")
def register_part(payload: PartCreate, db: Session = Depends(get_db)):
    serial_id = f"MS-{uuid.uuid4().hex[:8].upper()}"
    qr_path = f"qr_codes/{serial_id}.png"

    # Generate a QR code pointing to this part's trace URL
    img = qrcode.make(f"http://127.0.0.1:8000/parts/{serial_id}/trace")
    img.save(qr_path)

    part = Part(
        serial_id=serial_id,
        part_name=payload.part_name,
        batch_number=payload.batch_number,
        qr_code_path=qr_path,
    )
    db.add(part)
    db.commit()
    db.refresh(part)

    return {
        "message": "Part registered",
        "serial_id": part.serial_id,
        "status": part.status,
        "qr_code_path": part.qr_code_path,
    }

# --- Endpoint 2: Log an Event (with Closed-Loop Quarantine) ---
@app.post("/parts/{serial_id}/events")
def log_event(serial_id: str, payload: EventCreate, db: Session = Depends(get_db)):
    part = db.query(Part).filter(Part.serial_id == serial_id).first()
    if not part:
        raise HTTPException(status_code=404, detail="Part not found")

    # Block ERP shipping if the part is already quarantined
    if payload.source_system.upper() == "ERP" and payload.event_type.upper() == "SHIPPED":
        if part.status == "QUARANTINED":
            raise HTTPException(
                status_code=400,
                detail="BLOCKED: Cannot ship a QUARANTINED part."
            )
        part.status = "SHIPPED"

    # Closed-loop rule: auto-quarantine on FAIL or low AI confidence (< 0.85)
    if payload.result.upper() == "FAIL" or (
        payload.confidence_score is not None and payload.confidence_score < 0.85
    ):
        part.status = "QUARANTINED"
    elif payload.source_system.upper() == "AI_VISION" and payload.result.upper() == "PASS":
        part.status = "PASSED"

    event = TraceEvent(
        part_id=part.id,
        source_system=payload.source_system.upper(),
        event_type=payload.event_type.upper(),
        result=payload.result.upper(),
        confidence_score=payload.confidence_score,
        details=payload.details,
    )
    db.add(event)
    db.commit()

    return {
        "serial_id": part.serial_id,
        "updated_status": part.status,
        "logged_event": event.event_type,
    }

# --- Endpoint 3: Get Full Audit Trail ---
@app.get("/parts/{serial_id}/trace")
def get_part_trace(serial_id: str, db: Session = Depends(get_db)):
    part = db.query(Part).filter(Part.serial_id == serial_id).first()
    if not part:
        raise HTTPException(status_code=404, detail="Part not found")

    return {
        "serial_id": part.serial_id,
        "part_name": part.part_name,
        "batch_number": part.batch_number,
        "current_status": part.status,
        "created_at": part.created_at,
        "lifecycle_history": [
            {
                "timestamp": e.timestamp,
                "source_system": e.source_system,
                "event_type": e.event_type,
                "result": e.result,
                "confidence_score": e.confidence_score,
                "details": e.details,
            }
            for e in part.events
        ],
    }
# --- Serve the Frontend Dashboard ---
@app.get("/")
def serve_dashboard():
    return FileResponse("index.html")

# --- Endpoint 4: List All Parts ---
@app.get("/parts/")
def list_parts(db: Session = Depends(get_db)):
    parts = db.query(Part).order_by(Part.created_at.desc()).all()
    return [
        {
            "serial_id": p.serial_id,
            "part_name": p.part_name,
            "batch_number": p.batch_number,
            "status": p.status,
            "qr_code_path": p.qr_code_path,
        }
        for p in parts
    ]