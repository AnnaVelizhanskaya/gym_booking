from datetime import datetime, timedelta, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from app.models import Subscription, User
from app.schemas import SubscriptionCreate, SubscriptionOut

router = APIRouter(prefix="/api/subscriptions", tags=["Subscriptions"])

DURATION = {"monthly": timedelta(days=30), "yearly": timedelta(days=365), "single": timedelta(days=1)}

@router.post("", response_model=SubscriptionOut, status_code=201)
def create_subscription(data: SubscriptionCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if data.type == "single" and not data.visits:
        raise HTTPException(status_code=400, detail="Для разового абонемента укажите visits")
        
    now = datetime.now(timezone.utc)
    sub = Subscription(
        user_id=current_user.id,
        type=data.type,
        start_date=now,
        end_date=now + DURATION[data.type],
        visits_left=data.visits if data.type == "single" else None
    )
    db.add(sub)
    db.commit()
    db.refresh(sub)
    return sub

@router.get("/my", response_model=List[SubscriptionOut])
def my_subscriptions(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Subscription).filter(Subscription.user_id == current_user.id).order_by(Subscription.start_date.desc()).all()