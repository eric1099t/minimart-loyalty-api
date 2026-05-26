from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from database import db
from models import MemberRegisterPayload, MemberUpdatePayload, MemberStatus, MembershipTier, TransactionRequest
from services import process_checkout


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Loading data to Redis...")
    db.load_to_redis()
    yield
    print("Shutting down...")
    
app = FastAPI(lifespan=lifespan)

@app.get("/")
async def root():
    return {"message": "Welcome to the Loytal Membership API!"}

@app.get("/members/{member_id}")
async def get_member_profile(member_id: str):
    profile = db.get_member_profile(member_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Member not found")
    balance = db.get_member_wallet(member_id)
    points = db.get_member_points(member_id)
    
    profile['member_id'] = member_id
    profile['balance'] = balance
    profile['points'] = points
    
    return profile

@app.get("/members")
def get_all_members():
    return db.get_all_members()

@app.post("/members")
def create_member(payload: MemberRegisterPayload):
    if db.member_exists(payload.member_id):
        raise HTTPException(status_code=400, detail="Member already exists")
    
    db.save_member_profile(
        member_id=payload.member_id,
        name=payload.name,
        status=MemberStatus.ACTIVE.value,
        tier=MembershipTier.BRONZE.value,
        balance=0.0,
        points=0
    )
    db.sync_to_json()
    
    return {"message": "Member created successfully", "member_id": payload.member_id}

@app.put("/members/{member_id}")
def update_member(member_id: str, payload: MemberUpdatePayload):
    if not db.member_exists(member_id):
        raise HTTPException(status_code=404, detail="Member not found")
    
    current_balance = db.get_member_wallet(member_id)
    current_points = db.get_member_points(member_id)
    
    db.save_member_profile(
        member_id=member_id,
        name=payload.name,
        status=payload.status.value,
        tier=payload.tier.value,
        balance=payload.balance,
        points=payload.points
    )
    db.sync_to_json()
    
    return {"message": "Member updated successfully", "member_id": member_id}

@app.delete("/members/{member_id}")
def delete_member(member_id: str):
    if not db.member_exists(member_id):
        raise HTTPException(status_code=404, detail="Member not found")
    
    db.delete_member(member_id)
    db.sync_to_json()
    return {"message": "Member deleted successfully", "member_id": member_id}

@app.post("/members/{member_id}/checkout")
def checkout(member_id: str, payload: TransactionRequest):
    try:
        result = process_checkout(member_id, payload.amount)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    