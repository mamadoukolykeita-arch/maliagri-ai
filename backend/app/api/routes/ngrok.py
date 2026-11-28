# backend/app/api/routes/ngrok.py
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
from app.services.ngrok_service import ngrok_service

router = APIRouter()

class StartTunnelRequest(BaseModel):
    port: Optional[int] = 5173
    auth_token: Optional[str] = None

@router.get("/tunnel")
async def get_tunnel_status():
    """Récupère l'URL du tunnel Ngrok actif et génère un QR Code."""
    url = ngrok_service.get_active_tunnel()
    qr_code = ngrok_service.generate_qr_base64(url) if url else None
    return {
        "active": url is not None,
        "url": url,
        "qr_code": qr_code,
        "target_port": 5173
    }

@router.post("/start")
async def start_tunnel(request: StartTunnelRequest):
    """Démarre le tunnel Ngrok et retourne le lien public avec QR Code."""
    res = ngrok_service.start_tunnel(port=request.port, auth_token=request.auth_token)
    if "error" in res:
        raise HTTPException(status_code=500, detail=res["error"])
    
    url = res.get("url")
    qr_code = ngrok_service.generate_qr_base64(url) if url else None
    return {
        "active": True,
        "url": url,
        "qr_code": qr_code,
        "status": res.get("status")
    }
