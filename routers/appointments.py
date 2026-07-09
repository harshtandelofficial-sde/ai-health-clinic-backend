from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Patient, Doctor, Availability, Appointment, User
from routers import availability
from schemas import AppointmentCreate, AppointmentUpdate
from dependencies import get_current_user
router = APIRouter(
    prefix="/appointments",
    tags=["Appointments"]
)


from dependencies import get_db


@router.post("/")
def create_appointment(
    appointment: AppointmentCreate,
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    # Check if patient exists
    patient = db.query(Patient).filter(
        Patient.id == appointment.patient_id
    ).first()

    if patient is None:
        raise HTTPException(
            status_code=404,
            detail="Patient not found"
        )

    # Check if doctor exists
    doctor = db.query(Doctor).filter(
        Doctor.id == appointment.doctor_id
    ).first()

    if doctor is None:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found"
        )

    # Check doctor's availability
    availability = db.query(Availability).filter(
        Availability.doctor_id == appointment.doctor_id,
        Availability.day == appointment.day
    ).first()

    if availability is None:
        raise HTTPException(
            status_code=400,
            detail="Doctor is not available on this day"
        )
    if not (
        availability.start_time <= appointment.time <= availability.end_time
        ):
        raise HTTPException(
        status_code=400,
        detail="Appointment time is outside doctor's available hours"
    )

    # NEW: Check if the slot is already booked
    existing_appointment = db.query(Appointment).filter(
        Appointment.doctor_id == appointment.doctor_id,
        Appointment.date == appointment.date,
        Appointment.time == appointment.time,
        Appointment.status == "Booked"
    ).first()

    if existing_appointment:
        raise HTTPException(
            status_code=400,
            detail="This time slot is already booked."
        )
    
    # Create appointment
    new_appointment = Appointment(
        patient_id=appointment.patient_id,
        doctor_id=appointment.doctor_id,
        date=appointment.date,
        time=appointment.time
    )

    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)

    return new_appointment


@router.get("/")
def get_appointments(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Appointment).all()

# update appointment

@router.put("/{appointment_id}")
def update_appointment(
    appointment_id: int,
    appointment: AppointmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check if appointment exists
    existing = db.query(Appointment).filter(
        Appointment.id == appointment_id
    ).first()

    if existing is None:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    # Check doctor exists
    doctor = db.query(Doctor).filter(
        Doctor.id == appointment.doctor_id
    ).first()

    if doctor is None:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found"
        )

    # Check doctor availability
    availability = db.query(Availability).filter(
        Availability.doctor_id == appointment.doctor_id,
        Availability.day == appointment.day
    ).first()

    if availability is None:
        raise HTTPException(
            status_code=400,
            detail="Doctor is not available"
        )

    # Check conflicting appointment
    conflict = db.query(Appointment).filter(
        Appointment.doctor_id == appointment.doctor_id,
        Appointment.date == appointment.date,
        Appointment.time == appointment.time,
        Appointment.id != appointment_id,
        Appointment.status == "Booked"
    ).first()

    if conflict:
        raise HTTPException(
            status_code=400,
            detail="This slot is already booked"
        )

    # Update appointment
    existing.doctor_id = appointment.doctor_id
    existing.date = appointment.date
    existing.time = appointment.time

    db.commit()
    db.refresh(existing)

    return existing


@router.patch("/{appointment_id}/cancel")
def cancel_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Find appointment
    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id
    ).first()

    if appointment is None:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    # Check if already cancelled
    if appointment.status == "Cancelled":
        raise HTTPException(
            status_code=400,
            detail="Appointment is already cancelled"
        )

    # Cancel appointment
    appointment.status = "Cancelled"

    db.commit()
    db.refresh(appointment)

    return {
        "message": "Appointment cancelled successfully",
        "appointment": appointment
    }
    

