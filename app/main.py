from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.routers import auth, user_router

app = FastAPI()

# 🔥 CORS (ESTO TE FALTA)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # desarrollo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Crear tablas
Base.metadata.create_all(bind=engine)

# Routers
app.include_router(auth.router)
app.include_router(user_router.router)

@app.get("/")
def root():
    return {"message": "API funcionando"}