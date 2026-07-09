from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Doctor, Availability
from schemas import AvailabilityCreate, AvailabilityOut

router = APIRouter(
    prefix="/availability",
    tags=["Availability"]
)


from dependencies import get_db


@router.post("/", response_model=AvailabilityOut)
def create_availability(
    availability: AvailabilityCreate,
    db: Session = Depends(get_db)
):
    doctor = db.query(Doctor).filter(
        Doctor.id == availability.doctor_id
    ).first()

    if doctor is None:
        raise HTTPException(
            status_code=404,
            detail="Doctor not found"
        )

    new_slot = Availability(
        doctor_id=availability.doctor_id,
        day=availability.day,
        start_time=availability.start_time,
        end_time=availability.end_time
    )

    db.add(new_slot)
    db.commit()
    db.refresh(new_slot)

    return new_slot


@router.get("/", response_model=AvailabilityOut)
def get_availability(db: Session = Depends(get_db)):
    return db.query(Availability).all()