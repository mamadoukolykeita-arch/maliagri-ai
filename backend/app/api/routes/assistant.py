from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services import data_store
from app.services.rag_assistant import rag_assistant

router = APIRouter()


class AskRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=600)
    region: str | None = None


@router.post("/ask")
async def ask_assistant(payload: AskRequest):
    try:
        return rag_assistant.ask(payload.question, payload.region)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/documents")
async def list_documents():
    return data_store.documents()
