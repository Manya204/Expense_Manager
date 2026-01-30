from pydantic import BaseModel 
from typing import List 

class BalanceDetail(BaseModel): 
    user_id: int 
    amount: float 
    
class UserBalanceResponse(BaseModel): 
    user_id: int 
    group_id: int 
    net_balance: float 
    details: List[BalanceDetail]