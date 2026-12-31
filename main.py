from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Business, Lead
from schemas import BusinessCreate, BusinessRead, LeadCreate, LeadRead, LeadUpdate

Base.metadata.create_all(engine)   # creates the tables if they don't exist

app = FastAPI(title="AI Receptionist")
DB = Annotated[Session, Depends(get_db)]


@app.post("/businesses", response_model=BusinessRead, status_code=201)
def create_business(data: BusinessCreate, db: DB):
    business = Business(**data.model_dump())
    db.add(business)
    db.commit()
    return business


@app.post("/leads", response_model=LeadRead, status_code=201)
def create_lead(data: LeadCreate, db: DB):
    if db.get(Business, data.business_id) is None:
        raise HTTPException(404, "Business not found")
    lead = Lead(**data.model_dump())
    db.add(lead)
    db.commit()
    return lead


@app.get("/leads", response_model=list[LeadRead])
def list_leads(business_id: int, db: DB):
    query = select(Lead).where(Lead.business_id == business_id).order_by(Lead.id.desc())
    return db.scalars(query).all()


@app.patch("/leads/{lead_id}", response_model=LeadRead)
def update_lead(lead_id: int, data: LeadUpdate, db: DB):
    lead = db.get(Lead, lead_id)
    if lead is None:
        raise HTTPException(404, "Lead not found")
    lead.status = data.status
    db.commit()
    return lead