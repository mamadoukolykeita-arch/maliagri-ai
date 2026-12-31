"""Météo réelle en direct du Mali via Open-Meteo, avec repli sur la normale saisonnière.

Par défaut, les prévisions proviennent de l'API publique Open-Meteo aux coordonnées
de chaque région. Si le réseau est indisponible, un repli déterministe reproductible
à partir de la normale saisonnière est utilisé et signalé comme tel.
"""
import math
import time as _time
from datetime import date, timedelta

import httpx

from app.services import data_store

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"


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

    def _climatology(self, region: str, profile: dict, today: date, live_requested: bool = False) -> dict:
        calendar = data_store.calendars()[region]
        seasonal = _seasonal_factor(today)
        temp = round(profile["temp_c"] - 4.5 + 9.0 * seasonal, 1)
        humidity = int(round(_clamp(profile["humidity_pct"] - 12 + 24 * seasonal, 8, 98)))
        rain_prob = int(round(_clamp(profile["rain_prob_pct"] * (0.3 + 1.1 * seasonal), 0, 100)))

        forecast = []
        for i in range(7):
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
                "condition": _condition(d_rain, d_temp, profile["condition"]),
            })

        return {
            "region": region,
            "source": "Climatologie saisonnière SENEKELA IA (normale)",
            "source_detail": {
                "name": "Normales saisonnières SENEKELA IA + calendrier cultural régional",
                "updated": data_store.reference()["updated"],
                "official_note": "Pour les avis de vigilance en temps réel : Direction Nationale de la Météorologie du Mali (DNM).",
            },
            "confidence": {
                "level": "Moyenne",
                "score": 62,
                "basis": "Normale saisonnière régionale (reproductible), pas une mesure en direct",
            },
            "agent_referral": {
                "required": False,
                "message": "Pour une décision de semis ou d'irrigation engagée, confirmer avec un agent agricole local et le bulletin DNM.",
            },
            "live_unavailable": live_requested,
            "live_unavailable_reason": self._last_live_error if live_requested else None,
            "current": {
                "temperature_celsius": temp,
                "humidity_percentage": humidity,
                "rain_probability_pct": rain_prob,
                "wind_speed_kmh": profile["wind_kmh"],
                "condition": _condition(rain_prob, temp, profile["condition"]),
                "soil_moisture_level": profile["soil_moisture"],
                "planting_window": calendar.get("Hivernage (Saison des pluies)", ""),
                "uv_index": profile["uv_index"],
            },
            "forecast_7days": forecast,
            "advisory": (
                "Consulter la fenêtre de semis régionale avant tout engagement ; "
                "les valeurs climatologiques ne remplacent pas un bulletin météo en direct."
            ),
        }

    def _fetch_live(self, region: dict, today: date):
        try:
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
            codes = ["Ensoleillé", "Partiellement nuageux", "Nuageux", "Couvert",
                     "Brouillard", "Bruine", "Pluie", "Pluie forte", "Orage"]
            code = int(current.get("weather_code", 0))
            condition = codes[min(code, len(codes) - 1)]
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
                    "condition": codes[min(d_code, len(codes) - 1)],
                })
            profile = self._profiles[region["name"]]
            return {
                "region": region["name"],
                "source": "Open-Meteo (données en direct)",
                "source_detail": {
                    "name": "Open-Meteo (API publique, prévisions en direct) + repères régionaux SENEKELA IA",
                    "updated": date.today().isoformat(),
                    "url": "https://open-meteo.com",
                },
                "confidence": {
                    "level": "Élevée",
                    "score": 88,
                    "basis": "Prévisions météo en direct Open-Meteo pour les coordonnées de la région",
                },
                "agent_referral": {
                    "required": False,
                    "message": "Pour les avis de vigilance officiels et les décisions culturales importantes, consulter la DNM et un agent agricole local.",
                },
                "live_unavailable": False,
                "current": {
                    "temperature_celsius": current["temperature_2m"],
                    "humidity_percentage": current["relative_humidity_2m"],
                    "rain_probability_pct": rain_prob,
                    "wind_speed_kmh": current["wind_speed_10m"],
                    "condition": condition,
                    "soil_moisture_level": profile["soil_moisture"],
                    "planting_window": data_store.calendars()[region["name"]]["Hivernage (Saison des pluies)"],
                    "uv_index": profile["uv_index"],
                },
                "forecast_7days": forecast,
                "advisory": "Prévisions en direct Open-Meteo ; humidité du sol et fenêtre de semis restent des repères régionaux.",
            }
        except Exception as exc:
            self._last_live_error = f"Open-Meteo indisponible ({type(exc).__name__})"
            return None


weather_service = WeatherService()
