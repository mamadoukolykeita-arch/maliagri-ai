import React, { useEffect, useState } from 'react';
import { CloudSun, Droplets, Wind, Thermometer, Calendar, RefreshCw } from 'lucide-react';
import { ConfidencePill, SourceBlock, AgentReferral } from './SourceBadge';
import PageHeader from './PageHeader';
import { loadReference, saveReference } from '../lib/referenceCache';

const FALLBACK_REGIONS = ["Sikasso","Ségou","Koulikoro","Kayes","Mopti","Tombouctou","Gao","Kidal","Bamako","Ménaka"];

export default function WeatherWidget() {
  const [regions, setRegions] = useState(FALLBACK_REGIONS);
  const [region, setRegion] = useState('Sikasso');
  const [weather, setWeather] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [live, setLive] = useState(true);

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
  useEffect(() => {
    fetch('/api/reference').then(r => r.ok ? r.json() : null).then(d => {
      if (d) {
        saveReference(d);
        if (Array.isArray(d.regions) && d.regions.length) setRegions(d.regions.map(r => r.name));
      }
    }).catch(() => {});
  }, []);

  const c = weather?.current;

  return (
    <div className="space-y-6">
      <PageHeader eyebrow="Météo" title="Climat et prévisions" subtitle="Données météo réelles en direct (Open-Meteo, repli MET Norway) par région, avec repli sur la normale saisonnière si le direct est indisponible."
        aside={<div className="flex gap-2 items-center">
          <button onClick={() => setLive(v => !v)} className={`btn-secondary inline-flex items-center gap-1.5 ${live ? '!bg-emerald-700 !text-white !border-emerald-700' : ''}`} title="Basculer entre données réelles en direct (Open-Meteo / MET Norway) et normales saisonnières">
            <RefreshCw className="w-3.5 h-3.5" />{live ? 'Données réelles (direct)' : 'Normale saisonnière'}
          </button>
          <select className="input md:w-48" value={region} onChange={e => setRegion(e.target.value)}>
            {regions.map(r => <option key={r} value={r}>{r}</option>)}
          </select>
        </div>} />

      {error && <div className="text-sm text-red-900 bg-red-50 border border-red-300 rounded-lg p-3">{error}</div>}

      {c && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-5 card p-5 space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-sm text-[#65776c]">{weather.region}</div>
                <div className="text-4xl font-bold text-[#102a20] mt-1">{c.temperature_celsius}°C</div>
                <div className="text-sm text-emerald-800 mt-1">{c.condition}</div>
              </div>
              <CloudSun className="w-14 h-14 text-[#b87b19]" />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="bg-[#f7f9f5] rounded-lg p-3"><div className="text-[11px] text-[#65776c] flex items-center gap-1"><Droplets className="w-3 h-3"/>Humidité</div><div className="font-semibold mt-1">{c.humidity_percentage}%</div></div>
              <div className="bg-[#f7f9f5] rounded-lg p-3"><div className="text-[11px] text-[#65776c] flex items-center gap-1"><CloudSun className="w-3 h-3"/>{c.rain_probability_pct != null ? 'Pluie' : 'Précipitation (jour)'}</div><div className="font-semibold mt-1">{c.rain_probability_pct != null ? `${c.rain_probability_pct}%` : (c.precipitation_mm != null ? `${c.precipitation_mm} mm` : '—')}</div></div>
              <div className="bg-[#f7f9f5] rounded-lg p-3"><div className="text-[11px] text-[#65776c] flex items-center gap-1"><Wind className="w-3 h-3"/>Vent</div><div className="font-semibold mt-1">{c.wind_speed_kmh} km/h</div></div>
              <div className="bg-[#f7f9f5] rounded-lg p-3"><div className="text-[11px] text-[#65776c] flex items-center gap-1"><Thermometer className="w-3 h-3"/>UV</div><div className="font-semibold mt-1">{c.uv_index}</div></div>
            </div>
            <div className="bg-[#f7f9f5] rounded-lg p-3 text-sm">
              <div className="text-[11px] text-[#65776c] mb-1">Humidité du sol (repère)</div>
              <div className="text-[#24382c]">{c.soil_moisture_level}</div>
            </div>
            <div className="bg-[#f7f9f5] rounded-lg p-3 text-sm">
              <div className="text-[11px] text-[#65776c] mb-1 flex items-center gap-1"><Calendar className="w-3 h-3"/>Fenêtre de semis (hivernage)</div>
              <div className="text-[#24382c]">{c.planting_window}</div>
            </div>
            <div className="flex flex-wrap gap-2"><ConfidencePill confidence={weather.confidence} />{weather.live_unavailable && <span className="chip bg-amber-50 border-amber-300 text-amber-900" title={weather.live_unavailable_reason || ''}>Direct indisponible{weather.live_unavailable_reason ? ` (${weather.live_unavailable_reason})` : ''} · normale saisonnière affichée</span>}</div>
            <SourceBlock source={weather.source_detail || { 'Source': weather.source }} compact />
            <AgentReferral referral={weather.agent_referral} />
          </div>

          <div className="lg:col-span-7 card p-5">
            <h3 className="font-semibold text-[#102a20] mb-4">Prévisions {(weather.forecast_7days || []).length || 7} jours</h3>
            <div className="space-y-2">
              {(weather.forecast_7days || []).map((d, i) => (
                <div key={i} className="flex items-center justify-between gap-3 bg-[#f7f9f5] rounded-lg px-3 py-2.5 text-sm">
                  <div className="w-28 text-[#3f5648]">{d.label || d.day}</div>
                  <div className="flex-1 text-[#65776c]">{d.condition}{d.estimated ? ' (normale)' : ''}</div>
                  <div className="w-20 text-right text-sky-700">{d.rain_prob != null ? `${d.rain_prob}% pluie` : (d.precipitation_mm != null ? `${d.precipitation_mm} mm` : '—')}</div>
                  <div className="w-24 text-right text-[#102a20] font-medium">{d.temp_min}° / {d.temp_max}°</div>
                </div>
              ))}
            </div>
            <p className="text-[11px] text-[#7b8e81] mt-4">{weather.advisory}</p>
          </div>
        </div>
      )}
      {loading && !weather && <div className="card p-8 text-center text-[#65776c]">Chargement…</div>}
    </div>
  );
}
