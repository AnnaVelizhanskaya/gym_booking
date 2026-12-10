from datetime import datetime, timezone, timedelta
from app.routers.bookings import _as_aware
from app.routers.trainings import _seats_left
from app.models import Training, Booking

def test_as_aware_naive():
    naive = datetime(2026, 1, 1, 12, 0, 0)
    aware = _as_aware(naive)
    assert aware.tzinfo == timezone.utc

def test_as_aware_already_aware():
    aware = datetime(2026, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
    result = _as_aware(aware)
    assert result == aware

def test_seats_left_empty(db_session):
    hall_id = 1
    t = Training(hall_id=hall_id, start_time=datetime.now(timezone.utc), end_time=datetime.now(timezone.utc), max_participants=10, title="Test")
    db_session.add(t)
    db_session.commit()
    assert _seats_left(t, db_session) == 10

def test_seats_left_with_bookings(db_session):
    t = Training(hall_id=1, start_time=datetime.now(timezone.utc), end_time=datetime.now(timezone.utc), max_participants=10, title="Test")
    db_session.add(t)
    db_session.commit()
    b = Booking(user_id=1, training_id=t.id, status="active")
    db_session.add(b)
    db_session.commit()
    assert _seats_left(t, db_session) == 9

def test_seats_left_overbooked(db_session):
    t = Training(hall_id=1, start_time=datetime.now(timezone.utc), end_time=datetime.now(timezone.utc), max_participants=1, title="Test")
    db_session.add(t)
    db_session.commit()
    b1 = Booking(user_id=1, training_id=t.id, status="active")
    b2 = Booking(user_id=2, training_id=t.id, status="active")
    db_session.add_all([b1, b2])
    db_session.commit()
    assert _seats_left(t, db_session) == 0 # Не уходит в минус