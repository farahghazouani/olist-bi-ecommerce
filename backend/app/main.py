# backend/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import kpi, ml
from app.routers import chat


app = FastAPI(title="Olist BI Platform API", version="1.0.0")

# CORS : autorise ton futur frontend React (sur un port différent) à appeler cette API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # ports Vite/React classiques
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(kpi.router, prefix="/api/kpi", tags=["KPI"])
app.include_router(ml.router, prefix="/api/ml", tags=["Machine Learning"])
app.include_router(chat.router, prefix="/api/chat", tags=["Chatbot"])

@app.get("/")
def root():
    return {"message": "Olist BI Platform API", "status": "running"}