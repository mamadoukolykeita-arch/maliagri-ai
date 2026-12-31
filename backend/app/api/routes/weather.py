from fastapi import APIRouter, HTTPException, Query

from app.services.weather_service import weather_service

router = APIRouter()


@router.get("/{region}")
async def get_region_weather(region: str, live: bool = Query(True, description="Utiliser les données météo en direct (Open-Meteo, repli MET Norway) quand disponibles")):
    try:
        return weather_service.get_weather_for_region(region, live=live)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
