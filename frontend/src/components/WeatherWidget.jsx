import React, { useEffect, useState } from 'react';
import { CloudSun, Droplets, Wind, Thermometer, Calendar, RefreshCw } from 'lucide-react';
import { ConfidencePill, SourceBlock, AgentReferral } from './SourceBadge';
import { loadReference, saveReference } from '../lib/referenceCache';

const REGIONS = ["Sikasso","Ségou","Koulikoro","Kayes","Mopti","Tombouctou","Gao","Kidal","Bamako","Ménaka"];

export default function WeatherWidget() {
  const [region, setRegion] = useState('Sikasso');
  const [weather, setWeather] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [live, setLive] = useState(false);

  const load = async (r, useLive = live) => {
    setLoading(true); setError('');
    try {
      const res = await fetch(`/api/weather/${encodeURIComponent(r)}?live=${useLive ? 'true' : 'false'}`);
      const d = await res.json();
      if (!res.ok) throw new Error(d.detail || 'Erreur météo');
      setWeather(d);
    } catch (e) { setError(e.message); }
    finally { setLoading(false); }
  };

  useEffect(() => { load(region, live); }, [region, live]);
  useEffect(() => { fetch('/api/reference').then(r => r.ok ? r.json() : null).then(d => { if (d) saveReference(d); }).catch(() => {}); }, []);

  const c = weather?.current;

  return (
    <div className="space-y-6">
      <div className="card p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <p className="text-emerald-700 text-xs font-semibold uppercase tracking-wide mb-1">SENEKELA IA · Météo</p>
          <h2 className="text-2xl font-bold text-[#10241a]">Climat et prévisions</h2>
          <p className="text-sm text-[#63786a] mt-1">Climatologie saisonnière par région (indicative), avec option de données en direct quand disponible.</p>
        </div>
        <div className="flex gap-2 items-center">
          <button onClick={() => setLive(v => !v)} className={`btn-secondary inline-flex items-center gap-1.5 ${live ? '!bg-emerald-700 !text-white' : ''}`} title="Tenter de récupérer les prévisions en direct Open-Meteo">
            <RefreshCw className="w-3.5 h-3.5" />{live ? 'Direct activé' : 'Essayer le direct'}
          </button>
          <select className="input md:w-48" value={region} onChange={e => setRegion(e.target.value)}>
            {REGIONS.map(r => <option key={r} value={r}>{r}</option>)}
          </select>
        </div>
      </div>

      {error && <div className="text-sm text-red-300 bg-red-50 border border-red-300 rounded-lg p-3">{error}</div>}

      {c && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-5 card p-5 space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-sm text-[#63786a]">{weather.region}</div>
                <div className="text-4xl font-bold text-[#10241a] mt-1">{c.temperature_celsius}°C</div>
                <div className="text-sm text-emerald-800 mt-1">{c.condition}</div>
              </div>
              <CloudSun className="w-14 h-14 text-amber-300" />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="bg-[#f6f9f6] rounded-lg p-3"><div className="text-[11px] text-[#63786a] flex items-center gap-1"><Droplets className="w-3 h-3"/>Humidité</div><div className="font-semibold mt-1">{c.humidity_percentage}%</div></div>
              <div className="bg-[#f6f9f6] rounded-lg p-3"><div className="text-[11px] text-[#63786a] flex items-center gap-1"><CloudSun className="w-3 h-3"/>Pluie</div><div className="font-semibold mt-1">{c.rain_probability_pct}%</div></div>
              <div className="bg-[#f6f9f6] rounded-lg p-3"><div className="text-[11px] text-[#63786a] flex items-center gap-1"><Wind className="w-3 h-3"/>Vent</div><div className="font-semibold mt-1">{c.wind_speed_kmh} km/h</div></div>
              <div className="bg-[#f6f9f6] rounded-lg p-3"><div className="text-[11px] text-[#63786a] flex items-center gap-1"><Thermometer className="w-3 h-3"/>UV</div><div className="font-semibold mt-1">{c.uv_index}</div></div>
            </div>
            <div className="bg-[#f6f9f6] rounded-lg p-3 text-sm">
              <div className="text-[11px] text-[#63786a] mb-1">Humidité du sol (repère)</div>
              <div className="text-[#24382c]">{c.soil_moisture_level}</div>
            </div>
            <div className="bg-[#f6f9f6] rounded-lg p-3 text-sm">
              <div className="text-[11px] text-[#63786a] mb-1 flex items-center gap-1"><Calendar className="w-3 h-3"/>Fenêtre de semis (hivernage)</div>
              <div className="text-[#24382c]">{c.planting_window}</div>
            </div>
            <div className="flex flex-wrap gap-2"><ConfidencePill confidence={weather.confidence} />{weather.live_unavailable && <span className="chip bg-slate-100 border-slate-300 text-slate-600">Direct indisponible, normale affichée</span>}</div>
            <SourceBlock source={weather.source_detail || { 'Source': weather.source }} compact />
            <AgentReferral referral={weather.agent_referral} />
          </div>

          <div className="lg:col-span-7 card p-5">
            <h3 className="font-semibold text-[#10241a] mb-4">Prévisions 7 jours</h3>
            <div className="space-y-2">
              {(weather.forecast_7days || []).map((d, i) => (
                <div key={i} className="flex items-center justify-between gap-3 bg-[#f6f9f6] rounded-lg px-3 py-2.5 text-sm">
                  <div className="w-28 text-[#3f5648]">{d.label || d.day}</div>
                  <div className="flex-1 text-[#63786a]">{d.condition}</div>
                  <div className="w-20 text-right text-sky-300">{d.rain_prob}% pluie</div>
                  <div className="w-24 text-right text-[#10241a] font-medium">{d.temp_min}° / {d.temp_max}°</div>
                </div>
              ))}
            </div>
            <p className="text-[11px] text-[#7b8e81] mt-4">{weather.advisory}</p>
          </div>
        </div>
      )}
      {loading && !weather && <div className="card p-8 text-center text-[#63786a]">Chargement…</div>}
    </div>
  );
}
