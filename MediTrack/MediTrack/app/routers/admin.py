from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, MedicineCatalog, Doctor, Medication, DoseLog
from app.auth import get_current_admin

router = APIRouter(prefix="/api/admin", tags=["Admin Portal"])

class MedicineCreateRequest(BaseModel):
    brand_name: str
    generic_name: str
    dosage_form: str = "Tablet"
    strength: Optional[str] = None
    manufacturer: Optional[str] = None
    therapeutic_category: Optional[str] = None

class DoctorCreateRequest(BaseModel):
    name: str
    specialty: str
    degrees: str
    bmdc_reg_no: Optional[str] = None
    designation: Optional[str] = None
    hospital_affiliation: Optional[str] = None
    division: str = "Dhaka"
    district: str = "Dhaka"
    area: str
    chamber_name: str
    chamber_address: Optional[str] = None
    visiting_days: str = "Saturday - Thursday"
    visiting_hours: str = "5:00 PM - 9:00 PM"
    serial_phone: str
    consultation_fee: int = 1000
    follow_up_fee: int = 600

class MedicineUpdateRequest(BaseModel):
    brand_name: Optional[str] = None
    generic_name: Optional[str] = None
    dosage_form: Optional[str] = None
    strength: Optional[str] = None
    manufacturer: Optional[str] = None
    therapeutic_category: Optional[str] = None

class DoctorUpdateRequest(BaseModel):
    name: Optional[str] = None
    specialty: Optional[str] = None
    degrees: Optional[str] = None
    bmdc_reg_no: Optional[str] = None
    designation: Optional[str] = None
    hospital_affiliation: Optional[str] = None
    division: Optional[str] = None
    district: Optional[str] = None
    area: Optional[str] = None
    chamber_name: Optional[str] = None
    chamber_address: Optional[str] = None
    visiting_days: Optional[str] = None
    visiting_hours: Optional[str] = None
    serial_phone: Optional[str] = None
    consultation_fee: Optional[int] = None
    follow_up_fee: Optional[int] = None

class UserRoleUpdateRequest(BaseModel):
    role: str = Field(..., pattern="^(user|admin)$")

@router.get("/stats")
def get_system_statistics(admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    total_users = db.query(User).count()
    total_medications = db.query(Medication).count()
    active_medications = db.query(Medication).filter(Medication.is_active == True).count()
    total_doses_logged = db.query(DoseLog).count()
    total_catalog_medicines = db.query(MedicineCatalog).count()
    total_doctors = db.query(Doctor).count()

    return {
        "total_users": total_users,
        "total_medications": total_medications,
        "active_medications": active_medications,
        "total_doses_logged": total_doses_logged,
        "total_catalog_medicines": total_catalog_medicines,
        "total_doctors": total_doctors
    }

@router.get("/medicines")
def list_catalog_medicines(admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    """List all medicines in the catalog."""
    meds = db.query(MedicineCatalog).order_by(MedicineCatalog.brand_name.asc()).all()
    return [
        {
            "id": m.id,
            "brand_name": m.brand_name,
            "generic_name": m.generic_name,
            "dosage_form": m.dosage_form,
            "strength": m.strength,
            "manufacturer": m.manufacturer,
            "therapeutic_category": m.therapeutic_category
        }
        for m in meds
    ]

@router.post("/medicines")
def add_catalog_medicine(
    med: MedicineCreateRequest,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    new_med = MedicineCatalog(
        brand_name=med.brand_name,
        generic_name=med.generic_name,
        dosage_form=med.dosage_form,
        strength=med.strength,
        manufacturer=med.manufacturer,
        therapeutic_category=med.therapeutic_category
    )
    db.add(new_med)
    db.commit()
    db.refresh(new_med)
    return {"status": "success", "medicine": new_med.brand_name}

@router.put("/medicines/{med_id}")
def update_catalog_medicine(
    med_id: int,
    med_data: MedicineUpdateRequest,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update a catalog medicine."""
    med = db.query(MedicineCatalog).filter(MedicineCatalog.id == med_id).first()
    if not med:
        raise HTTPException(status_code=404, detail="Medicine not found.")

    for field, value in med_data.model_dump(exclude_unset=True).items():
        setattr(med, field, value)

    db.commit()
    db.refresh(med)
    return {"status": "success", "id": med.id, "medicine": med.brand_name}

@router.delete("/medicines/{med_id}")
def delete_catalog_medicine(
    med_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    med = db.query(MedicineCatalog).filter(MedicineCatalog.id == med_id).first()
    if not med:
        raise HTTPException(status_code=404, detail="Medicine not found.")
    db.delete(med)
    db.commit()
    return {"status": "success", "message": "Medicine removed."}

@router.post("/doctors")
def add_doctor(
    doc: DoctorCreateRequest,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    new_doc = Doctor(
        name=doc.name,
        specialty=doc.specialty,
        degrees=doc.degrees,
        bmdc_reg_no=doc.bmdc_reg_no,
        designation=doc.designation,
        hospital_affiliation=doc.hospital_affiliation,
        division=doc.division,
        district=doc.district,
        area=doc.area,
        chamber_name=doc.chamber_name,
        chamber_address=doc.chamber_address,
        visiting_days=doc.visiting_days,
        visiting_hours=doc.visiting_hours,
        serial_phone=doc.serial_phone,
        consultation_fee=doc.consultation_fee,
        follow_up_fee=doc.follow_up_fee
    )
    db.add(new_doc)
    db.commit()
    db.refresh(new_doc)
    return {"status": "success", "doctor": new_doc.name}

@router.put("/doctors/{doc_id}")
def update_doctor(
    doc_id: int,
    doc_data: DoctorUpdateRequest,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update a doctor record in the directory."""
    doc = db.query(Doctor).filter(Doctor.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Doctor not found.")

    for field, value in doc_data.model_dump(exclude_unset=True).items():
        setattr(doc, field, value)

    db.commit()
    db.refresh(doc)
    return {"status": "success", "id": doc.id, "doctor": doc.name}

@router.delete("/doctors/{doc_id}")
def delete_doctor(
    doc_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    doc = db.query(Doctor).filter(Doctor.id == doc_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Doctor not found.")
    db.delete(doc)
    db.commit()
    return {"status": "success", "message": "Doctor removed."}

@router.get("/users")
def get_user_list(admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    users = db.query(User).all()
    return [
        {
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "phone": u.phone,
            "role": u.role,
            "created_at": str(u.created_at)
        }
        for u in users
    ]

@router.put("/users/{user_id}/role")
def update_user_role(
    user_id: int,
    role_data: UserRoleUpdateRequest,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Promote or demote a user account."""
    if user_id == admin.id and role_data.role != "admin":
        raise HTTPException(status_code=400, detail="Cannot demote your own admin account.")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    user.role = role_data.role
    db.commit()
    return {"status": "success", "id": user.id, "role": user.role}

@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Delete a user account (excluding the acting admin)."""
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot delete your own admin account.")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")

    db.delete(user)
    db.commit()
    return {"status": "success", "message": "User removed."}
