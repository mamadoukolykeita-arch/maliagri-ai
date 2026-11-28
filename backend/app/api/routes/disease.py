from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from typing import Optional
from pydantic import BaseModel
from app.services.disease_detector import disease_detector

router = APIRouter()

class SampleDiseaseRequest(BaseModel):
    sample_id: Optional[str] = "chenille_legionnaire"

@router.post("/analyze")
async def analyze_crop_disease(
    sample_id: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None)
):
    try:
        content = await file.read() if file else None
        res = disease_detector.analyze_image(image_bytes=content, sample_id=sample_id)
        return res
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
