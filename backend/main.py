import yfinance as yf
from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from . import models, schemas
from .database import engine, get_db

# Create table schema
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Portfolio Management System API")

# --- Users Endpoints ---
@app.post("/users/", response_model=schemas.User, status_code=status.HTTP_201_CREATED)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    db_user_phone = db.query(models.User).filter(models.User.phone == user.phone).first()
    if db_user_phone:
        raise HTTPException(status_code=400, detail="Phone already registered")
        
    new_user = models.User(name=user.name, email=user.email, phone=user.phone)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Init empty wallet
    wallet = models.Wallet(user_id=new_user.user_id, available_cash=0.0)
    db.add(wallet)
    db.commit()
    
    return new_user

@app.get("/users/", response_model=List[schemas.User])
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    users = db.query(models.User).offset(skip).limit(limit).all()
    return users

@app.get("/users/{user_id}", response_model=schemas.User)
def read_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.user_id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# --- Holdings Endpoints ---
@app.post("/users/{user_id}/holdings/", response_model=schemas.Holding, status_code=status.HTTP_201_CREATED)
def create_holding(user_id: int, holding: schemas.HoldingCreate, db: Session = Depends(get_db)):
    # Verify user exists
    user = db.query(models.User).filter(models.User.user_id == user_id).first()
    if not user:
         raise HTTPException(status_code=404, detail="User not found")

    # Fetch real-time price using yfinance
    ticker = yf.Ticker(holding.symbol)
    try:
        current_price = ticker.fast_info['lastPrice']
    except Exception:
        # Fallback if the ticker is invalid or fast_info fails
        current_price = holding.average_buy_price
    
    new_holding = models.Holding(
        **holding.model_dump(),
        user_id=user_id,
        current_price=current_price
    )
    db.add(new_holding)
    db.commit()
    db.refresh(new_holding)
    return new_holding


@app.get("/users/{user_id}/holdings/", response_model=List[schemas.Holding])
def read_holdings(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.user_id == user_id).first()
    if not user:
         raise HTTPException(status_code=404, detail="User not found")
         
    holdings = db.query(models.Holding).filter(models.Holding.user_id == user_id).all()
    
    # Optionally, we could update real-time prices here or in a background task
    # For MVP context request, we return current DB state.
    return holdings

@app.get("/users/{user_id}/portfolio/summary", response_model=schemas.PortfolioSummary)
def get_portfolio_summary(user_id: int, db: Session = Depends(get_db)):
    holdings = db.query(models.Holding).filter(models.Holding.user_id == user_id).all()
    wallet = db.query(models.Wallet).filter(models.Wallet.user_id == user_id).first()
    
    total_invested = sum(h.quantity * h.average_buy_price for h in holdings)
    total_value = sum(h.quantity * h.current_price for h in holdings)
    
    profit_loss_abs = total_value - total_invested
    profit_loss_pct = (profit_loss_abs / total_invested * 100) if total_invested > 0 else 0.0
    
    return schemas.PortfolioSummary(
        total_value=total_value,
        total_profit_loss_abs=profit_loss_abs,
        total_profit_loss_pct=profit_loss_pct,
        cash_balance=wallet.available_cash if wallet else 0.0
    )
