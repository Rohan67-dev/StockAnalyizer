from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from .models import AssetType, ActionType, AlertStatus

# --- Users ---
class UserBase(BaseModel):
    name: str
    email: str
    phone: str

class UserCreate(UserBase):
    pass

class User(UserBase):
    user_id: int

    class Config:
        from_attributes = True


# --- Holdings ---
class HoldingBase(BaseModel):
    asset_type: str
    symbol: str
    quantity: float
    average_buy_price: float

class HoldingCreate(HoldingBase):
    pass

class Holding(HoldingBase):
    holding_id: int
    user_id: int
    current_price: float
    purchase_date: datetime

    class Config:
        from_attributes = True

# --- General Response Models ---
class PortfolioSummary(BaseModel):
    total_value: float
    total_profit_loss_abs: float
    total_profit_loss_pct: float
    cash_balance: float
