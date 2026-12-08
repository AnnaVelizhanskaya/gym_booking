from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_admin
from app.models import GymHall, User
from app.schemas import HallCreate, HallOut, HallUpdate

router = APIRouter(prefix="/api/halls", tags=["Halls"])

@router.get("", response_model=List[HallOut])
def list_halls(db: Session = Depends(get_db)):
    return db.query(GymHall).all()

@router.get("/{hall_id}", response_model=HallOut)
def get_hall(hall_id: int, db: Session = Depends(get_db)):
    hall = db.query(GymHall).filter(GymHall.id == hall_id).first()
    if not hall:
        raise HTTPException(status_code=404, detail="Зал не найден")
    return hall

@router.post("", response_model=HallOut, status_code=201)
def create_hall(data: HallCreate, _admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    hall = GymHall(**data.model_dump())
    db.add(hall)
    db.commit()
    db.refresh(hall)
    return hall

@router.put("/{hall_id}", response_model=HallOut)
def update_hall(hall_id: int, data: HallUpdate, _admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    hall = db.query(GymHall).filter(GymHall.id == hall_id).first()
    if not hall:
        raise HTTPException(status_code=404, detail="Зал не найден")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(hall, field, value)
    db.commit()
    db.refresh(hall)
    return hall

@router.delete("/{hall_id}", status_code=204)
def delete_hall(hall_id: int, _admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    hall = db.query(GymHall).filter(GymHall.id == hall_id).first()
    if not hall:
        raise HTTPException(status_code=404, detail="Зал не найден")
    db.delete(hall)
    db.commit()