from datetime import datetime, timedelta, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from app.models import Booking, Subscription, Training, User
from app.schemas import BookingCreate, BookingOut

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])

def _as_aware(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt

def _has_active_subscription(user_id: int, db: Session) -> bool:
    now = datetime.now(timezone.utc)
    subs = db.query(Subscription).filter(Subscription.user_id == user_id, Subscription.is_active == True).all()
    for sub in subs:
        if _as_aware(sub.start_date) <= now <= _as_aware(sub.end_date):
            return True
    return False

@router.post("", response_model=BookingOut, status_code=201)
def create_booking(data: BookingCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    training = db.query(Training).filter(Training.id == data.training_id).first()
    if not training or not training.is_active:
        raise HTTPException(status_code=404, detail="Тренировка не найдена или отменена")
    
    if _as_aware(training.start_time) <= datetime.now(timezone.utc) + timedelta(hours=1):
        raise HTTPException(status_code=400, detail="Бронирование закрыто (менее 1 часа до начала)")
    
    existing = db.query(Booking).filter(Booking.user_id == current_user.id, Booking.training_id == training.id, Booking.status == "active").first()
    if existing:
        raise HTTPException(status_code=400, detail="У вас уже есть бронь на эту тренировку")
    
    booked = db.query(func.count(Booking.id)).filter(Booking.training_id == training.id, Booking.status == "active").scalar() or 0
    if booked >= training.max_participants:
        raise HTTPException(status_code=400, detail="Мест нет")
    
    payment_status = "pending"
    if _has_active_subscription(current_user.id, db):
        payment_status = "covered_by_subscription"
    elif training.price == 0:
        payment_status = "paid"
        
    booking = Booking(user_id=current_user.id, training_id=training.id, payment_status=payment_status)
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking

@router.get("/my", response_model=List[BookingOut])
def my_bookings(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Booking).filter(Booking.user_id == current_user.id).order_by(Booking.booking_time.desc()).all()

@router.delete("/{booking_id}", status_code=204)
def cancel_booking(booking_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Бронь не найдена")
    if booking.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Нельзя отменить чужую бронь")
    if booking.status != "active":
        raise HTTPException(status_code=400, detail="Бронь уже неактивна")
    booking.status = "cancelled"
    db.commit()