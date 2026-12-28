import React, { useEffect, useState } from 'react';
import { MapPin, CloudRain, Thermometer, Sprout } from 'lucide-react';

export default function MaliMap() {
  const [regions, setRegions] = useState([]);
  const [selected, setSelected] = useState(null);

  useEffect(() => {
    (async () => {
      try {
        const r = await fetch('/api/reference');
        if (r.ok) {
          const d = await r.json();
          setRegions(d.regions || []);
          setSelected(d.regions?.[0] || null);
        }
      } catch {}
    })();
  }, []);

  return (
    <div className="space-y-6">
      <div className="card p-6">
        <p className="text-emerald-700 text-xs font-semibold uppercase tracking-wide mb-1">SENEKELA IA · Régions</p>
        <h2 className="text-2xl font-bold text-[#10241a]">Repères agronomiques par région</h2>
        <p className="text-sm text-[#63786a] mt-1 max-w-2xl">Données indicatives issues du référentiel local (pluviométrie, sols dominants, cultures adaptées).</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 card p-5">
          <h3 className="font-semibold text-[#10241a] mb-3 flex items-center gap-2"><MapPin className="w-4 h-4 text-emerald-700" />Régions du Mali</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {regions.map((r) => (
              <button key={r.name} onClick={() => setSelected(r)}
                className={`text-left p-3 rounded-lg border transition-colors ${selected?.name === r.name ? 'border-emerald-600 bg-emerald-50' : 'border-[#d9e5da] bg-[#f6f9f6] hover:border-emerald-300'}`}>
                <div className="font-medium text-[#172b20]">{r.name}</div>
                <div className="text-[11px] text-[#63786a] mt-0.5">{r.zone}</div>
              </button>
            ))}
          </div>
        </div>

        <div className="lg:col-span-7">
          {selected ? (
            <div className="card p-5 space-y-4">
              <div>
                <p className="text-xs text-emerald-700 font-semibold mb-1">Fiche région</p>
                <h3 className="text-2xl font-bold text-[#10241a]">{selected.name}</h3>
                <p className="text-sm text-[#63786a] mt-1">{selected.zone} · fenêtre de culture ~{selected.growing_days} jours</p>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                <div className="bg-[#f6f9f6] rounded-lg p-3">
                  <div className="text-[11px] text-[#63786a] flex items-center gap-1"><CloudRain className="w-3 h-3" />Pluie annuelle</div>
                  <div className="font-semibold text-[#10241a] mt-1">{selected.rainfall_min_mm}–{selected.rainfall_max_mm} mm</div>
                </div>
                <div className="bg-[#f6f9f6] rounded-lg p-3">
                  <div className="text-[11px] text-[#63786a] flex items-center gap-1"><Thermometer className="w-3 h-3" />Temp. moyenne</div>
                  <div className="font-semibold text-[#10241a] mt-1">{selected.temp_c}°C</div>
                </div>
                <div className="bg-[#f6f9f6] rounded-lg p-3">
                  <div className="text-[11px] text-[#63786a]">Saison des pluies</div>
                  <div className="font-semibold text-[#10241a] mt-1 text-sm">{selected.season_start} → {selected.season_end}</div>
                </div>
              </div>

              <div className="bg-[#f6f9f6] rounded-lg p-4">
                <div className="text-xs font-semibold text-[#24382c] mb-2">Sols dominants</div>
                <div className="flex flex-wrap gap-2">
                  {selected.dominant_soils.map(s => <span key={s} className="chip bg-slate-100 border-slate-300 text-[#24382c]">{s}</span>)}
                </div>
              </div>

              <div className="bg-[#f6f9f6] rounded-lg p-4">
                <div className="text-xs font-semibold text-emerald-800 mb-2 flex items-center gap-2"><Sprout className="w-4 h-4" />Cultures courantes / adaptées</div>
                <div className="flex flex-wrap gap-2">
                  {selected.main_crops.map(c => <span key={c} className="chip bg-emerald-50 border-emerald-300 text-emerald-800">{c}</span>)}
                </div>
              </div>

              <p className="text-[11px] text-[#7b8e81]">Repères de planification. Pour un conseil précis, utilisez l’onglet Recommandation avec votre sol, surface et budget.</p>
            </div>
          ) : (
            <div className="card p-10 text-center text-[#63786a]">Chargement du référentiel…</div>
          )}
        </div>
      </div>
    </div>
  );
}
