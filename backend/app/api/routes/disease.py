from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from app.services.disease_detector import disease_detector
from app.services.leaf_scanner import leaf_scanner

router = APIRouter()


class DiagnosisRequest(BaseModel):
    sample_id: Optional[str] = None
    crop: Optional[str] = None
    symptoms: Optional[list[str]] = None


def _run(sample_id, crop, symptoms, content=None):
    try:
        return disease_detector.analyze_image(
            image_bytes=content, sample_id=sample_id, crop=crop, symptoms=symptoms
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/analyze")
async def analyze_crop_disease(
    sample_id: Optional[str] = Form(None),
    crop: Optional[str] = Form(None),
    symptoms: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
):
    """Scan feuille (photo) + symptômes optionnels. Photo analysée par OpenCV + modèle entraîné."""
    content = None
    if file is not None:
        if file.size and file.size > 8 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Image trop volumineuse (maximum 8 Mo)")
        content = await file.read()
    symptom_list = [s.strip() for s in (symptoms or "").split(",") if s.strip()] or None
    return _run(sample_id, crop, symptom_list, content)


@router.post("/diagnose")
async def diagnose_from_symptoms(request: DiagnosisRequest):
    """Diagnostic JSON à partir des symptômes observés."""
    return _run(request.sample_id, request.crop, request.symptoms)


@router.get("/model")
async def scan_model_info():
    """Infos sur le modèle de scan de feuille."""
    return leaf_scanner.model_info()
