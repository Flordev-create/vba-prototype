from fastapi import FastAPI

from app.database import engine, Base
from app import models
from app.users import router as users_router
from app.groups import router as groups_router

from app.contributions import router as contributions_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Village Banking App API",
    description="Backend API for managing informal savings groups.",
    version="0.1.0"
)

app.include_router(users_router)
app.include_router(groups_router)
app.include_router(contributions_router)

@app.get("/")
def root():
    return {
        "message": "Village Banking App API is running."
    }