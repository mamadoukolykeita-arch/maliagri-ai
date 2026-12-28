from fastapi import APIRouter, Query

from app.services import data_store

router = APIRouter()


@router.get("")
async def get_market_prices(
    region: str | None = Query(None),
    crop: str | None = Query(None),
):
    ref = data_store.reference()
    rows = data_store.market_prices(region=region, crop=crop)
    return {
        "count": len(rows),
        "regions": [r["name"] for r in ref["regions"]],
        "crops": [c["name"] for c in ref["crops"]],
        "prices": rows,
        "source_note": "Prix producteurs indicatifs de planification, datés ; vérifier le cours du jour au marché local avant toute vente.",
        "confidence": {"level": "Indicative", "basis": "Référentiel de planification SENEKELA IA (pas un relevé officiel en direct)"},
        "agent_referral": "Pour une vente importante, confirmer les cours auprès d'une coopérative ou d'un agent agricole local.",
    }
