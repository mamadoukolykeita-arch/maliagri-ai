import React, { useEffect, useState } from 'react';
import PageHeader from './PageHeader';
import { Store, CalendarClock, Search, AlertTriangle } from 'lucide-react';
import { ConfidencePill, AgentReferral } from './SourceBadge';
import { loadReference, saveReference } from '../lib/referenceCache';

const fmt = (v) => new Intl.NumberFormat('fr-FR').format(Math.round(v || 0)) + ' FCFA';

export default function MarketPrices() {
  const cached = loadReference()?.data || {};
  const [ref, setRef] = useState(cached);
  const [region, setRegion] = useState('');
  const [crop, setCrop] = useState('');
  const [data, setData] = useState(null);
  const [offline, setOffline] = useState(!navigator.onLine);

  useEffect(() => {
    (async () => {
      try {
        const r = await fetch('/api/reference');
        if (r.ok) { const d = await r.json(); setRef(d); saveReference(d); }
      } catch {}
    })();
  }, []);

  useEffect(() => {
    let alive = true;
    const qs = new URLSearchParams();
    if (region) qs.set('region', region);
    if (crop) qs.set('crop', crop);
    (async () => {
      try {
        const r = await fetch(`/api/markets?${qs}`);
        if (r.ok && alive) setData(await r.json());
      } catch {
        // repli hors ligne sur le référentiel mis en cache
        if (alive) {
          const all = cached.market_prices || [];
          setData({ prices: all.filter(p => (!region || p.region === region) && (!crop || p.crop === crop)),
            count: all.length, confidence: { level: 'Indicative', basis: 'Données mises en cache (mode hors ligne)' },
            source_note: 'Prix indicatifs de planification, datés.', offline: true });
        }
      }
    })();
    return () => { alive = false; };
  }, [region, crop]);

  const rows = data?.prices || [];

  return (
    <div className="space-y-6">
      <PageHeader eyebrow="Marchés" title="Prix des marchés par région" subtitle="Prix réels observés (WFP/PAM VAM Mali) quand disponibles, sinon estimation indicative — avec marché, date et source pour chaque ligne." />

      <div className="card p-4 flex flex-col sm:flex-row gap-3 items-end">
        <div className="flex-1">
          <label className="label">Région</label>
          <select className="input" value={region} onChange={e => setRegion(e.target.value)}>
            <option value="">Toutes les régions</option>
            {(ref.regions || []).map(r => <option key={r.name} value={r.name}>{r.name}</option>)}
          </select>
        </div>
        <div className="flex-1">
          <label className="label">Culture</label>
          <select className="input" value={crop} onChange={e => setCrop(e.target.value)}>
            <option value="">Toutes les cultures</option>
            {(ref.crops || []).map(c => <option key={c.name} value={c.name}>{c.name}</option>)}
          </select>
        </div>
        <div className="text-xs text-[#65776c] flex items-center gap-1.5 pb-3"><Search className="w-3.5 h-3.5" />{data?.count ?? rows.length} relevé(s)</div>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <ConfidencePill confidence={data?.confidence || { level: 'Indicative', basis: 'Prix de planification' }} />
        {offline && <span className="chip bg-sky-50 border-sky-300 text-sky-900">Données hors ligne (cache)</span>}
      </div>

      <div className="card p-5 overflow-x-auto">
        {rows.length ? (
          <table className="w-full text-sm">
            <thead><tr className="text-left text-[#65776c] border-b border-[#e6ece3] text-xs">
              <th className="py-2 pr-3">Région</th><th className="py-2 pr-3">Culture</th><th className="py-2 pr-3">Marché</th>
              <th className="py-2 pr-3">Prix / kg</th><th className="py-2 pr-3">Date de relevé</th><th className="py-2">Source</th>
            </tr></thead>
            <tbody>
              {rows.map(p => (
                <tr key={`${p.region}-${p.crop}`} className="border-b border-[#e8efe9]">
                  <td className="py-2.5 pr-3 font-medium text-[#172b20]">{p.region}</td>
                  <td className="py-2.5 pr-3 text-emerald-800 font-medium">{p.crop}</td>
                  <td className="py-2.5 pr-3 text-[#3f5648]">{p.market}</td>
                  <td className="py-2.5 pr-3 text-[#102a20] font-semibold">{fmt(p.price_fcfa_kg)}</td>
                  <td className="py-2.5 pr-3 text-[#3f5648] flex items-center gap-1"><CalendarClock className="w-3.5 h-3.5 text-[#7b8e81]" />{p.survey_date}</td>
                  <td className="py-2.5 text-xs text-[#65776c]">
                    <div className="flex items-center gap-2">
                      {String(p.confidence).includes('Réel') ? <span className="chip bg-emerald-50 border-emerald-300 text-emerald-800">Réel</span> : <span className="chip bg-amber-50 border-amber-300 text-amber-900">Indicatif</span>}
                      <span className="line-clamp-2">{p.url ? <a className="underline" href={p.url} target="_blank" rel="noreferrer">{p.source}</a> : p.source}</span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : <p className="text-sm text-[#65776c] py-6 text-center">Aucun relevé pour ces filtres.</p>}
      </div>

      <div className="card p-4 space-y-3">
        <div className="text-xs text-[#3f5648] flex items-start gap-2"><AlertTriangle className="w-4 h-4 text-[#b87b19] mt-0.5 shrink-0" />{data?.source_note || 'Prix indicatifs de planification ; vérifier le cours du jour au marché local.'}</div>
        {typeof data?.real_count === 'number' && (
          <div className="text-xs text-[#3f5648]"><span className="font-semibold text-emerald-800">{data.real_count} réel(s) observé(s)</span> (WFP/PAM VAM Mali) · <span className="font-semibold">{data.indicative_count}</span> indicatif(s). Les lignes réelles affichent la date et le marché du relevé.</div>
        )}
        <AgentReferral referral={{ required: true, message: data?.agent_referral || 'Avant une vente importante, confirmer le cours du jour auprès d\'une coopérative, d\'un commerçant agréé ou d\'un agent agricole local.' }} />
        <p className="text-[11px] text-[#7b8e81]">Sources : <a className="underline" href="https://data.humdata.org/dataset/wfp-food-prices-for-mali" target="_blank" rel="noreferrer">WFP/PAM VAM Food Prices Mali (HDX)</a> pour les relevés observés ; estimations de planification calibrées pour les combinaisons non couvertes.</p>
      </div>
    </div>
  );
}
