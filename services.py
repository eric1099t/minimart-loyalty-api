from database import db
from models import MemberRegisterPayload, MemberUpdatePayload, MemberStatus, MembershipTier

def process_checkout(member_id: str, amount: float):
    if amount <= 0:
        raise ValueError("Amount must be greater than zero")
    
    if not db.member_exists(member_id):
        raise ValueError("Member not found")
    
    profile = db.get_member_profile(member_id)
    if profile.get("status") != MemberStatus.ACTIVE.value:
        return {"status": "REJECTED", "reason": "Member is LOCKED"}
    
    current_balance = db.get_member_wallet(member_id)
    if current_balance < amount:
        return {"status": "REJECTED", "reason": "Insufficient balance"}
    
    new_balance = current_balance - amount
    base_points = int(amount // 10000)
    
    tier = profile.get("tier")
    bonus_points = 0
    if tier == MembershipTier.SILVER.value:
        bonus_points = int(base_points * 0.1)
    if tier == MembershipTier.GOLD.value:
        bonus_points = int(base_points * 0.2)
    points_earned = base_points + bonus_points
    
    current_points = db.get_member_points(member_id)
    new_points = current_points + points_earned
    
    db.save_member_profile(
        member_id=member_id,
        name=profile.get("name", ""),
        status=profile.get("status", ""),
        tier=profile.get("tier", ""),
        balance=new_balance,
        points=new_points
    )
    db.sync_to_json()
    return {"status": "SUCCESS", "amount_paid": amount, "points_earned_this_time": points_earned, "new_points": new_points, "new_balance": new_balance}