from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import models, schemas
from app.database import SessionLocal

router = APIRouter()

# -------- DB Dependency --------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -------- HEALTH CHECK --------
@router.get("/health")
def health():
    return {"status": "ok"}


# -------- CREATE USER --------
@router.post("/users", response_model=schemas.UserResponse)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):

    # Validate role
    if user.role not in ["admin", "analyst", "viewer"]:
        raise HTTPException(status_code=400, detail="Invalid role")

    # Check duplicate email
    existing = db.query(models.User).filter(models.User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")

    db_user = models.User(
        name=user.name,
        email=user.email,
        role=user.role
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


# -------- GET USERS (Pagination) --------
@router.get("/users", response_model=list[schemas.UserResponse])
def get_users(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return db.query(models.User).offset(skip).limit(limit).all()


# -------- CREATE TRANSACTION --------
@router.post("/transactions", response_model=schemas.TransactionResponse)
def create_transaction(txn: schemas.TransactionCreate, db: Session = Depends(get_db)):

    # Validate type
    if txn.type not in ["income", "expense"]:
        raise HTTPException(status_code=400, detail="Invalid transaction type")

    # Check user exists
    user = db.query(models.User).filter(models.User.id == txn.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db_txn = models.Transaction(
        amount=txn.amount,
        type=txn.type,
        category=txn.category,
        user_id=txn.user_id
    )

    db.add(db_txn)
    db.commit()
    db.refresh(db_txn)
    return db_txn


# -------- GET TRANSACTIONS (Pagination) --------
@router.get("/transactions", response_model=list[schemas.TransactionResponse])
def get_transactions(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    return db.query(models.Transaction).offset(skip).limit(limit).all()


# -------- SEARCH TRANSACTIONS --------
@router.get("/transactions/search", response_model=list[schemas.TransactionResponse])
def search_transactions(category: str, db: Session = Depends(get_db)):
    return db.query(models.Transaction).filter(
        models.Transaction.category == category
    ).all()