import pytest
from pydantic import ValidationError
from datetime import datetime, timezone, timedelta
from app.schemas import UserRegister, UserLogin, HallCreate, TrainingCreate, SubscriptionCreate, BookingCreate

def test_user_register_valid():
    data = UserRegister(username="test", email="test@test.com", password="password123")
    assert data.username == "test"

def test_user_register_short_username():
    with pytest.raises(ValidationError):
        UserRegister(username="ab", email="test@test.com", password="password123")

def test_user_register_short_password():
    with pytest.raises(ValidationError):
        UserRegister(username="test", email="test@test.com", password="123")

def test_user_register_invalid_email():
    with pytest.raises(ValidationError):
        UserRegister(username="test", email="not-an-email", password="password123")

def test_hall_create_valid():
    data = HallCreate(name="Зал 1", capacity=20)
    assert data.capacity == 20

def test_hall_create_negative_capacity():
    with pytest.raises(ValidationError):
        HallCreate(name="Зал 1", capacity=-5)

def test_hall_create_zero_capacity():
    with pytest.raises(ValidationError):
        HallCreate(name="Зал 1", capacity=0)

def test_hall_create_too_large_capacity():
    with pytest.raises(ValidationError):
        HallCreate(name="Зал 1", capacity=501)

def test_training_create_valid():
    now = datetime.now(timezone.utc)
    data = TrainingCreate(
        title="Йога", hall_id=1, start_time=now, end_time=now + timedelta(hours=1),
        max_participants=10, price=500, training_type="group"
    )
    assert data.price == 500

def test_training_create_negative_price():
    now = datetime.now(timezone.utc)
    with pytest.raises(ValidationError):
        TrainingCreate(title="Йога", hall_id=1, start_time=now, end_time=now + timedelta(hours=1), max_participants=10, price=-100, training_type="group")

def test_training_create_invalid_type():
    now = datetime.now(timezone.utc)
    with pytest.raises(ValidationError):
        TrainingCreate(title="Йога", hall_id=1, start_time=now, end_time=now + timedelta(hours=1), max_participants=10, price=500, training_type="invalid_type")

def test_subscription_create_monthly():
    data = SubscriptionCreate(type="monthly")
    assert data.type == "monthly"

def test_subscription_create_single_valid():
    data = SubscriptionCreate(type="single", visits=10)
    assert data.visits == 10

def test_subscription_create_single_negative_visits():
    with pytest.raises(ValidationError):
        SubscriptionCreate(type="single", visits=-1)

def test_subscription_create_invalid_type():
    with pytest.raises(ValidationError):
        SubscriptionCreate(type="weekly")