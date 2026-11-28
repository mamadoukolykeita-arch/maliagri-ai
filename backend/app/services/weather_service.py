import random

REGION_WEATHER_PROFILES = {
    "Sikasso": {"temp": 28, "humidity": 78, "rain_prob": 70, "condition": "Pluvieux / Humide", "soil_moisture": "Abondante", "optimal": "Très Bon"},
    "Ségou": {"temp": 32, "humidity": 60, "rain_prob": 40, "condition": "Partiellement Nuageux", "soil_moisture": "Modérée", "optimal": "Favorable"},
    "Koulikoro": {"temp": 30, "humidity": 68, "rain_prob": 55, "condition": "Éclaircies", "soil_moisture": "Bonne", "optimal": "Très Bon"},
    "Kayes": {"temp": 36, "humidity": 45, "rain_prob": 25, "condition": "Chaud / Ensoleillé", "soil_moisture": "Faible", "optimal": "Surveillance"},
    "Mopti": {"temp": 34, "humidity": 52, "rain_prob": 30, "condition": "Ensoleillé", "soil_moisture": "Moyenne", "optimal": "Favorable"},
    "Tombouctou": {"temp": 39, "humidity": 25, "rain_prob": 10, "condition": "Sec / Vent du Désert", "soil_moisture": "Très Faible", "optimal": "Irrigation requise"},
    "Gao": {"temp": 40, "humidity": 22, "rain_prob": 5, "condition": "Très Chaud / Aride", "soil_moisture": "Aride", "optimal": "Irrigation requise"},
    "Kidal": {"temp": 41, "humidity": 18, "rain_prob": 0, "condition": "Soleil Ardent", "soil_moisture": "Aride", "optimal": "Culture sous serre"},
    "Bamako": {"temp": 31, "humidity": 65, "rain_prob": 50, "condition": "Nuageux avec averses", "soil_moisture": "Bonne", "optimal": "Très Bon"},
    "Ménaka": {"temp": 39, "humidity": 20, "rain_prob": 5, "condition": "Chaud & Sec", "soil_moisture": "Aride", "optimal": "Irrigation requise"}
}

class WeatherService:
    def get_weather_for_region(self, region: str):
        profile = REGION_WEATHER_PROFILES.get(region, REGION_WEATHER_PROFILES["Bamako"])
        
        forecast_7days = []
        days = ["Aujourd'hui", "Demain", "J+2", "J+3", "J+4", "J+5", "J+6"]
        for i, day in enumerate(days):
            forecast_7days.append({
                "day": day,
                "temp_max": profile["temp"] + random.randint(-2, 3),
                "temp_min": profile["temp"] - random.randint(5, 9),
                "rain_prob": max(0, min(100, profile["rain_prob"] + random.randint(-15, 15))),
                "condition": profile["condition"] if i == 0 else random.choice(["Ensoleillé", "Passages Nuageux", "Pluie fine", "Orage localisé"])
            })

        return {
            "region": region,
            "current": {
                "temperature_celsius": profile["temp"],
                "humidity_percentage": profile["humidity"],
                "rain_probability_pct": profile["rain_prob"],
                "wind_speed_kmh": round(random.uniform(8.0, 22.0), 1),
                "condition": profile["condition"],
                "soil_moisture_level": profile["soil_moisture"],
                "planting_condition": profile["optimal"],
                "uv_index": random.randint(6, 11)
            },
            "forecast_7days": forecast_7days
        }

weather_service = WeatherService()
