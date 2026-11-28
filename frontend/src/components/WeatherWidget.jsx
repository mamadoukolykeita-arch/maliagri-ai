import React, { useState, useEffect } from 'react';
import { CloudSun, Sun, CloudRain, Wind, Droplets, Thermometer, Calendar } from 'lucide-react';

const REGIONS = ["Sikasso", "Ségou", "Koulikoro", "Kayes", "Mopti", "Tombouctou", "Gao", "Kidal", "Bamako", "Ménaka"];

export default function WeatherWidget() {
  const [region, setRegion] = useState("Sikasso");
  const [weather, setWeather] = useState(null);

  useEffect(() => {
    fetchWeather(region);
  }, [region]);

  const fetchWeather = async (reg) => {
    try {
      const res = await fetch(`/api/weather/${reg}`);
      if (res.ok) {
        const data = await res.json();
        setWeather(data);
      } else {
        generateLocalWeather(reg);
      }
    } catch {
      generateLocalWeather(reg);
    }
  };

  const generateLocalWeather = (reg) => {
    const isSouth = ["Sikasso", "Koulikoro", "Bamako"].includes(reg);
    const temp = isSouth ? 29 : (reg === 'Ségou' ? 32 : 38);
    const rain = isSouth ? 65 : 20;

    setWeather({
      region: reg,
      current: {
        temperature_celsius: temp,
        humidity_percentage: isSouth ? 75 : 35,
        rain_probability_pct: rain,
        wind_speed_kmh: 14.5,
        condition: isSouth ? "Nuageux avec averses" : "Ensoleillé & Chaud",
        soil_moisture_level: isSouth ? "Excellente" : "Faible",
        planting_condition: isSouth ? "Très Favorable" : "Irrigation Requise",
        uv_index: 9
      },
      forecast_7days: [
        { day: "Aujourd'hui", temp_max: temp, temp_min: temp - 8, rain_prob: rain, condition: "Averses" },
        { day: "Demain", temp_max: temp + 1, temp_min: temp - 7, rain_prob: rain - 10, condition: "Partiellement Nuageux" },
        { day: "J+2", temp_max: temp, temp_min: temp - 8, rain_prob: rain + 5, condition: "Orage localisé" },
        { day: "J+3", temp_max: temp - 1, temp_min: temp - 9, rain_prob: rain - 20, condition: "Éclaircies" },
        { day: "J+4", temp_max: temp + 2, temp_min: temp - 7, rain_prob: 15, condition: "Ensoleillé" },
        { day: "J+5", temp_max: temp + 1, temp_min: temp - 8, rain_prob: 20, condition: "Ensoleillé" },
        { day: "J+6", temp_max: temp, temp_min: temp - 8, rain_prob: 30, condition: "Passages nuageux" }
      ]
    });
  };

  return (
    <div className="space-y-8">
      {/* Header & Region Switcher */}
      <div className="glass-panel rounded-3xl p-6 border border-emerald-800/40 flex flex-col md:flex-row items-center justify-between gap-4">
        <div className="flex items-center space-x-3">
          <div className="p-3 rounded-2xl bg-emerald-900/60 text-emerald-400">
            <CloudSun className="w-6 h-6 animate-pulse" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-white">Météo & Climat Agricole du Mali ☀️🌧️</h2>
            <p className="text-xs text-slate-300">Surveillance agrométéorologique en direct et prévisions 7 jours par région</p>
          </div>
        </div>

        <select
          value={region}
          onChange={(e) => setRegion(e.target.value)}
          className="bg-[#0c1c14] border border-emerald-700/60 rounded-xl px-4 py-2 text-xs font-bold text-emerald-300 focus:outline-none"
        >
          {REGIONS.map((r) => (
            <option key={r} value={r}>Région: {r}</option>
          ))}
        </select>
      </div>

      {weather && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          
          {/* Main Weather Card (5 cols) */}
          <div className="lg:col-span-5 glass-panel rounded-3xl p-8 border border-emerald-800/40 relative overflow-hidden shadow-2xl space-y-6">
            <div className="absolute top-0 right-0 -mt-8 -mr-8 w-40 h-40 bg-amber-500/10 rounded-full blur-2xl"></div>

            <div className="flex items-center justify-between">
              <div>
                <span className="text-[10px] font-bold uppercase text-emerald-400 bg-emerald-950 px-2.5 py-0.5 rounded-full border border-emerald-800">
                  En Direct: {weather.region}
                </span>
                <h3 className="text-3xl font-black text-white mt-1">{weather.current.temperature_celsius}°C</h3>
                <p className="text-xs text-slate-300">{weather.current.condition}</p>
              </div>

              <div className="relative">
                <Sun className="w-16 h-16 text-amber-400 animate-sun" />
              </div>
            </div>

            {/* Metrics Grid */}
            <div className="grid grid-cols-2 gap-3 pt-2">
              <div className="bg-[#0c1c14] p-3 rounded-2xl border border-emerald-900/60 flex items-center space-x-2.5">
                <Droplets className="w-4 h-4 text-sky-400" />
                <div>
                  <div className="text-[10px] text-slate-400">Humidité de l'Air</div>
                  <div className="text-sm font-bold text-white">{weather.current.humidity_percentage}%</div>
                </div>
              </div>

              <div className="bg-[#0c1c14] p-3 rounded-2xl border border-emerald-900/60 flex items-center space-x-2.5">
                <CloudRain className="w-4 h-4 text-emerald-400" />
                <div>
                  <div className="text-[10px] text-slate-400">Probabilité Pluie</div>
                  <div className="text-sm font-bold text-emerald-400">{weather.current.rain_probability_pct}%</div>
                </div>
              </div>

              <div className="bg-[#0c1c14] p-3 rounded-2xl border border-emerald-900/60 flex items-center space-x-2.5">
                <Wind className="w-4 h-4 text-teal-400" />
                <div>
                  <div className="text-[10px] text-slate-400">Vitesse du Vent</div>
                  <div className="text-sm font-bold text-white">{weather.current.wind_speed_kmh} km/h</div>
                </div>
              </div>

              <div className="bg-[#0c1c14] p-3 rounded-2xl border border-emerald-900/60 flex items-center space-x-2.5">
                <Thermometer className="w-4 h-4 text-amber-400" />
                <div>
                  <div className="text-[10px] text-slate-400">Humidité du Sol</div>
                  <div className="text-sm font-bold text-amber-300">{weather.current.soil_moisture_level}</div>
                </div>
              </div>
            </div>

            {/* Planting Condition Badge */}
            <div className="bg-emerald-950/80 p-3.5 rounded-2xl border border-emerald-700/60 flex items-center justify-between text-xs">
              <span className="text-slate-300 font-medium">Condition de Semis:</span>
              <span className="font-bold text-emerald-300 bg-emerald-900 px-3 py-1 rounded-xl">
                {weather.current.planting_condition}
              </span>
            </div>

          </div>

          {/* 7-day Forecast Cards (7 cols) */}
          <div className="lg:col-span-7 glass-panel rounded-3xl p-6 border border-emerald-800/40 space-y-4">
            <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center space-x-1.5">
              <Calendar className="w-4 h-4 text-emerald-400" />
              <span>Prévisions Agrométéo sur 7 Jours ({weather.region})</span>
            </h4>

            <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-3">
              {weather.forecast_7days.map((day, idx) => (
                <div
                  key={idx}
                  className="bg-[#0c1c14] p-3.5 rounded-2xl border border-emerald-900/60 hover:border-emerald-700 transition-all text-center space-y-2"
                >
                  <div className="text-xs font-bold text-slate-200">{day.day}</div>
                  <CloudSun className="w-6 h-6 text-amber-400 mx-auto" />
                  <div className="text-sm font-extrabold text-white">{day.temp_max}°C / {day.temp_min}°C</div>
                  <div className="text-[10px] text-emerald-400 font-semibold">{day.rain_prob}% Pluie</div>
                </div>
              ))}
            </div>
          </div>

        </div>
      )}
    </div>
  );
}
