# backend/app/routers/chat.py
from fastapi import APIRouter
from pydantic import BaseModel
from app.agent.agent import run_agent

router = APIRouter()

class ChatRequest(BaseModel):
    message: str

@router.post("/message")
def chat(request: ChatRequest):
    reply = run_agent(request.message)
    return {"reply": reply}