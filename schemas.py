from pydantic import BaseModel
from datetime import time

class PatientCreate(BaseModel):
    name: str   
    phone: str
    age: int

class AppointmentCreate(BaseModel):
    patient_id: int
    doctor_id: int
    day: str
    date: time
    time: time

class DoctorCreate(BaseModel):
    name: str
    specialization: str

class AvailabilityCreate(BaseModel):
    doctor_id: int
    day: str
    start_time: time
    end_time: time

class AvailabilityOut(AvailabilityCreate):
    id: int

    class Config:
        from_attributes = True

class UserCreate(BaseModel):
    username: str
    password: str
    role: str

class AppointmentUpdate(BaseModel):
    doctor_id: int
    date: time
    time: time
    day: str