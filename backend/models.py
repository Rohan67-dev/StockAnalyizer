from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from .database import Base

class AssetType(str, enum.Enum):
    STOCK = "stock"
    CRYPTO = "crypto"
    GOLD = "gold"
    MUTUAL_FUND = "mutual_fund"
    PF = "pf"
    DEBT = "debt"

class ActionType(str, enum.Enum):
    BUY = "buy"
    SELL = "sell"

class AlertStatus(str, enum.Enum):
    ACTIVE = "active"
    TRIGGERED = "triggered"
    EXECUTED = "executed"
    CANCELLED = "cancelled"


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    phone = Column(String, unique=True, index=True)

    holdings = relationship("Holding", back_populates="owner")
    alerts = relationship("PriceAlert", back_populates="owner")
    transactions = relationship("Transaction", back_populates="owner")
    wallet = relationship("Wallet", back_populates="owner", uselist=False)


class Holding(Base):
    __tablename__ = "holdings"

    holding_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    asset_type = Column(String, default=AssetType.STOCK.value)
    symbol = Column(String, index=True)
    quantity = Column(Float, default=0.0)
    average_buy_price = Column(Float, default=0.0)
    current_price = Column(Float, default=0.0)
    purchase_date = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="holdings")


class PriceAlert(Base):
    __tablename__ = "price_alerts"

    alert_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    symbol = Column(String, index=True)
    target_price = Column(Float)
    action = Column(String) # buy or sell
    quantity = Column(Float)
    status = Column(String, default=AlertStatus.ACTIVE.value)

    owner = relationship("User", back_populates="alerts")


class Transaction(Base):
    __tablename__ = "transactions"

    transaction_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    symbol = Column(String, index=True)
    action = Column(String)  # buy or sell
    quantity = Column(Float)
    price = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)

    owner = relationship("User", back_populates="transactions")


class Wallet(Base):
    __tablename__ = "wallet"

    user_id = Column(Integer, ForeignKey("users.user_id"), primary_key=True)
    available_cash = Column(Float, default=0.0)

    owner = relationship("User", back_populates="wallet")
