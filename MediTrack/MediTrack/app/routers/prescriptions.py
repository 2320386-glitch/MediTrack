import os
import shutil
import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, PrescriptionDocument, FamilyMember
from app.config import UPLOAD_DIR, bd_today
from app.auth import get_current_user
from app.schemas import PrescriptionUpdate

router = APIRouter(prefix="/api/prescriptions", tags=["Prescription Vault"])

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".pdf"}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB


def _serialize_doc(doc: PrescriptionDocument) -> dict:
    return {
        "id": doc.id,
        "title": doc.title,
        "doctor_name": doc.doctor_name,
        "hospital_clinic": doc.hospital_clinic,
        "document_date": str(doc.document_date),
        "file_path": doc.file_path,
        "file_type": doc.file_type,
        "diagnosis_summary": doc.diagnosis_summary,
        "member_id": doc.member_id
    }

@router.get("")
def get_prescriptions(
    member_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(PrescriptionDocument).filter(PrescriptionDocument.user_id == current_user.id)
    if member_id:
        query = query.filter(PrescriptionDocument.member_id == member_id)
    
    docs = query.order_by(PrescriptionDocument.document_date.desc()).all()
    return [_serialize_doc(d) for d in docs]

@router.get("/{doc_id}")
def get_prescription(
    doc_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Fetch a single prescription document metadata."""
    doc = db.query(PrescriptionDocument).filter(
        PrescriptionDocument.id == doc_id,
        PrescriptionDocument.user_id == current_user.id
    ).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    return _serialize_doc(doc)

@router.post("")
@router.post("/upload")
def upload_prescription(
    member_id: int = Form(...),
    title: str = Form(...),
    doctor_name: Optional[str] = Form(None),
    hospital_clinic: Optional[str] = Form(None),
    document_date: Optional[str] = Form(None),
    diagnosis_summary: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    member = db.query(FamilyMember).filter(
        FamilyMember.id == member_id,
        FamilyMember.user_id == current_user.id
    ).first()
    if not member:
        raise HTTPException(status_code=400, detail="Invalid family member.")

    clean_title = title.strip()
    if not clean_title:
        raise HTTPException(status_code=400, detail="Document title is required.")

    saved_file_path = "/static/images/prescription_placeholder.png"
    file_type = "image"

    if file and file.filename:
        # Generate safe file name
        ext = os.path.splitext(file.filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(status_code=400, detail="Unsupported file type. Upload PNG, JPG, WEBP, or PDF.")
        file_type = "pdf" if ext == ".pdf" else "image"

        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        timestamp = int(datetime.datetime.utcnow().timestamp() * 1000)
        safe_filename = f"rx_{current_user.id}_{member_id}_{timestamp}{ext}"
        destination = UPLOAD_DIR / safe_filename

        try:
            content = file.file.read(MAX_UPLOAD_BYTES + 1)
            if len(content) > MAX_UPLOAD_BYTES:
                raise HTTPException(status_code=413, detail="File too large. Maximum size is 10 MB.")
            with open(destination, "wb") as buffer:
                buffer.write(content)
        finally:
            file.file.close()

        saved_file_path = f"/uploads/{safe_filename}"

    if document_date and document_date.strip():
        try:
            doc_date = datetime.date.fromisoformat(document_date.strip())
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")
    else:
        doc_date = bd_today()

    new_doc = PrescriptionDocument(
        user_id=current_user.id,
        member_id=member_id,
        title=clean_title,
        doctor_name=doctor_name.strip() if doctor_name and doctor_name.strip() else None,
        hospital_clinic=hospital_clinic.strip() if hospital_clinic and hospital_clinic.strip() else None,
        document_date=doc_date,
        file_path=saved_file_path,
        file_type=file_type,
        diagnosis_summary=diagnosis_summary.strip() if diagnosis_summary and diagnosis_summary.strip() else None
    )
    db.add(new_doc)
    db.commit()
    db.refresh(new_doc)

    return {"status": "success", "id": new_doc.id, "title": new_doc.title}

@router.put("/{doc_id}")
def update_prescription(
    doc_id: int,
    doc_data: PrescriptionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update prescription metadata."""
    doc = db.query(PrescriptionDocument).filter(
        PrescriptionDocument.id == doc_id,
        PrescriptionDocument.user_id == current_user.id
    ).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    updates = doc_data.model_dump(exclude_unset=True)
    if "title" in updates:
        clean_title = (updates["title"] or "").strip()
        if not clean_title:
            raise HTTPException(status_code=400, detail="Document title is required.")
        updates["title"] = clean_title

    for field, value in updates.items():
        if isinstance(value, str):
            value = value.strip() or None
        setattr(doc, field, value)

    db.commit()
    db.refresh(doc)
    return _serialize_doc(doc)

@router.delete("/{doc_id}")
def delete_prescription(
    doc_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    doc = db.query(PrescriptionDocument).filter(
        PrescriptionDocument.id == doc_id,
        PrescriptionDocument.user_id == current_user.id
    ).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    if doc.file_path and doc.file_path.startswith("/uploads/"):
        filename = doc.file_path.removeprefix("/uploads/")
        file_target = (UPLOAD_DIR / filename).resolve()
        if file_target.parent == UPLOAD_DIR.resolve() and file_target.is_file():
            file_target.unlink()

    db.delete(doc)
    db.commit()
    return {"status": "success", "message": "Document deleted."}
