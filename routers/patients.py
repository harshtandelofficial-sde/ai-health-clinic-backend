from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_

from database import SessionLocal
from models import Patient, User
from schemas import PatientCreate
from dependencies import get_current_user, require_role

router = APIRouter(prefix="/patients", tags=["Patients"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/")
def create_patient(patient: PatientCreate, db: Session = Depends(get_db), current_user: User = Depends(require_role(["admin", "receptionist"]))):
    new_patient = Patient(name=patient.name, phone=patient.phone, age=patient.age)
    db.add(new_patient)
    db.commit()
    db.refresh(new_patient)
    return new_patient


@router.get("/")
def get_patients(db: Session = Depends(get_db), current_user: User = Depends(require_role(["admin", "receptionist", "doctor"]))):
    return db.query(Patient).all()


@router.get("/{patient_id}")
def get_patient(patient_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(["admin", "receptionist", "doctor"]))):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()

    if patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")

    return patient


@router.delete("/{patient_id}")
def delete_patient(patient_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_role(["admin"]))):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()

    if patient is None:
        raise HTTPException(status_code=404, detail="Patient not found")

    db.delete(patient)
    db.commit()

    return {"message": "Patient deleted successfully"}

@router.get("/search/")
def search_patients(
    name: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(["admin", "receptionist", "doctor"]))
):
    patients = db.query(Patient).filter(
    or_(
        Patient.name.ilike(f"%{name}%"),
        Patient.phone.ilike(f"%{name}%")
    )
).all()
    if not patients:
        raise HTTPException(
        status_code=404,
        detail="No patients found"
    )
    return patients 
