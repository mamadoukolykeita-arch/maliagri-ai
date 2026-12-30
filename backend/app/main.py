# backend/app/main.py
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
import uvicorn
from dotenv import load_dotenv
import json
import os
from pathlib import Path

from app.api.routes import prediction, disease, weather, agro, assistant, markets, alerts
from app.api.middleware.cors import setup_cors
from app.services.leaf_scanner import leaf_scanner

load_dotenv()

STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")
INDEX_HTML = os.path.join(STATIC_DIR, "index.html")

app = FastAPI(
    title="SENEKELA IA",
    description="Assistant agronomique du Mali : référentiel vérifié, recommandations explicables, scan feuille OpenCV, RAG documentaire, calendriers, alertes et prix des marchés.",
    version="6.0.0"
)

# Configuration CORS
setup_cors(app)

# Inclusion des routes
app.include_router(agro.router, prefix="/api", tags=["Référentiel & Historique"])
app.include_router(prediction.router, prefix="/api/prediction", tags=["Recommandation"])
app.include_router(disease.router, prefix="/api/disease", tags=["Diagnostic phytosanitaire"])
app.include_router(weather.router, prefix="/api/weather", tags=["Climatologie"])
app.include_router(assistant.router, prefix="/api/assistant", tags=["Assistant documentaire RAG"])
app.include_router(markets.router, prefix="/api/markets", tags=["Prix des marchés"])
app.include_router(alerts.router, prefix="/api", tags=["Alertes & SMS"])

@app.get("/")
async def root():
    if os.path.isfile(INDEX_HTML):
        return FileResponse(INDEX_HTML)
    return {
        "message": "Bienvenue sur SENEKELA IA",
        "version": "6.0.0",
        "status": "online",
        "reference": "/api/reference"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "SENEKELA IA", "version": "6.0.0"}


@app.get("/api/models")
async def models_info():
    """Métriques réelles et honnêtes des modèles entraînés (données synthétiques calibrées)."""
    report_path = Path(__file__).resolve().parents[1] / "models_trained" / "training_report.json"
    report = {}
    if report_path.is_file():
        try:
            report = json.loads(report_path.read_text(encoding="utf-8"))
        except Exception:
            report = {}
    models = report.get("models", {})
    leaf = leaf_scanner.model_info()
    return {
        "version": report.get("version", "6.0.0"),
        "methodology": report.get("methodology"),
        "honesty_note": report.get("honesty_note"),
        "leaf_disease": {
            **(models.get("leaf_disease", {})),
            "available": leaf.get("available", False),
            "classes": leaf.get("classes", []),
            "error": leaf.get("error"),
        },
        "crop_type": models.get("crop_type", {}),
        "crop_yield": models.get("crop_yield", {}),
        "agro_scaler": models.get("agro_scaler", {}),
    }


@app.get("/{full_path:path}", include_in_schema=False)
async def frontend_files(full_path: str):
    """Sert le frontend React compilé (une seule URL pour l'API et l'interface)."""
    if not os.path.isdir(STATIC_DIR):
        raise HTTPException(status_code=404, detail="Frontend non compilé")
    candidate = os.path.abspath(os.path.join(STATIC_DIR, full_path))
    if candidate.startswith(STATIC_DIR) and os.path.isfile(candidate):
        return FileResponse(candidate)
    return FileResponse(INDEX_HTML)


if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=True
    )