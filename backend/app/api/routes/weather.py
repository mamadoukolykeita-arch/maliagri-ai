from fastapi import APIRouter
from app.services.weather_service import weather_service

router = APIRouter()

@router.get("/{region}")
async def get_region_weather(region: str):
    return weather_service.get_weather_for_region(region)
