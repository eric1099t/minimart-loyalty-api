import redis
import json
import os   
from dotenv import load_dotenv

load_dotenv()

class LoytalDB:
    def __init__(self):
        host = os.getenv('REDIS_HOST', 'localhost')
        port = int(os.getenv('REDIS_PORT', 6380))
        db_num = int(os.getenv('REDIS_DB', 0))
        
        self.r = redis.Redis(host=host, port=port, db=db_num, decode_responses=True)
        self.json_path = 'members.json'
        
    def load_to_redis(self):
        if not os.path.exists(self.json_path):
            print(f"File {self.json_path} not found.")
            return
        
        with open(self.json_path, 'r', encoding='utf-8') as f:
            members = json.load(f)
            
        for member in members:
            member_id = member['member_id']
            
            # wallet and points use ()set to store the value, while profile data use hset to store the hash
            self.r.set(f"wallet:{member['member_id']}", float(member['balance']))
            self.r.set(f"points:{member['member_id']}", int(member['points']))
            
            profile_data = {"name": member['name'], "status": member['status'], "tier": member['tier']}
            self.r.hset(f"member:{member_id}", mapping=profile_data)
        
        print("Data loaded to Redis successfully.")
        
    def get_member_profile(self, member_id: str):
        return self.r.hgetall(f"member:{member_id}")
    
    def get_member_wallet(self, member_id: str):
        balance = self.r.get(f"wallet:{member_id}")
        return float(balance) if balance else 0.0
    
    def get_member_points(self, member_id: str):
        points = self.r.get(f"points:{member_id}")
        return int(points) if points else 0
    
    def get_all_members(self):
        members_keys = self.r.keys("member:*")
        members = []
        
        for key in members_keys:
            member_id = key.split(":")[1]
            profile = self.get_member_profile(member_id)
            balance = self.get_member_wallet(member_id)
            points = self.get_member_points(member_id)
            
            members_data = {
                "member_id": member_id,
                "name": profile.get("name", ""),
                "status": profile.get("status", ""),
                "tier": profile.get("tier", ""),
                "balance": balance,
                "points": points
            }
            members.append(members_data)
        members.sort(key=lambda x: x['member_id'])
        return members
    
    def member_exists(self, member_id: str) -> bool:
        return self.r.exists(f"member:{member_id}") > 0
    
    def save_member_profile(self, member_id: str, name: str, status: str, tier: str, balance: float, points: int):
        profile_data = {"name": name, "status": status, "tier": tier}
        self.r.hset(f"member:{member_id}", mapping=profile_data)
        self.r.set(f"wallet:{member_id}", balance)
        self.r.set(f"points:{member_id}", points)
        
    def delete_member(self, member_id: str):
        self.r.delete(f"member:{member_id}")
        self.r.delete(f"wallet:{member_id}")
        self.r.delete(f"points:{member_id}")
        
    def sync_to_json(self):
        members_keys = self.r.keys("member:*")
        members = []
        
        for key in members_keys:
            member_id = key.split(":")[1]
            profile = self.get_member_profile(member_id)
            balance = self.get_member_wallet(member_id)
            points = self.get_member_points(member_id)
            
            members_data = {
                "member_id": member_id,
                "name": profile.get("name", ""),
                "status": profile.get("status", ""),
                "tier": profile.get("tier", ""),
                "balance": balance,
                "points": points
            }
            members.append(members_data)
        
        members.sort(key=lambda x: x['member_id'])
        
        with open(self.json_path, 'w', encoding='utf-8') as f:
            json.dump(members, f, indent=4, ensure_ascii=False)
            print("Data synchronized to JSON successfully.")

db = LoytalDB()