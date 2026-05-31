from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.auth import is_authenticated
from app.models import Patient

router = APIRouter()


class PatientSchema(BaseModel):
    name: str
    address: str
    phone: str


@router.get("/patient")
def patient_page(request: Request):
    if not is_authenticated(request):
        return RedirectResponse(url="/", status_code=303)
    with open("app/html/patient.html", "r") as file:
        return HTMLResponse(file.read())


@router.get("/api/patients")
def get_patients(request: Request, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Unauthorized")
    return db.query(Patient).order_by(Patient.id.desc()).all()


@router.post("/api/patients")
def create_patient(request: Request, patient_data: PatientSchema, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Unauthorized")
    patient = Patient(
        name=patient_data.name,
        address=patient_data.address,
        phone=patient_data.phone
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


@router.put("/api/patients/{patient_id}")
def update_patient(request: Request, patient_id: int, patient_data: PatientSchema, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Unauthorized")
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    patient.name = patient_data.name
    patient.address = patient_data.address
    patient.phone = patient_data.phone
    db.commit()
    db.refresh(patient)
    return patient


@router.delete("/api/patients/{patient_id}")
def delete_patient(request: Request, patient_id: int, db: Session = Depends(get_db)):
    if not is_authenticated(request):
        raise HTTPException(status_code=401, detail="Unauthorized")
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    db.delete(patient)
    db.commit()
    return {"message": "Patient deleted successfully"}
