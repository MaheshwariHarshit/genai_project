# FILE: src/app/api/auth.py
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.db import models
from app.core.security import verify_password, create_password_hash, create_access_token

router = APIRouter()

class LoginReq(BaseModel):
    username: str
    password: str

class TokenResp(BaseModel):
    access_token: str
    token_type: str = 'bearer'

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post('/create-demo-user')
def create_demo_user(db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.username == 'manager').first():
        return {'ok': True}
    user = models.User(username='manager', hashed_password=create_password_hash('password'), role='manager', full_name='Demo Manager')
    db.add(user); db.commit()
    return {'ok': True}

@router.post('/login', response_model=TokenResp)
def login(payload: LoginReq, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == payload.username).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid credentials')
    token = create_access_token({'sub': payload.username, 'role': user.role})
    db.add(models.AuditLog(actor=payload.username, action='login', payload={'success': True}))
    db.commit()
    return {'access_token': token}
