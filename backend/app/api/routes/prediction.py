from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.ml_engine import engine
from app.services import data_store

router = APIRouter()


class PredictionRequest(BaseModel):
    region: str = "Sikasso"
    soil: str = "Argilo-limoneux"
    area_ha: float = Field(2.0, gt=0, le=1000)
    budget_fcfa: float = Field(500000, ge=0, le=1_000_000_000)
    season: str = "Hivernage (Saison des pluies)"


@router.post("/predict")
async def predict_crop(request: PredictionRequest):
    try:
        return engine.predict(
            region=request.region,
            soil=request.soil,
            area_ha=request.area_ha,
            budget_fcfa=request.budget_fcfa,
            season=request.season,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/regions")
async def get_regions():
    return [r["name"] for r in data_store.regions()]


@router.get("/soils")
async def get_soils():
    return [s["name"] for s in data_store.soils()]


@router.get("/seasons")
async def get_seasons():
    return data_store.reference()["seasons"]
