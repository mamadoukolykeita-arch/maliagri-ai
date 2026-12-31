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
    real = [r for r in rows if "Réel" in str(r.get("confidence", "")) or "observ" in str(r.get("source", "")).lower()]
    indicative = len(rows) - len(real)
    basis = (
        f"{len(real)} relevé(s) réel(s) observés (WFP/PAM VAM Mali) + {indicative} estimation(s) indicative(s) pour les combinaisons non couvertes."
        if real else
        "Estimations indicatives de planification (pas un relevé officiel en direct)."
    )
    return {
        "count": len(rows),
        "real_count": len(real),
        "indicative_count": indicative,
        "regions": [r["name"] for r in ref["regions"]],
        "crops": [c["name"] for c in ref["crops"]],
        "prices": rows,
        "source_note": "Les lignes marquées « Réel (observé) » proviennent des relevés WFP (PAM) VAM Food Prices Mali (data.humdata.org). Les autres sont des estimations indicatives : vérifier le cours du jour au marché local avant toute vente.",
        "confidence": {"level": "Mixte" if real and indicative else ("Réel (observé)" if real else "Indicatif"), "basis": basis},
        "agent_referral": "Pour une vente importante, confirmer les cours auprès d'une coopérative ou d'un agent agricole local.",
    }
