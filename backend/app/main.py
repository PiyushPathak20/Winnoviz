import logging
from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from . import models, schemas
from .config import settings
from .database import Base, engine, get_db
from .services.triage import classify_inquiry

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Support & Lead Triage Hub", version="1.0.0")
origins = [settings.frontend_origin]
if settings.frontend_origin != "http://localhost:5173":
    origins.append("http://localhost:5173")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
    allow_headers=["*"],
)

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "smart-support-triage-api"}

@app.post("/api/inquiries", response_model=schemas.InquiryOut, status_code=201)
async def create_inquiry(payload: schemas.InquiryCreate, db: Session = Depends(get_db)):
    # AI errors are converted to a fallback result inside classify_inquiry.
    triage = await classify_inquiry(payload.message)
    inquiry = models.Inquiry(
        name=payload.name.strip(),
        email=str(payload.email),
        phone=payload.phone.strip(),
        message=payload.message.strip(),
        category=triage.category,
        urgency=triage.urgency,
        summary=triage.summary,
        suggested_reply=triage.suggested_reply,
        status="New",
    )
    try:
        db.add(inquiry)
        db.commit()
        db.refresh(inquiry)
        return inquiry
    except Exception as exc:
        db.rollback()
        logger.exception("Database save failed: %s", exc)
        raise HTTPException(status_code=500, detail="Could not save inquiry. Please try again.")

@app.get("/api/inquiries", response_model=list[schemas.InquiryOut])
def list_inquiries(
    status: str | None = Query(default=None),
    category: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(models.Inquiry)
    if status:
        if status not in {"New", "Reviewed", "Resolved"}:
            raise HTTPException(status_code=400, detail="Invalid status filter")
        query = query.filter(models.Inquiry.status == status)
    if category:
        query = query.filter(models.Inquiry.category == category)
    return query.order_by(models.Inquiry.created_at.desc()).all()

@app.patch("/api/inquiries/{inquiry_id}/status", response_model=schemas.InquiryOut)
def update_status(inquiry_id: int, payload: schemas.StatusUpdate, db: Session = Depends(get_db)):
    inquiry = db.query(models.Inquiry).filter(models.Inquiry.id == inquiry_id).first()
    if not inquiry:
        raise HTTPException(status_code=404, detail="Inquiry not found")
    inquiry.status = payload.status
    db.commit()
    db.refresh(inquiry)
    return inquiry
