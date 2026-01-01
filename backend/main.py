# backend/main.py
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .models import ChatRequest, ChatResponse
from .qa_engine import load_knowledge, init_model, answer_question

app = FastAPI(title="Travel Quotation AI Backend")

# Allow frontend (Streamlit) to call this API from another port/origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for development; tighten for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    base_dir = Path(__file__).parent
    load_knowledge(base_dir)
    init_model()


@app.get("/")
def read_root():
    return {"status": "ok", "message": "Travel Quotation AI backend is running."}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Accepts full conversation history and returns the assistant's next reply.
    """
    try:
        reply = answer_question(request.messages)
        return ChatResponse(reply=reply)
    except Exception as e:
        # Simple error handling; you can log 'e' in real apps
        raise HTTPException(status_code=500, detail=str(e))