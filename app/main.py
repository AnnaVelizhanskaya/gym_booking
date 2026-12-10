from fastapi import FastAPI
from fastapi_swagger import patch_fastapi
from app.database import Base, engine
from app.routers import auth, bookings, halls, subscriptions, trainings, users

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Gym Booking API", version="1.0.0", docs_url=None, redoc_url=None, swagger_ui_oauth2_redirect_url=None)

patch_fastapi(app)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(halls.router)
app.include_router(trainings.router)
app.include_router(bookings.router)
app.include_router(subscriptions.router)

@app.get("/")
def root():
    return {"message": "Gym Booking API", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "healthy"}