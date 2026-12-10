from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field

# Пользователи
class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None

class UserLogin(BaseModel):
    username: str
    password: str

class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None

class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    first_name: Optional[str]
    last_name: Optional[str]
    phone: Optional[str]
    role: str
    is_active: bool
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)

# Токены
class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class TokenRefreshRequest(BaseModel):
    refresh_token: str

# Залы
class HallCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = None
    capacity: int = Field(..., ge=1, le=500)
    address: Optional[str] = None
    phone: Optional[str] = None

class HallUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    capacity: Optional[int] = Field(None, ge=1, le=500)
    address: Optional[str] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None

class HallOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    capacity: int
    address: Optional[str]
    phone: Optional[str]
    is_active: bool
    model_config = ConfigDict(from_attributes=True)

# Тренировки
class TrainingCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=150)
    description: Optional[str] = None
    trainer_id: Optional[int] = None
    hall_id: int
    start_time: datetime
    end_time: datetime
    max_participants: int = Field(..., ge=1, le=200)
    price: float = Field(..., ge=0)
    training_type: str = Field("group", pattern="^(group|individual)$")

class TrainingUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    trainer_id: Optional[int] = None
    hall_id: Optional[int] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    max_participants: Optional[int] = Field(None, ge=1, le=200)
    price: Optional[float] = Field(None, ge=0)
    training_type: Optional[str] = None
    is_active: Optional[bool] = None

class TrainingOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    trainer_id: Optional[int]
    hall_id: int
    start_time: datetime
    end_time: datetime
    max_participants: int
    price: float
    training_type: str
    is_active: bool
    model_config = ConfigDict(from_attributes=True)

class TrainingWithSeats(TrainingOut):
    free_seats: int

# Брони
class BookingCreate(BaseModel):
    training_id: int

class BookingOut(BaseModel):
    id: int
    user_id: int
    training_id: int
    booking_time: datetime
    status: str
    payment_status: str
    model_config = ConfigDict(from_attributes=True)

# Абонементы
class SubscriptionCreate(BaseModel):
    type: str = Field(..., pattern="^(monthly|yearly|single)$")
    visits: Optional[int] = Field(None, ge=1, le=1000)

class SubscriptionOut(BaseModel):
    id: int
    user_id: int
    type: str
    start_date: datetime
    end_date: datetime
    visits_left: Optional[int]
    is_active: bool
    model_config = ConfigDict(from_attributes=True)