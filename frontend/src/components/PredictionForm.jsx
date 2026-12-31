import React, { useEffect, useState } from 'react';
import { Sprout, Calculator, Save, Clock, Download, AlertTriangle, CheckCircle2 } from 'lucide-react';
import { ConfidencePill, SourceBlock, AgentReferral } from './SourceBadge';
import PageHeader from './PageHeader';
import { loadReference, saveReference, saveResult, loadResults } from '../lib/referenceCache';

const fmt = (v) => new Intl.NumberFormat('fr-FR').format(Math.round(v || 0)) + ' FCFA';
const num = (v) => new Intl.NumberFormat('fr-FR').format(v || 0);

export default function PredictionForm({ embedded = false }) {
  const cachedRef = loadReference()?.data;
  const [ref, setRef] = useState(cachedRef || { regions: [], soils: [], seasons: [] });
  const [form, setForm] = useState({ region: 'Sikasso', soil: 'Argilo-limoneux', area_ha: 2, budget_fcfa: 500000, season: "Hivernage (Saison des pluies)" });
  const [result, setResult] = useState(() => loadResults().prediction || null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [history, setHistory] = useState([]);
  const [notice, setNotice] = useState('');

  const loadHistory = async () => {
    try { const r = await fetch('/api/analyses?limit=10'); if (r.ok) setHistory(await r.json()); } catch {}
  };

  useEffect(() => {
    (async () => {
      try {
        const r = await fetch('/api/reference');
        if (r.ok) {
          const d = await r.json();
          setRef(d); saveReference(d);
          setForm(f => ({ ...f, region: d.regions[0]?.name || f.region, soil: d.soils[0]?.name || f.soil, season: d.seasons[0] || f.season }));
        }
      } catch {}
      loadHistory();
    })();
  }, []);

  const analyze = async (e) => {
    e?.preventDefault();
    setLoading(true); setError(''); setNotice('');
    try {
      const r = await fetch('/api/prediction/predict', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ ...form, area_ha: Number(form.area_ha), budget_fcfa: Number(form.budget_fcfa) }) });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || 'Erreur lors du calcul');
      setResult(d); saveResult('prediction', d);
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
  };

  const save = async () => {
    if (!result) return;
    const p = result.primary_recommendation;
    const payload = { ...result.query, recommended_crop: p.crop, compatibility_score: p.compatibility_score, estimated_net_profit_fcfa: p.estimated_net_profit_fcfa };
    const r = await fetch('/api/analyses', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
    if (r.ok) { setNotice('Analyse enregistrée dans l’historique.'); loadHistory(); }
    else setNotice("Impossible d'enregistrer l'analyse.");
  };

  const primary = result?.primary_recommendation;

  return (
    <div className="space-y-6">
      {!embedded && (
        <PageHeader eyebrow="Recommandation" title="Quelle culture pour ma parcelle ?" subtitle="Calcul basé sur le référentiel agronomique local (région, sol, saison, budget). Les résultats sont indicatifs." />
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 card p-5 space-y-4">
          <div className="flex items-center gap-2 pb-3 border-b border-[#e6ece3]">
            <Calculator className="w-4 h-4 text-emerald-700" />
            <h3 className="font-semibold text-[#102a20]">Paramètres</h3>
          </div>
          <form onSubmit={analyze} className="space-y-4">
            <div>
              <label className="label">Région</label>
              <select className="input" value={form.region} onChange={e => setForm({ ...form, region: e.target.value })}>
                {(ref.regions.length ? ref.regions.map(r => r.name) : ['Sikasso','Ségou','Koulikoro','Kayes','Mopti','Tombouctou','Gao','Kidal','Bamako','Ménaka']).map(r => <option key={r} value={r}>{r}</option>)}
              </select>
            </div>
            <div>
              <label className="label">Type de sol</label>
              <select className="input" value={form.soil} onChange={e => setForm({ ...form, soil: e.target.value })}>
                {(ref.soils.length ? ref.soils.map(s => s.name) : ['Argilo-limoneux','Argileux','Limoneux','Sablonneux','Ferrugineux']).map(s => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="label">Superficie (ha)</label>
                <input className="input" type="number" min="0.1" max="1000" step="0.1" value={form.area_ha} onChange={e => setForm({ ...form, area_ha: e.target.value })} />
              </div>
              <div>
                <label className="label">Budget (FCFA)</label>
                <input className="input" type="number" min="0" step="10000" value={form.budget_fcfa} onChange={e => setForm({ ...form, budget_fcfa: e.target.value })} />
              </div>
            </div>
            <div>
              <label className="label">Saison</label>
              <select className="input" value={form.season} onChange={e => setForm({ ...form, season: e.target.value })}>
                {(ref.seasons.length ? ref.seasons : ["Hivernage (Saison des pluies)", "Saison sèche fraîche", "Saison sèche chaude"]).map(s => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
            {error && <div className="text-sm text-red-900 bg-red-50 border border-red-300 rounded-lg p-3">{error}</div>}
            <button type="submit" disabled={loading} className="btn-primary">{loading ? 'Calcul en cours…' : 'Calculer la recommandation'}</button>
          </form>
        </div>

        <div className="lg:col-span-7 space-y-4">
          {primary ? (
            <>
              <div className="card p-5">
                <div className="flex items-start justify-between gap-4 flex-wrap">
                  <div>
                    <p className="text-xs text-emerald-700 font-semibold mb-1">Culture recommandée</p>
                    <h3 className="text-2xl font-bold text-[#102a20] flex items-center gap-2"><Sprout className="w-6 h-6 text-emerald-700" />{primary.crop}</h3>
                    <p className="text-sm text-[#65776c] mt-1">{primary.description}</p>
                  </div>
                  <div className="text-right">
                    <div className="text-xs text-[#65776c]">Score d'adéquation</div>
                    <div className="text-2xl font-bold text-emerald-800">{primary.compatibility_score}/100</div>
                  </div>
                </div>

                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-5">
                  <div className="bg-[#f7f9f5] rounded-lg p-3"><div className="text-[11px] text-[#65776c]">Rendement estimé</div><div className="font-semibold text-[#102a20] mt-1">{primary.yield_per_ha_tons} t/ha</div><div className="text-[11px] text-[#7b8e81]">Total {primary.total_yield_tons} t</div></div>
                  <div className="bg-[#f7f9f5] rounded-lg p-3"><div className="text-[11px] text-[#65776c]">Revenu estimé</div><div className="font-semibold text-emerald-800 mt-1">{fmt(primary.estimated_revenue_fcfa)}</div><div className="text-[11px] text-[#7b8e81]">{num(primary.market_price_per_kg_fcfa)} FCFA/kg</div></div>
                  <div className="bg-[#f7f9f5] rounded-lg p-3"><div className="text-[11px] text-[#65776c]">Coût estimé</div><div className="font-semibold text-[#102a20] mt-1">{fmt(primary.estimated_cost_fcfa)}</div><div className="text-[11px] text-[#7b8e81]">{primary.duration_days} jours</div></div>
                  <div className="bg-[#f7f9f5] rounded-lg p-3"><div className="text-[11px] text-[#65776c]">Bénéfice net</div><div className={`font-semibold mt-1 ${primary.estimated_net_profit_fcfa >= 0 ? 'text-[#b87b19]' : 'text-red-900'}`}>{fmt(primary.estimated_net_profit_fcfa)}</div><div className="text-[11px] text-[#7b8e81]">ROI {primary.roi_percentage}%</div></div>
                </div>

                <div className="mt-4 flex flex-wrap gap-2">
                  <span className={`chip ${primary.budget_covered ? 'bg-emerald-50 border-emerald-300 text-emerald-800' : 'bg-red-50 border-red-300 text-red-900'}`}>
                    {primary.budget_covered ? <CheckCircle2 className="w-3 h-3 mr-1" /> : <AlertTriangle className="w-3 h-3 mr-1" />}
                    {primary.budget_covered ? 'Budget suffisant' : `Budget insuffisant (manque ${fmt(primary.budget_gap_fcfa)})`}
                  </span>
                  {primary.irrigation_required && <span className="chip bg-sky-50 border-sky-300 text-sky-900">Irrigation requise</span>}
                  <span className="chip bg-slate-100 border-slate-300 text-slate-700">Sécheresse : {primary.drought_tolerance}</span>
                </div>

                {primary.warnings?.length > 0 && (
                  <div className="mt-4 bg-amber-50 border border-amber-300 rounded-lg p-3">
                    <div className="text-xs font-semibold text-[#b87b19] mb-1">Points d'attention</div>
                    <ul className="text-xs text-[#5c3d0c] space-y-1 list-disc pl-4">{primary.warnings.map((w,i)=><li key={i}>{w}</li>)}</ul>
                  </div>
                )}

                <div className="mt-4 flex flex-wrap items-center gap-2">
                  <ConfidencePill confidence={primary.confidence} />
                  {primary.source?.market_price && <span className={`chip ${String(primary.source.market_price.confidence || '').includes('Réel') ? 'bg-emerald-50 border-emerald-300 text-emerald-800' : 'bg-slate-100 border-slate-300 text-slate-700'}`}>Prix {String(primary.source.market_price.confidence || '').includes('Réel') ? 'observé' : 'indicatif'} {primary.source.market_price.region} : {num(primary.source.market_price.price_fcfa_kg)} FCFA/kg · relevé {primary.source.market_price.survey_date}</span>}
                  {primary.source?.faostat_yield_2024 && <span className="chip bg-emerald-50 border-emerald-300 text-emerald-800">Rendement réel FAOSTAT 2024 : {primary.source.faostat_yield_2024}</span>}
                </div>

                <div className="mt-3 space-y-2">
                  <AgentReferral referral={primary.confidence} />
                  <SourceBlock source={primary.source} compact />
                </div>

                <div className="mt-4 flex flex-wrap items-center gap-3">
                  <button onClick={save} className="btn-secondary inline-flex items-center gap-2"><Save className="w-3.5 h-3.5" />Enregistrer</button>
                  {notice && <span className="text-xs text-emerald-800">{notice}</span>}
                </div>
              </div>

              <div className="card p-5">
                <h4 className="font-semibold text-[#102a20] mb-3">Autres cultures adaptées</h4>
                <div className="space-y-2">
                  {result.all_recommendations.slice(1).map((c) => (
                    <div key={c.crop} className="flex items-center justify-between gap-3 bg-[#f7f9f5] rounded-lg p-3">
                      <div>
                        <div className="font-medium text-[#172b20]">{c.rank}. {c.crop} <span className="text-xs text-[#7b8e81]">· {c.category}</span></div>
                        <div className="text-xs text-[#65776c] mt-0.5">Rendement {c.yield_per_ha_tons} t/ha · Bénéfice {fmt(c.estimated_net_profit_fcfa)}{!c.budget_covered ? ' · budget insuffisant' : ''}</div>
                      </div>
                      <div className="text-sm font-semibold text-emerald-800">{c.compatibility_score}/100</div>
                    </div>
                  ))}
                </div>
                <div className="mt-4 bg-[#f7f9f5] rounded-lg p-3 text-xs text-[#3f5648]">
                  <span className="text-[#65776c]">Fenêtre de semis :</span> <span className="text-[#102a20] font-medium">{result.sowing_window}</span>
                </div>
                {result.cautions?.length > 0 && <div className="mt-2 text-xs text-[#8a5a10]">{result.cautions.join(' ')}</div>}
                <p className="text-xs text-[#7b8e81] mt-3">{result.regional_insight}</p>
                <p className="text-[11px] text-[#7b8e81] mt-1">Méthode : {result.method?.name} · Référentiel {result.method?.reference_version} ({result.method?.updated}).</p>
              </div>
            </>
          ) : (
            <div className="card p-10 text-center text-[#65776c]">
              <Sprout className="w-10 h-10 text-emerald-500 mx-auto mb-3" />
              <p>Renseignez la parcelle puis lancez le calcul.</p>
            </div>
          )}
        </div>
      </div>

      <div className="card p-5">
        <div className="flex items-center justify-between gap-3 mb-3">
          <h3 className="font-semibold text-[#102a20] flex items-center gap-2"><Clock className="w-4 h-4 text-emerald-700" />Historique des analyses</h3>
          <a href="/api/analyses/export.csv" className="btn-secondary inline-flex items-center gap-2"><Download className="w-3.5 h-3.5" />Exporter CSV</a>
        </div>
        {history.length === 0 ? <p className="text-sm text-[#65776c]">Aucune analyse enregistrée.</p> : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead><tr className="text-left text-[#65776c] border-b border-[#e6ece3]">
                <th className="py-2 pr-3">Date</th><th className="py-2 pr-3">Région</th><th className="py-2 pr-3">Culture</th><th className="py-2 pr-3">Score</th><th className="py-2">Bénéfice net</th>
              </tr></thead>
              <tbody>
                {history.map(h => (
                  <tr key={h.id} className="border-b border-[#e8efe9]">
                    <td className="py-2 pr-3 text-[#3f5648]">{(h.created_at||'').replace('T',' ').slice(0,16)}</td>
                    <td className="py-2 pr-3">{h.region}</td>
                    <td className="py-2 pr-3 text-emerald-800 font-medium">{h.recommended_crop}</td>
                    <td className="py-2 pr-3">{h.compatibility_score}/100</td>
                    <td className="py-2">{fmt(h.estimated_net_profit_fcfa)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
