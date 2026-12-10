from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.schemas import UserOut, UserUpdate
from fastapi import APIRouter, Depends, HTTPException

router = APIRouter(prefix="/api/users", tags=["Users"])

@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.put("/me", response_model=UserOut)
def update_me(
        data: UserUpdate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)):
    if data.email and data.email != current_user.email:
        existing_user = db.query(User).filter(User.email == data.email).first()
        if existing_user:
            raise HTTPException(
                status_code=400, 
                detail="Этот email уже занят другим пользователем")
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return current_user
