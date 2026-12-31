"""Météo réelle en direct du Mali (Open-Meteo, repli MET Norway), avec repli sur la normale saisonnière.

Par défaut, les prévisions proviennent de l'API publique Open-Meteo aux coordonnées
de chaque région. Si Open-Meteo est indisponible, l'API météo publique MET Norway
est tentée. En dernier recours, un repli déterministe reproductible à partir de la
normale saisonnière est utilisé et signalé comme tel.
"""
import math
import time as _time
from collections import defaultdict
from datetime import date, datetime, timedelta

import httpx

from app.services import data_store

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
METNO_URL = "https://api.met.no/weatherapi/locationforecast/2.0/compact"
METNO_HEADERS = {"User-Agent": "SENEKELA-IA/6.2 (agronomy assistant; https://senekela-ia.onrender.com)"}

WMO_CODES = ["Ensoleillé", "Partiellement nuageux", "Nuageux", "Couvert",
             "Brouillard", "Bruine", "Pluie", "Pluie forte", "Orage"]


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def _seasonal_factor(day: date) -> float:
    """0 en pleine saison sèche (février), 1 au pic de l'hivernage (août)."""
    return (math.cos(2 * math.pi * (day.timetuple().tm_yday - 225) / 365) + 1) / 2


def _condition(rain_prob: int, temp: float, base_condition: str) -> str:
    if rain_prob >= 65:
        return "Averses fréquentes"
    if rain_prob >= 40:
        return "Passages nuageux et averses"
    if rain_prob >= 20:
        return "Éclaircies"
    if temp >= 36:
        return "Chaud et sec"
    return base_condition


def _metno_condition(precip_mm: float, cloud_pct: float) -> str:
    if precip_mm >= 10:
        return "Pluie forte"
    if precip_mm >= 5:
        return "Pluie"
    if precip_mm >= 1:
        return "Averses / bruine"
    if cloud_pct >= 80:
        return "Couvert"
    if cloud_pct >= 50:
        return "Nuageux"
    if cloud_pct >= 25:
        return "Partiellement nuageux"
    return "Ensoleillé"


class WeatherService:
    def __init__(self):
        self._profiles = None
        self._regions = None
        self._live_cache = {}  # region -> (timestamp, payload), TTL 10 min
        self._last_live_error = None

    def _load(self):
        if self._profiles is None:
            self._profiles = data_store.weather_profiles()
            self._regions = {r["name"]: r for r in data_store.regions()}
        return self._profiles, self._regions

    def get_weather_for_region(self, region: str, live: bool = True) -> dict:
        profiles, regions = self._load()
        if region not in profiles:
            raise ValueError(f"Région inconnue : {region}")

        today = date.today()
        self._last_live_error = None
        if live:
            cached = self._live_cache.get(region)
            if cached and _time.monotonic() - cached[0] < 600:
                return cached[1]
            live_data = self._fetch_live(regions[region], today)
            if live_data is not None:
                self._live_cache[region] = (_time.monotonic(), live_data)
                return live_data

        return self._climatology(region, profiles[region], today, live_requested=live)

    def _base(self, region: str, source: str, source_detail: dict, confidence: dict,
              current: dict, forecast: list, advisory: str, live_unavailable: bool = False) -> dict:
        return {
            "region": region,
            "source": source,
            "source_detail": source_detail,
            "confidence": confidence,
            "agent_referral": {
                "required": False,
                "message": "Pour les avis de vigilance officiels et les décisions culturales importantes, consulter Mali-Météo (https://malimeteo.ml/alertes/) et un agent agricole local.",
            },
            "live_unavailable": live_unavailable,
            "live_unavailable_reason": self._last_live_error if live_unavailable else None,
            "current": current,
            "forecast_7days": forecast,
            "advisory": advisory,
        }

    def _current_references(self, region: str) -> dict:
        profile = self._profiles[region]
        return {
            "soil_moisture_level": profile["soil_moisture"],
            "planting_window": data_store.calendars()[region]["Hivernage (Saison des pluies)"],
            "uv_index": profile["uv_index"],
        }

    def _climatology_forecast(self, region: str, today: date, days: int = 7) -> list:
        profile = self._profiles[region]
        forecast = []
        for i in range(days):
            day = today + timedelta(days=i)
            s = _seasonal_factor(day)
            d_temp = round(profile["temp_c"] - 4.5 + 9.0 * s, 1)
            d_rain = int(round(_clamp(profile["rain_prob_pct"] * (0.3 + 1.1 * s), 0, 100)))
            forecast.append({
                "day": day.isoformat(),
                "label": "Aujourd'hui" if i == 0 else day.strftime("%a %d/%m"),
                "temp_max": round(d_temp + 2.5, 1),
                "temp_min": round(d_temp - 6.5, 1),
                "rain_prob": d_rain,
                "precipitation_mm": None,
                "condition": _condition(d_rain, d_temp, profile["condition"]),
                "estimated": True,
            })
        return forecast

    def _climatology(self, region: str, profile: dict, today: date, live_requested: bool = False) -> dict:
        calendar = data_store.calendars()[region]
        seasonal = _seasonal_factor(today)
        temp = round(profile["temp_c"] - 4.5 + 9.0 * seasonal, 1)
        humidity = int(round(_clamp(profile["humidity_pct"] - 12 + 24 * seasonal, 8, 98)))
        rain_prob = int(round(_clamp(profile["rain_prob_pct"] * (0.3 + 1.1 * seasonal), 0, 100)))

        return self._base(
            region,
            "Climatologie saisonnière SENEKELA IA (normale)",
            {
                "name": "Normales saisonnières SENEKELA IA + calendrier cultural régional",
                "updated": data_store.reference()["updated"],
                "official_note": "Pour les avis de vigilance en temps réel : Agence Nationale de la Météorologie du Mali (Mali-Météo, ex-DNM) — https://malimeteo.ml/alertes/",
            },
            {
                "level": "Moyenne",
                "score": 62,
                "basis": "Normale saisonnière régionale (reproductible), pas une mesure en direct",
            },
            {
                "temperature_celsius": temp,
                "humidity_percentage": humidity,
                "rain_probability_pct": rain_prob,
                "precipitation_mm": None,
                "wind_speed_kmh": profile["wind_kmh"],
                "condition": _condition(rain_prob, temp, profile["condition"]),
                **self._current_references(region),
            },
            self._climatology_forecast(region, today),
            "Consulter la fenêtre de semis régionale avant tout engagement ; les valeurs climatologiques ne remplacent pas un bulletin météo en direct.",
            live_unavailable=live_requested,
        )

    def _fetch_live(self, region: dict, today: date):
        errors = []
        for name, fetch in (("Open-Meteo", self._open_meteo), ("MET Norway", self._metno)):
            try:
                payload = fetch(region, today)
                if payload is not None:
                    return payload
            except Exception as exc:
                status = getattr(getattr(exc, "response", None), "status_code", None)
                detail = f"HTTP {status}" if status else type(exc).__name__
                errors.append(f"{name} indisponible ({detail})")
        self._last_live_error = " ; ".join(errors)
        return None

    def _open_meteo(self, region: dict, today: date):
        params = {
            "latitude": region["lat"],
            "longitude": region["lon"],
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation,weather_code",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code",
            "timezone": "Africa/Bamako",
            "forecast_days": 7,
        }
        data = None
        for attempt in range(2):
            try:
                with httpx.Client(timeout=6.0) as client:
                    response = client.get(OPEN_METEO_URL, params=params)
                    response.raise_for_status()
                    data = response.json()
                break
            except Exception:
                if attempt == 1:
                    raise
        current = data["current"]
        daily = data["daily"]
        code = int(current.get("weather_code", 0))
        condition = WMO_CODES[min(code, len(WMO_CODES) - 1)]
        rain_prob = int(daily.get("precipitation_probability_max", [0])[0] or 0)
        forecast = []
        for i, day_str in enumerate(daily["time"]):
            day = date.fromisoformat(day_str)
            d_code = int(daily["weather_code"][i])
            forecast.append({
                "day": day.isoformat(),
                "label": "Aujourd'hui" if i == 0 else day.strftime("%a %d/%m"),
                "temp_max": daily["temperature_2m_max"][i],
                "temp_min": daily["temperature_2m_min"][i],
                "rain_prob": int(daily["precipitation_probability_max"][i] or 0),
                "precipitation_mm": None,
                "condition": WMO_CODES[min(d_code, len(WMO_CODES) - 1)],
                "estimated": False,
            })
        return self._base(
            region["name"],
            "Open-Meteo (données en direct)",
            {
                "name": "Open-Meteo (API publique, prévisions en direct) + repères régionaux SENEKELA IA",
                "updated": date.today().isoformat(),
                "url": "https://open-meteo.com",
            },
            {
                "level": "Élevée",
                "score": 88,
                "basis": "Prévisions météo en direct Open-Meteo pour les coordonnées de la région",
            },
            {
                "temperature_celsius": current["temperature_2m"],
                "humidity_percentage": current["relative_humidity_2m"],
                "rain_probability_pct": rain_prob,
                "precipitation_mm": None,
                "wind_speed_kmh": current["wind_speed_10m"],
                "condition": condition,
                **self._current_references(region["name"]),
            },
            forecast,
            "Prévisions en direct Open-Meteo ; humidité du sol et fenêtre de semis restent des repères régionaux.",
        )

    def _metno(self, region: dict, today: date):
        """Repli météo réel : MET Norway (api.met.no), horaire agrégé par jour."""
        with httpx.Client(timeout=8.0, headers=METNO_HEADERS) as client:
            response = client.get(
                METNO_URL,
                params={"lat": region["lat"], "lon": region["lon"]},
            )
            response.raise_for_status()
            series = response.json()["properties"]["timeseries"]

        if not series:
            raise ValueError("Réponse MET Norway vide")

        by_day = defaultdict(lambda: {"temps": [], "clouds": [], "precip": 0.0, "winds": [], "humidity": []})
        first = None
        for entry in series:
            when = datetime.fromisoformat(entry["time"].replace("Z", "+00:00"))
            details = entry["data"]["instant"]["details"]
            item = {
                "time": when,
                "temp": details.get("air_temperature"),
                "humidity": details.get("relative_humidity"),
                "wind_kmh": round((details.get("wind_speed") or 0) * 3.6, 1),
                "cloud": details.get("cloud_area_fraction") or 0,
                "precip": (entry["data"].get("next_1_hours", {}).get("details") or {}).get("precipitation_amount", 0.0) or 0.0,
            }
            if first is None:
                first = item
            bucket = by_day[when.date()]
            if item["temp"] is not None:
                bucket["temps"].append(item["temp"])
            if item["humidity"] is not None:
                bucket["humidity"].append(item["humidity"])
            bucket["clouds"].append(item["cloud"])
            bucket["winds"].append(item["wind_kmh"])
            bucket["precip"] += item["precip"]

        forecast = []
        for i in range(7):
            day = today + timedelta(days=i)
            bucket = by_day.get(day)
            if not bucket or not bucket["temps"]:
                break
            precip = round(bucket["precip"], 1)
            cloud = round(sum(bucket["clouds"]) / len(bucket["clouds"]), 1)
            forecast.append({
                "day": day.isoformat(),
                "label": "Aujourd'hui" if i == 0 else day.strftime("%a %d/%m"),
                "temp_max": round(max(bucket["temps"]), 1),
                "temp_min": round(min(bucket["temps"]), 1),
                "rain_prob": None,
                "precipitation_mm": precip,
                "condition": _metno_condition(precip, cloud),
                "estimated": False,
            })

        live_days = len(forecast)
        if live_days < 7:
            forecast.extend(self._climatology_forecast(region["name"], today, days=7)[live_days:])

        today_bucket = by_day.get(today) or by_day[next(iter(by_day))]
        today_precip = round(today_bucket["precip"], 1)
        source = "MET Norway (données en direct)" if live_days == 7 else f"MET Norway (direct J+0 à J+{live_days - 1}) + normale saisonnière (J+{live_days} à J+6)"
        return self._base(
            region["name"],
            source,
            {
                "name": "MET Norway / Norwegian Meteorological Institute (prévisions en direct) + repères régionaux SENEKELA IA",
                "updated": date.today().isoformat(),
                "url": "https://www.met.no/en/About-us/API",
                "horizon_live_days": live_days,
            },
            {
                "level": "Élevée" if live_days == 7 else "Mixte",
                "score": 86 if live_days == 7 else 76,
                "basis": f"Prévisions en direct MET Norway ({live_days} jours)" + (", jours au-delà issus de la normale saisonnière" if live_days < 7 else ""),
            },
            {
                "temperature_celsius": first["temp"],
                "humidity_percentage": round(first["humidity"]) if first["humidity"] is not None else None,
                "rain_probability_pct": None,
                "precipitation_mm": today_precip,
                "wind_speed_kmh": first["wind_kmh"],
                "condition": _metno_condition(today_precip, first["cloud"]),
                **self._current_references(region["name"]),
            },
            forecast,
            "Prévisions en direct MET Norway (précipitations en mm) ; humidité du sol et fenêtre de semis restent des repères régionaux.",
        )


weather_service = WeatherService()
