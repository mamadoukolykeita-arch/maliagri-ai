from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from app.services import alert_service, data_store

router = APIRouter()


class SmsSubscribe(BaseModel):
    phone: str = Field(..., min_length=8, max_length=20)
    region: str
    alert_types: list[str] = Field(default_factory=lambda: ["meteo", "calendrier", "phytosanitaire"])
    consent: bool = False


class SmsSend(BaseModel):
    phone: str
    region: str


@router.get("/alerts")
async def get_alerts(region: str = Query("Sikasso"), live: bool = Query(False)):
    try:
        return alert_service.alerts_for_region(region, live=live)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/sms/status")
async def get_sms_status():
    return alert_service.sms_status()


@router.post("/sms/subscribe", status_code=201)
async def subscribe_sms(payload: SmsSubscribe):
    if not payload.consent:
        raise HTTPException(status_code=400, detail="Consentement explicite requis pour recevoir des SMS")
    regions = {r["name"] for r in data_store.regions()}
    if payload.region not in regions:
        raise HTTPException(status_code=400, detail="Région inconnue")
    try:
        phone = alert_service.normalize_phone(payload.phone)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    alert_types = [t for t in payload.alert_types if t in {"meteo", "calendrier", "phytosanitaire", "marches"}] or ["meteo"]
    data_store.add_sms_subscriber(phone, payload.region, alert_types)
    return {"status": "subscribed", "phone": phone, "region": payload.region,
            "alert_types": alert_types, **alert_service.sms_status()}


@router.get("/sms/subscribers")
async def list_subscribers():
    return data_store.sms_subscribers()


@router.delete("/sms/subscribe")
async def unsubscribe_sms(payload: SmsSubscribe):
    try:
        phone = alert_service.normalize_phone(payload.phone)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if not data_store.remove_sms_subscriber(phone):
        raise HTTPException(status_code=404, detail="Abonné introuvable")
    return {"status": "unsubscribed", "phone": phone}


@router.post("/sms/send")
async def send_sms_alert(payload: SmsSend):
    """Envoie une alerte SMS si un fournisseur est configuré, sinon renvoie un aperçu honnête."""
    try:
        phone = alert_service.normalize_phone(payload.phone)
        data = alert_service.alerts_for_region(payload.region)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    body = alert_service.sms_preview(payload.region, data["alerts"])
    return alert_service.send_sms(phone, body)
