"""Alertes agronomiques/météo par zone et service SMS (honnête et déterministe).

Les alertes sont dérivées de la climatologie saisonnière, du calendrier cultural
et des repères phytosanitaires du référentiel SENEKELA IA. Elles ne prétendent
pas être un bulletin officiel en temps réel (Mali-Météo, ex-DNM, reste la référence).

Les SMS ne sont envoyés qu'aux abonnés ayant donné leur consentement explicite,
et uniquement si un fournisseur SMS est configuré côté serveur. Sinon l'API
renvoie un aperçu et indique clairement « SMS non configuré ».
"""
from __future__ import annotations

import os
import re
from datetime import date

import httpx

from app.services import data_store, official_sources
from app.services.weather_service import weather_service

AGENT_MSG = (
    "En cas de doute, et avant tout traitement pesticide, consultez un agent agricole "
    "ou le service phytosanitaire local (produit homologué au Mali, dose, délai avant récolte)."
)


def _alert(aid, category, severity, title, message, action, confidence_score, basis, referral=False, source_name=None):
    level = "Élevée" if confidence_score >= 80 else ("Moyenne" if confidence_score >= 60 else "Faible")
    return {
        "id": aid,
        "category": category,
        "severity": severity,
        "title": title,
        "message": message,
        "action": action,
        "source": {
            "name": source_name or "Référentiel agronomique & normales saisonnières SENEKELA IA",
            "updated": data_store.reference()["updated"],
            "official_note": "Compléter avec le bulletin de l'Agence Nationale de la Météorologie du Mali (Mali-Météo, ex-DNM) : https://malimeteo.ml/alertes/",
        },
        "confidence": {"level": level, "score": confidence_score, "basis": basis},
        "agent_referral": {"required": bool(referral or severity in ("Élevé", "Critique")), "message": AGENT_MSG},
    }


def alerts_for_region(region: str, live: bool = False) -> dict:
    weather = weather_service.get_weather_for_region(region, live=live)
    ref = data_store.reference()
    region_info = next((r for r in ref["regions"] if r["name"] == region), None)
    if region_info is None:
        raise ValueError(f"Région inconnue : {region}")
    cur = weather["current"]
    forecast = weather["forecast_7days"]
    is_live = bool(live) and not weather.get("live_unavailable")
    weather_source_name = weather["source"] if is_live else None
    source_short = weather["source"].split(" (")[0]
    live_basis = f"Prévisions en direct ({source_short})"

    rain_probs = [d["rain_prob"] for d in forecast[:3] if isinstance(d.get("rain_prob"), (int, float))]
    max_rain = max(rain_probs) if rain_probs else cur.get("rain_probability_pct")
    precip_vals = [d["precipitation_mm"] for d in forecast[:3] if isinstance(d.get("precipitation_mm"), (int, float))]
    max_precip = max(precip_vals) if precip_vals else None
    cur_precip = cur.get("precipitation_mm")

    heavy_rain = (max_rain is not None and max_rain >= 65) or (max_precip is not None and max_precip >= 20)
    moderate_rain = (max_rain is not None and max_rain >= 40) or (max_precip is not None and max_precip >= 5)
    rain_detail = (
        f"Probabilité de pluie jusqu'à {max_rain} %" if max_rain is not None
        else (f"Précipitations prévues jusqu'à {max_precip} mm" if max_precip is not None else "Conditions pluvieuses")
    )
    dry = (
        (cur.get("rain_probability_pct") is not None and cur["rain_probability_pct"] < 20)
        or (cur_precip is not None and cur_precip < 1 and (max_precip is None or max_precip < 2))
    )
    dry_detail = (
        f"Pluviabilité faible ({cur['rain_probability_pct']} %)" if cur.get("rain_probability_pct") is not None
        else (f"Précipitations faibles ({cur_precip} mm aujourd'hui)" if cur_precip is not None else "Période sèche")
    )
    alerts = []

    if heavy_rain:
        alerts.append(_alert(
            "pluie_forte", "Météo", "Élevé", "Risque de fortes pluies / excès d'eau",
            f"{rain_detail} sur les prochains jours à {region}.",
            "Vérifier le drainage des parcelles, éviter d'épandre engrais ou pesticide avant les averses et protéger les semis.",
            78 if is_live else 65,
            live_basis if is_live else "Normale saisonnière de la région",
            source_name=weather_source_name,
        ))
    elif moderate_rain:
        alerts.append(_alert(
            "averses", "Météo", "Moyen", "Passages pluvieux attendus",
            f"{rain_detail} à {region}.",
            "Surveiller l'humidité du sol ; ne pas intervenir sur les cultures par sol détrempé.",
            70 if is_live else 60,
            live_basis if is_live else "Normale saisonnière",
            source_name=weather_source_name,
        ))

    if cur["temperature_celsius"] >= 35:
        alerts.append(_alert(
            "chaleur", "Météo", "Élevé", "Forte chaleur et évaporation",
            f"Température estimée à {cur['temperature_celsius']} °C ({cur['condition']}).",
            "Irriguer tôt le matin ou le soir, pailler le sol et éviter les apports foliaires en pleine chaleur.",
            78 if is_live else 68,
            f"Température ({source_short})" if is_live else "Température climatologie saisonnière",
            source_name=weather_source_name,
        ))

    if dry:
        alerts.append(_alert(
            "secheresse", "Irrigation", "Élevé", "Période sèche : sécuriser l'eau",
            f"{dry_detail} à {region}. Humidité du sol : {cur['soil_moisture_level']}.",
            "Réserver l'eau aux cultures irriguées (riz, oignon, tomate) ; privilégier mil et niébé en pluvial.",
            72, "Normale saisonnière et humidité du sol régionale",
            source_name=weather_source_name,
        ))

    if (cur.get("humidity_percentage") or 0) >= 70 and moderate_rain:
        alerts.append(_alert(
            "maladies_foliaires", "Phytosanitaire", "Moyen", "Risque de maladies foliaires",
            f"Humidité {cur['humidity_percentage']} % et pluies fréquentes : conditions favorables au mildiou et à la rouille.",
            "Inspecter les feuilles (taches, duvet, stries) et utiliser l'onglet Diagnostic (scan feuille) avant tout traitement.",
            62, "Repères agroclimatiques + référentiel phytosanitaire", referral=True,
            source_name=weather_source_name,
        ))

    if cur["wind_speed_kmh"] >= 25:
        alerts.append(_alert(
            "vent", "Météo", "Moyen", "Vent soutenu",
            f"Vent estimé à {cur['wind_speed_kmh']} km/h.",
            "Ne pas pulvériser par vent (dérive des produits) ; protéger les jeunes plants et pailler.",
            65, f"Normales régionales / {source_short}" if is_live else "Normales régionales", referral=True,
            source_name=weather_source_name,
        ))

    month = date.today().month
    if 6 <= month <= 9 and region_info["season_start"] in ("Avril", "Mai", "Juin", "Juillet"):
        alerts.append(_alert(
            "semis", "Calendrier cultural", "Info", "Fenêtre de semis pluviaux",
            f"Hivernage à {region} : {cur['planting_window']}.",
            "Semer après les premières pluies utiles installées, pas sur une seule averse.",
            85, "Calendrier cultural régional SENEKELA IA",
        ))
    if 11 <= month <= 2:
        alerts.append(_alert(
            "saison_seche", "Calendrier cultural", "Info", "Saison sèche : cultures irriguées",
            f"Période sèche à {region}. Les cultures pluviales ne sont pas adaptées sans eau d'irrigation.",
            "Consulter le calendrier cultural avant tout semis ; vérifier la disponibilité de l'eau.",
            85, "Calendrier cultural régional SENEKELA IA",
        ))

    # rappel de prudence pesticide / prix
    alerts.append(_alert(
        "pesticide_prudence", "Protection des cultures", "Info", "Avant tout pesticide : avis agricole",
        "Un diagnostic sur photo ou par symptômes est indicatif, pas une homologation de produit.",
        "Faire confirmer la maladie, la molécule homologuée au Mali, la dose et le délai avant récolte par un agent agricole.",
        95, "doc_pesticides (principes de protection intégrée FAO)", referral=True,
    ))

    price_dates = [p["survey_date"] for p in data_store.market_prices(region=region)]
    latest = max(price_dates) if price_dates else None
    if latest:
        alerts.append(_alert(
            "prix_releve", "Marchés", "Info", "Prix de marché à vérifier",
            f"Dernière date de référence des prix indicatifs pour {region} : {latest}.",
            "Ces prix servent à comparer des scénarios ; vérifier le cours du jour au marché local avant toute vente.",
            90, "Table market_prices (prix indicatifs datés)",
        ))

    severity_rank = {"Critique": 0, "Élevé": 1, "Moyen": 2, "Info": 3}
    alerts.sort(key=lambda a: severity_rank.get(a["severity"], 9))
    return {
        "region": region,
        "date": date.today().isoformat(),
        "weather_source": weather["source"],
        "count": len(alerts),
        "alerts": alerts,
        "official_source": "Agence Nationale de la Météorologie du Mali (Mali-Météo, ex-DNM) : https://malimeteo.ml/alertes/",
        "official_alerts": official_sources.official_alerts(),
    }


def normalize_phone(raw: str) -> str:
    digits = re.sub(r"[^\d+]", "", (raw or "").strip())
    if digits.startswith("00223"):
        digits = "+223" + digits[5:]
    elif digits.startswith("223") and len(digits) == 11:
        digits = "+" + digits
    elif re.fullmatch(r"[267]\d{7}", digits):
        digits = "+223" + digits
    if not re.fullmatch(r"\+223[267]\d{7}", digits):
        raise ValueError("Numéro malien invalide (ex. +223 76 12 34 56 ou 76123456)")
    return digits


def sms_configured() -> bool:
    return bool(os.getenv("TWILIO_ACCOUNT_SID") and os.getenv("TWILIO_AUTH_TOKEN") and os.getenv("TWILIO_FROM"))


def sms_status() -> dict:
    return {
        "configured": sms_configured(),
        "provider": "Twilio" if sms_configured() else "Aucun",
        "subscribers": len(data_store.sms_subscribers()),
        "message": (
            "Service SMS actif." if sms_configured() else
            "SMS non configuré : l'inscription est enregistrée et les aperçus sont affichés, "
            "mais aucun SMS n'est envoyé tant qu'un fournisseur n'est pas configuré côté serveur."
        ),
    }


def sms_preview(region: str, alerts: list[dict]) -> str:
    top = next((a for a in alerts if a["severity"] in ("Critique", "Élevé", "Moyen")), alerts[0] if alerts else None)
    head = f"SENEKELA IA [{region}] : "
    if top:
        head += f"{top['title']}. {top['action']}"
    else:
        head += "Consultez les alertes dans l'application."
    return (head + " " + AGENT_MSG)[:450]


def send_sms(phone: str, body: str) -> dict:
    phone = normalize_phone(phone)
    if not sms_configured():
        return {"sent": False, "configured": False, "phone": phone,
                "reason": "SMS non configuré (TWILIO_ACCOUNT_SID / TWILIO_AUTH_TOKEN / TWILIO_FROM absents)",
                "preview": body}
    try:
        resp = httpx.post(
            f"https://api.twilio.com/2010-04-01/Accounts/{os.environ['TWILIO_ACCOUNT_SID']}/Messages.json",
            auth=(os.environ["TWILIO_ACCOUNT_SID"], os.environ["TWILIO_AUTH_TOKEN"]),
            data={"From": os.environ["TWILIO_FROM"], "To": phone, "Body": body},
            timeout=10.0,
        )
        if resp.status_code >= 400:
            return {"sent": False, "configured": True, "phone": phone,
                    "reason": f"Fournisseur SMS : {resp.status_code}", "detail": resp.text[:300], "preview": body}
        return {"sent": True, "configured": True, "phone": phone, "sid": resp.json().get("sid"),
                "preview": body}
    except Exception as exc:
        return {"sent": False, "configured": True, "phone": phone,
                "reason": f"Erreur fournisseur SMS : {type(exc).__name__}", "preview": body}
