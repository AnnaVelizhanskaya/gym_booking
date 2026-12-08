from app.database import SessionLocal, engine, Base
from app.models import User
from app.security import hash_password

def main():
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        if db.query(User).filter(User.username == "admin").first():
            print("admin уже существует")
            return
        admin = User(
            username="admin",
            email="admin@gym.local",
            password_hash=hash_password("admin123"),
            role="admin",
        )
        db.add(admin)
        db.commit()
        print("Создан admin / admin123")
    finally:
        db.close()

if __name__ == "__main__":
    main()