from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_admin, get_current_trainer_or_admin
from app.models import Booking, GymHall, Training, User
from app.schemas import TrainingCreate, TrainingOut, TrainingUpdate, TrainingWithSeats

router = APIRouter(prefix="/api/trainings", tags=["Trainings"])

def _seats_left(training: Training, db: Session) -> int:
    booked = db.query(func.count(Booking.id)).filter(
        Booking.training_id == training.id, Booking.status == "active"
    ).scalar() or 0
    return max(training.max_participants - booked, 0)

def _with_seats(training: Training, db: Session) -> TrainingWithSeats:
    base = TrainingOut.model_validate(training).model_dump()
    return TrainingWithSeats(**base, free_seats=_seats_left(training, db))

@router.get("", response_model=List[TrainingWithSeats])
def list_trainings(hall_id: Optional[int] = None, only_active: bool = True, db: Session = Depends(get_db)):
    query = db.query(Training)
    if only_active:
        query = query.filter(Training.is_active == True)
    if hall_id is not None:
        query = query.filter(Training.hall_id == hall_id)
    trainings = query.order_by(Training.start_time).all()
    return [_with_seats(t, db) for t in trainings]

@router.get("/{training_id}", response_model=TrainingWithSeats)
def get_training(training_id: int, db: Session = Depends(get_db)):
    t = db.query(Training).filter(Training.id == training_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="Тренировка не найдена")
    return _with_seats(t, db)

@router.post("", response_model=TrainingWithSeats, status_code=201)
def create_training(data: TrainingCreate, current_user: User = Depends(get_current_trainer_or_admin), db: Session = Depends(get_db)):
    if data.end_time <= data.start_time:
        raise HTTPException(status_code=400, detail="Время окончания должно быть позже начала")
    trainer_id = current_user.id if current_user.role == "trainer" else data.trainer_id
    training = Training(**{**data.model_dump(), "trainer_id": trainer_id})
    db.add(training)
    db.commit()
    db.refresh(training)
    return _with_seats(training, db)

@router.put("/{training_id}", response_model=TrainingWithSeats)
def update_training(training_id: int, data: TrainingUpdate, current_user: User = Depends(get_current_trainer_or_admin), db: Session = Depends(get_db)):
    t = db.query(Training).filter(Training.id == training_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="Тренировка не найдена")
    if current_user.role == "trainer" and t.trainer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Тренер может редактировать только свои тренировки")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(t, field, value)
    db.commit()
    db.refresh(t)
    return _with_seats(t, db)

@router.delete("/{training_id}", status_code=204)
def delete_training(training_id: int, _admin: User = Depends(get_current_admin), db: Session = Depends(get_db)):
    t = db.query(Training).filter(Training.id == training_id).first()
    if not t:
        raise HTTPException(status_code=404, detail="Тренировка не найдена")
    db.delete(t)
    db.commit()