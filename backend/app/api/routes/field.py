"""API de collecte et validation de données terrain réelles (photos + relevés parcelliers)."""
from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, Field

from app.services import field_data

router = APIRouter(prefix="/field", tags=["Données terrain réelles"])


class ReviewPayload(BaseModel):
    reviewer: str = Field(..., min_length=2, max_length=120)
    token: str = ""
    decision: str = "validated"
    note: str = ""


class YieldPayload(BaseModel):
    region: str
    crop: str
    season: str
    year: int
    area_ha: float = Field(..., gt=0)
    measured_yield_kg_ha: float = Field(..., gt=0)
    measurement_method: str = Field(..., min_length=3)
    observed_date: str
    observer: str = Field(..., min_length=2)
    organization: str = ""
    consent: bool = False


@router.get("/status")
async def get_status():
    return field_data.status()


@router.get("/evaluation")
async def get_evaluation(force: bool = Query(False)):
    return field_data.evaluate_validated(force=force)


@router.get("/export")
async def export_field_bundle():
    """Télécharge le jeu terrain réel (métadonnées + photos) en ZIP réimportable."""
    from datetime import datetime, timezone
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    return Response(
        content=field_data.export_bundle(),
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="senekela_terrain_{stamp}.zip"'},
    )


@router.post("/import")
async def import_field_bundle(
    file: UploadFile = File(...),
    reviewer: str = Form(""),
    token: str = Form(""),
):
    """Réimporte une sauvegarde ZIP ; exige le jeton agronome si des données validées sont présentes."""
    try:
        return field_data.import_bundle(await file.read(), reviewer=reviewer, token=token)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.get("/photos")
async def get_photos(status: str | None = Query(None)):
    return field_data.list_photos(status)


@router.get("/photos/{photo_id}/image")
async def get_photo_image(photo_id: int):
    from fastapi.responses import FileResponse
    photo = field_data.get_photo(photo_id)
    if not photo or not photo.get("file_path"):
        raise HTTPException(status_code=404, detail="Photo introuvable")
    path = field_data.DATA_DIR / photo["file_path"]
    if not path.exists():
        raise HTTPException(status_code=404, detail="Fichier photo absent")
    return FileResponse(path, media_type="image/jpeg")


@router.post("/photos", status_code=201)
async def submit_photo(
    file: UploadFile = File(...),
    region: str = Form(...),
    crop: str = Form(...),
    label: str = Form(...),
    observed_date: str = Form(...),
    observer: str = Form(...),
    organization: str = Form(""),
    consent: bool = Form(False),
):
    try:
        return field_data.add_photo(
            image_bytes=await file.read(), region=region, crop=crop, label=label,
            observed_date=observed_date, observer=observer, organization=organization, consent=consent,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/photos/{photo_id}/review")
async def review_photo(photo_id: int, payload: ReviewPayload):
    try:
        return field_data.review_photo(
            photo_id, reviewer=payload.reviewer, token=payload.token,
            decision=payload.decision, note=payload.note,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (PermissionError, ValueError) as exc:
        raise HTTPException(status_code=403 if isinstance(exc, PermissionError) else 400, detail=str(exc)) from exc


@router.get("/yields")
async def get_yields(status: str | None = Query(None)):
    return field_data.list_yields(status)


@router.post("/yields", status_code=201)
async def submit_yield(payload: YieldPayload):
    try:
        return field_data.add_yield(**payload.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/yields/{record_id}/review")
async def review_yield(record_id: int, payload: ReviewPayload):
    try:
        return field_data.review_yield(
            record_id, reviewer=payload.reviewer, token=payload.token, decision=payload.decision,
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (PermissionError, ValueError) as exc:
        raise HTTPException(status_code=403 if isinstance(exc, PermissionError) else 400, detail=str(exc)) from exc
