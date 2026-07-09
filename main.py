from fastapi import FastAPI

from database import Base, engine
from routers import (
    patients,
    doctors,
    appointments,
    availability,
    users,
    dashboard,
    ai
)
from dependencies import get_current_user

app = FastAPI(title="Health Clinic AI")

@app.get("/")
def root():
    return {
        "message": "Health Clinic AI API is running"
    }

Base.metadata.create_all(bind=engine)

app.include_router(patients.router)
app.include_router(doctors.router)
app.include_router(appointments.router)
app.include_router(availability.router)
app.include_router(users.router)
app.include_router(dashboard.router)
app.include_router(ai.router)