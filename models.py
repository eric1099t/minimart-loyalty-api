from pydantic import BaseModel
from enum import Enum

class MemberStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "LOCKED"
    
class MembershipTier(str, Enum):
    BRONZE = "BRONZE"
    SILVER = "SILVER"
    GOLD = "GOLD"
    
class MemberPayload(BaseModel):
    name: str
    status: MemberStatus
    tier: MembershipTier

class MemberRegisterPayload(BaseModel):
    member_id: str
    name: str
    
class MemberUpdatePayload(BaseModel):
    name: str
    status: MemberStatus
    tier: MembershipTier
    balance: float
    points: int

class TransactionRequest(BaseModel):
    amount: float