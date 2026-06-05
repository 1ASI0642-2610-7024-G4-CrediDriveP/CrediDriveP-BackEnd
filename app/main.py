from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.models import *  # noqa: F401,F403 — registra modelos en metadata
from app.routers import auth, user_router, vehicle_router, loan_plan_router, loan_router, catalog_router

app = FastAPI(title="CrediDriveP API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(user_router.router)
app.include_router(vehicle_router.router)
app.include_router(loan_plan_router.router)
app.include_router(catalog_router.router)
app.include_router(loan_router.router)


@app.get("/")
def root():
    return {"message": "CrediDriveP API funcionando"}
