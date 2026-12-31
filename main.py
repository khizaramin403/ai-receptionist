import logging
from typing import Annotated
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException
from openai import OpenAIError
from sqlalchemy import select
from sqlalchemy.orm import Session

from ai import get_reply
from database import Base, engine, get_db
from models import Business, Lead, Message
from schemas import (
    BusinessCreate, BusinessRead, ChatReply, ChatRequest, LeadCreate, LeadRead, LeadUpdate,
)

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


@app.post("/chat", response_model=ChatReply)
def chat(data: ChatRequest, db: DB):
    business = db.get(Business, data.business_id)
    if business is None:
        raise HTTPException(404, "Business not found")

    conversation_id = str(data.conversation_id or uuid4())

    # 1. Load the last 20 messages of this conversation
    query = (
        select(Message)
        .where(Message.conversation_id == conversation_id, Message.business_id == business.id)
        .order_by(Message.id.desc())
        .limit(20)
    )
    past = reversed(db.scalars(query).all())
    history = [{"role": m.role, "content": m.content} for m in past]
    history.append({"role": "user", "content": data.message})

    print("Messages sent to AI:", len(history))

    # 2. Ask the AI
    try:
        reply = get_reply(business, history)
    except OpenAIError:
        logging.exception("AI call failed")
        raise HTTPException(502, "The assistant is unavailable. Please try again.")

    # 3. Save both messages
    for role, content in [("user", data.message), ("assistant", reply)]:
        db.add(Message(business_id=business.id, conversation_id=conversation_id, role=role, content=content))
    db.commit()
    return ChatReply(conversation_id=conversation_id, reply=reply)