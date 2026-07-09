from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Patient, Doctor, Appointment
from dependencies import get_current_user
from models import User

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
def get_dashboard_data(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    total_patients = db.query(Patient).count()
    total_doctors = db.query(Doctor).count()
    total_appointments = db.query(Appointment).count()
    booked_appointments = db.query(Appointment).filter(Appointment.status == "booked").count()
    cancelled_appointments = db.query(Appointment).filter(Appointment.status == "cancelled").count()
    

    return {
        "total_patients": total_patients,
        "total_doctors": total_doctors,
        "total_appointments": total_appointments,
        "booked_appointments": booked_appointments,
        "cancelled_appointments": cancelled_appointments
    }