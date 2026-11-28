from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.services.ml_engine import engine

router = APIRouter()

class PredictionRequest(BaseModel):
    region: str = "Sikasso"
    soil: str = "Argilo-limoneux"
    area_ha: float = 2.0
    budget_fcfa: float = 500000
    season: str = "Hivernage (Saison des pluies)"

@router.post("/predict")
async def predict_crop(request: PredictionRequest):
    try:
        res = engine.predict(
            region=request.region,
            soil=request.soil,
            area_ha=request.area_ha,
            budget_fcfa=request.budget_fcfa,
            season=request.season
        )
        return res
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/regions")
async def get_regions():
    return [
        "Sikasso", "Ségou", "Koulikoro", "Kayes", "Mopti", 
        "Tombouctou", "Gao", "Kidal", "Bamako", "Ménaka"
    ]

@router.get("/soils")
async def get_soils():
    return ["Argileux", "Sablonneux", "Limoneux", "Argilo-limoneux", "Ferrugineux"]
