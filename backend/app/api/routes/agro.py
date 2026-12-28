from fastapi import APIRouter, HTTPException, Query, Response
from pydantic import BaseModel, Field

from app.services import data_store

router = APIRouter()


class SavedAnalysis(BaseModel):
    region: str
    soil: str
    area_ha: float = Field(gt=0, le=1000)
    budget_fcfa: float = Field(ge=0, le=1_000_000_000)
    season: str
    recommended_crop: str
    compatibility_score: int = Field(ge=0, le=100)
    estimated_net_profit_fcfa: float


def _validate_saved(payload: SavedAnalysis) -> dict:
    ref = data_store.reference()
    if payload.region not in {r["name"] for r in ref["regions"]}:
        raise HTTPException(status_code=400, detail="Région inconnue")
    if payload.soil not in {s["name"] for s in ref["soils"]}:
        raise HTTPException(status_code=400, detail="Type de sol inconnu")
    if payload.season not in ref["seasons"]:
        raise HTTPException(status_code=400, detail="Saison inconnue")
    if payload.recommended_crop not in {c["name"] for c in ref["crops"]}:
        raise HTTPException(status_code=400, detail="Culture inconnue")
    return payload.model_dump()


@router.get("/reference")
async def get_reference():
    return data_store.reference()


@router.get("/analyses/export.csv")
async def export_analyses_csv():
    content = data_store.analyses_csv()
    return Response(
        content=content.encode("utf-8-sig"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="senekela-analyses.csv"'},
    )


@router.get("/analyses")
async def get_analyses(limit: int = Query(20, ge=1, le=100)):
    return data_store.list_analyses(limit)


@router.post("/analyses", status_code=201)
async def save_analysis(payload: SavedAnalysis):
    try:
        analysis_id = data_store.save_analysis(_validate_saved(payload))
        return {"id": analysis_id, "status": "saved"}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.delete("/analyses/{analysis_id}")
async def delete_analysis(analysis_id: int):
    if not data_store.delete_analysis(analysis_id):
        raise HTTPException(status_code=404, detail="Analyse introuvable")
    return {"status": "deleted"}
