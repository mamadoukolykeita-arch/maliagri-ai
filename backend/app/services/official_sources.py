"""Sources officielles Maliennes : vigilances Mali-Météo (ex-DNM) et autorité phytosanitaire OPV.

Les alertes sont lues telles que publiées par l'Agence Nationale de la Météorologie
du Mali (Mali-Météo) sur https://malimeteo.ml/alertes/ ; aucun texte n'est inventé ni
réécrit. En cas d'indisponibilité du site officiel, le statut est explicitement signalé.
"""
from __future__ import annotations

import html
import re
import time
from datetime import datetime, timezone

import httpx

ALERTS_URL = "https://malimeteo.ml/alertes/"
CACHE_TTL = 1800  # 30 min

OFFICIAL_LINKS = {
    "meteo_alertes": {
        "name": "Agence Nationale de la Météorologie du Mali (Mali-Météo, ex-DNM) — Alertes actives",
        "url": "https://malimeteo.ml/alertes/",
    },
    "meteo_vigilance": {
        "name": "Mali-Météo — Bulletin de vigilance nationale",
        "url": "https://malimeteo.ml/nos-produits/bulletin-de-vigilance-nationale/",
    },
    "meteo_agro": {
        "name": "Mali-Météo — Agro-météorologie",
        "url": "https://malimeteo.ml/nos-services/agro-m%C3%A9t%C3%A9orologie/",
    },
    "meteo_wmo": {
        "name": "OMM — Service météorologique officiel du Mali",
        "url": "https://worldweather.wmo.int/fr/country.html?countryCode=34",
    },
    "phytosanitaire_opv": {
        "name": "Office de Protection des Végétaux (OPV) / Convention internationale pour la protection des végétaux — Mali",
        "url": "https://www.ippc.int/fr/countries/mali/",
    },
}

_TAG = re.compile(r"<[^>]+>")
_GROUP = re.compile(r'<div class="alerts-group">(.*?)(?=<div class="alerts-group">|$)', re.S)
_TITLE = re.compile(r'<div class="group-title">(.*?)</div>', re.S)
_LINK = re.compile(r'<a href="([^"]+)" class="alert-link">(.*?)</a>', re.S)
_DATA = re.compile(r'data-severity="([^"]*)"[^>]*data-event="([^"]*)"', re.S)
_ITEM_TITLE = re.compile(r'<div class="alert-item-title">(.*?)</div>', re.S)
_HEADLINE = re.compile(r'<div class="alert-info-headline">(.*?)</div>', re.S)
_TIME = re.compile(r'<div class="alert-time-info">(.*?)</div>', re.S)


def _clean(text: str) -> str:
    return html.unescape(_TAG.sub(" ", text or "")).replace("\xa0", " ").strip()


def _parse_alerts(page: str) -> tuple[list[dict], list[dict]]:
    active, past = [], []
    for group in _GROUP.findall(page):
        title = _clean(_TITLE.search(group).group(1)) if _TITLE.search(group) else ""
        is_active = "active" in title.lower()
        target = active if is_active else past
        for href, block in _LINK.findall(group):
            meta = _DATA.search(block)
            item_title = _ITEM_TITLE.search(block)
            headline = _HEADLINE.search(block)
            time_block = _TIME.search(block)
            times = _clean(time_block.group(1)) if time_block else ""
            issued = ""
            m = re.search(r"Émis\s*:\s*([^\n]+)", times, re.I)
            if m:
                issued = m.group(1).strip()
            target.append({
                "title": _clean(item_title.group(1)) if item_title else "",
                "headline": _clean(headline.group(1)) if headline else "",
                "severity": html.unescape(meta.group(1)) if meta else "",
                "event": html.unescape(meta.group(2)) if meta else "",
                "issued": issued,
                "status": "active" if is_active else "passed",
                "expired": not is_active,
                "url": ("https://malimeteo.ml" + href) if href.startswith("/") else href,
            })
    return active, past[:5]


class OfficialSources:
    def __init__(self):
        self._cache = None  # (timestamp, payload)

    def official_alerts(self, force: bool = False) -> dict:
        now = time.monotonic()
        if not force and self._cache and now - self._cache[0] < CACHE_TTL:
            return self._cache[1]
        payload = self._fetch()
        self._cache = (now, payload)
        return payload

    def _fetch(self) -> dict:
        checked_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        base = {
            "authority": "Agence Nationale de la Météorologie du Mali (Mali-Météo, ex-DNM)",
            "url": ALERTS_URL,
            "checked_at": checked_at,
            "official_links": OFFICIAL_LINKS,
            "note": (
                "Vigilances officielles publiées par Mali-Météo ; les alertes SENEKELA IA "
                "sont des repères agronomiques et ne remplacent pas ce bulletin."
            ),
        }
        try:
            with httpx.Client(timeout=8.0, follow_redirects=True) as client:
                response = client.get(ALERTS_URL)
                response.raise_for_status()
                page = response.text
            active, past = _parse_alerts(page)
            return {
                **base,
                "available": True,
                "error": None,
                "active_count": len(active),
                "active_alerts": active,
                "latest_past_alerts": past,
            }
        except Exception as exc:
            status = getattr(getattr(exc, "response", None), "status_code", None)
            return {
                **base,
                "available": False,
                "error": f"Site officiel Mali-Météo indisponible ({f'HTTP {status}' if status else type(exc).__name__})",
                "active_count": None,
                "active_alerts": [],
                "latest_past_alerts": [],
            }


official_sources = OfficialSources()


def official_alerts(force: bool = False) -> dict:
    """Accès direct aux vigilances publiées par Mali-Météo."""
    return official_sources.official_alerts(force=force)
