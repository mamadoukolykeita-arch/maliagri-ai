import React, { useEffect, useMemo, useState } from 'react';
import { Camera, Upload, AlertTriangle, Leaf, CheckCircle2, Info, ScanLine } from 'lucide-react';
import { ConfidencePill, SourceBlock, AgentReferral } from './SourceBadge';
import { loadResults, saveResult } from '../lib/referenceCache';

const SEVERITY = {
  'Nul': 'bg-emerald-950/60 border-emerald-800 text-emerald-300',
  'Faible': 'bg-emerald-950/60 border-emerald-800 text-emerald-300',
  'Moyen': 'bg-amber-950/30 border-amber-800 text-amber-300',
  'Élevé': 'bg-orange-950/30 border-orange-800 text-orange-300',
  'Critique': 'bg-red-950/40 border-red-800 text-red-300',
};

export default function DiseaseDetector() {
  const [ref, setRef] = useState({ symptom_tags: [], crops: [] });
  const [crop, setCrop] = useState('');
  const [symptoms, setSymptoms] = useState([]);
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(() => loadResults().disease || null);
  const [error, setError] = useState('');

  useEffect(() => { (async () => { try { const r = await fetch('/api/reference'); if (r.ok) setRef(await r.json()); } catch {} })(); }, []);
  useEffect(() => {
    if (!file) { setPreview(''); return; }
    const u = URL.createObjectURL(file);
    setPreview(u);
    return () => URL.revokeObjectURL(u);
  }, [file]);

  const toggle = (id) => setSymptoms(s => s.includes(id) ? s.filter(x => x !== id) : [...s, id]);

  const diagnose = async (e) => {
    e.preventDefault();
    setLoading(true); setError(''); setResult(null);
    try {
      const fd = new FormData();
      if (crop) fd.append('crop', crop);
      if (symptoms.length) fd.append('symptoms', symptoms.join(','));
      if (file) fd.append('file', file);
      const r = await fetch('/api/disease/analyze', { method: 'POST', body: fd });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || 'Diagnostic impossible');
      setResult(d); saveResult('disease', d);
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
  };

  const diag = result?.diagnosis;
  const scan = result?.scan;
  const probs = useMemo(() => {
    if (!scan?.probabilities) return [];
    return Object.entries(scan.probabilities).slice(0, 4);
  }, [scan]);

  const nameMap = {
    chenille_legionnaire: "Chenille légionnaire",
    mildiou: "Mildiou",
    rouille: "Rouille",
    virose_riz: "Virose du riz",
    anthracnose: "Anthracnose",
    alternariose: "Alternariose",
    fusariose: "Fusariose",
    plante_saine: "Plante saine",
  };

  return (
    <div className="space-y-6">
      <div className="card p-6">
        <p className="text-emerald-400 text-xs font-semibold uppercase tracking-wide mb-1">SENEKELA IA · Scan feuille</p>
        <h2 className="text-2xl font-bold text-white">Scanner une feuille</h2>
        <p className="text-sm text-slate-400 mt-1 max-w-2xl">Prenez ou importez une photo de feuille. L'image est analysée par <span className="text-slate-200">OpenCV</span> (couleurs, taches, texture) puis comparée à un modèle entraîné. Vous pouvez ajouter des symptômes pour affiner.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 card p-5">
          <form onSubmit={diagnose} className="space-y-4">
            <div>
              <label className="label">Photo de la feuille</label>
              <label className="block rounded-xl border border-dashed border-emerald-800 bg-[#0b1a13] hover:border-emerald-600 cursor-pointer overflow-hidden">
                {preview ? (
                  <div className="relative">
                    <img src={preview} alt="Aperçu feuille" className="w-full h-52 object-cover" />
                    <div className="absolute bottom-2 left-2 chip bg-black/50 border-slate-600 text-slate-100"><Camera className="w-3 h-3 mr-1" />Changer la photo</div>
                  </div>
                ) : (
                  <div className="h-44 flex flex-col items-center justify-center gap-2 text-slate-300">
                    <div className="w-12 h-12 rounded-full bg-emerald-950 flex items-center justify-center"><Upload className="w-5 h-5 text-emerald-400" /></div>
                    <div className="text-sm font-medium">Importer / prendre une photo</div>
                    <div className="text-xs text-slate-500">JPG ou PNG, net et bien éclairé</div>
                  </div>
                )}
                <input type="file" accept="image/*" capture="environment" className="hidden" onChange={e => setFile(e.target.files?.[0] || null)} />
              </label>
            </div>

            <div>
              <label className="label">Culture (recommandé)</label>
              <select className="input" value={crop} onChange={e => setCrop(e.target.value)}>
                <option value="">Toutes / je ne sais pas</option>
                {(ref.crops || []).map(c => <option key={c.name} value={c.name}>{c.name}</option>)}
              </select>
            </div>

            <div>
              <label className="label">Symptômes visibles (optionnel, améliore le résultat)</label>
              <div className="space-y-2 max-h-56 overflow-auto pr-1">
                {(ref.symptom_tags || []).map(t => (
                  <label key={t.id} className={`flex items-start gap-3 p-2.5 rounded-lg border cursor-pointer text-sm ${symptoms.includes(t.id) ? 'border-emerald-600 bg-emerald-950/40 text-white' : 'border-emerald-900/40 bg-[#0b1a13] text-slate-300'}`}>
                    <input type="checkbox" className="mt-0.5 accent-emerald-500" checked={symptoms.includes(t.id)} onChange={() => toggle(t.id)} />
                    <span>{t.label}</span>
                  </label>
                ))}
              </div>
            </div>

            {error && <div className="text-sm text-red-300 bg-red-950/40 border border-red-900/50 rounded-lg p-3">{error}</div>}
            <button type="submit" disabled={loading || (!file && symptoms.length === 0)} className="btn-primary flex items-center justify-center gap-2">
              <ScanLine className="w-4 h-4" />{loading ? 'Analyse en cours…' : 'Scanner la feuille'}
            </button>
            <p className="text-[11px] text-slate-500 flex gap-2"><Info className="w-3.5 h-3.5 mt-0.5 shrink-0" />Résultat indicatif. Pour une confirmation sûre, consultez un agent agricole.</p>
          </form>
        </div>

        <div className="lg:col-span-7 space-y-4">
          {diag ? (
            <div className="card p-5 space-y-4">
              <div className="flex items-start justify-between gap-4 flex-wrap">
                <div>
                  <p className="text-xs text-emerald-400 font-semibold mb-1">Résultat du scan</p>
                  <h3 className="text-xl font-bold text-white flex items-center gap-2"><Leaf className="w-5 h-5 text-emerald-400" />{diag.disease_name}</h3>
                  <p className="text-sm text-slate-400 mt-1">{diag.scientific_name} · {diag.crop}</p>
                </div>
                <div className="text-right space-y-2">
                  <div className={`chip ${SEVERITY[diag.severity] || SEVERITY['Moyen']}`}>Sévérité : {diag.severity}</div>
                  <div><ConfidencePill confidence={diag.confidence} /></div>
                </div>
              </div>

              {scan?.quality && <div className={`rounded-lg p-3 text-xs border ${scan.quality.level === 'Bon' ? 'bg-emerald-950/20 border-emerald-900/50 text-emerald-200' : 'bg-amber-950/20 border-amber-900/50 text-amber-200'}`}>
                Qualité de la photo : <strong>{scan.quality.level}</strong>{scan.quality.issues?.length ? ` (${scan.quality.issues.join(', ')})` : ' — cadrage et netteté satisfaisants'}.
              </div>}

              <AgentReferral referral={diag.agent_referral} always />
              <SourceBlock source={diag.source} compact />

              {probs.length > 0 && (
                <div className="bg-[#0b1a13] rounded-lg p-4">
                  <div className="text-xs font-semibold text-slate-200 mb-3">Analyse image (modèle entraîné)</div>
                  <div className="space-y-2">
                    {probs.map(([k, v]) => (
                      <div key={k}>
                        <div className="flex justify-between text-xs text-slate-300 mb-1"><span>{nameMap[k] || k}</span><span>{v}%</span></div>
                        <div className="h-2 bg-slate-800 rounded-full overflow-hidden"><div className="h-full bg-emerald-500 rounded-full" style={{ width: `${Math.min(100, v)}%` }} /></div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {scan?.features && (
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                  <div className="bg-[#0b1a13] rounded-lg p-2.5"><div className="text-[11px] text-slate-400">Vert sain</div><div className="font-semibold">{scan.features.green_ratio}%</div></div>
                  <div className="bg-[#0b1a13] rounded-lg p-2.5"><div className="text-[11px] text-slate-400">Jaunissement</div><div className="font-semibold">{scan.features.yellow_ratio}%</div></div>
                  <div className="bg-[#0b1a13] rounded-lg p-2.5"><div className="text-[11px] text-slate-400">Brun/nécrose</div><div className="font-semibold">{scan.features.brown_ratio}%</div></div>
                  <div className="bg-[#0b1a13] rounded-lg p-2.5"><div className="text-[11px] text-slate-400">Taches détectées</div><div className="font-semibold">{scan.features.spot_count}</div></div>
                </div>
              )}

              {diag.selected_symptoms?.length > 0 && <div className="text-xs text-slate-300"><span className="text-slate-400">Symptômes :</span> {diag.selected_symptoms.join(' · ')}</div>}

              <div className="bg-[#0b1a13] rounded-lg p-4"><div className="text-xs font-semibold text-amber-300 flex items-center gap-2 mb-1"><AlertTriangle className="w-4 h-4" />Symptômes typiques</div><p className="text-sm text-slate-200">{diag.symptoms}</p></div>
              <div className="bg-[#0b1a13] rounded-lg p-4"><div className="text-xs font-semibold text-emerald-300 flex items-center gap-2 mb-1"><Leaf className="w-4 h-4" />Traitement biologique</div><p className="text-sm text-slate-200">{diag.organic_treatment}</p></div>
              <div className="bg-[#0b1a13] rounded-lg p-4"><div className="text-xs font-semibold text-sky-300 flex items-center gap-2 mb-1"><CheckCircle2 className="w-4 h-4" />Traitement chimique (si nécessaire)</div><p className="text-sm text-slate-200">{diag.chemical_treatment}</p></div>
              <div className="bg-[#0b1a13] rounded-lg p-4"><div className="text-xs font-semibold text-slate-200 mb-1">Prévention</div><p className="text-sm text-slate-200">{diag.prevention}</p></div>

              {diag.differentials?.length > 0 && <div className="text-xs text-slate-400">À envisager aussi : {diag.differentials.map(d => `${d.name} (${d.score}%)`).join(', ')}.</div>}
              <p className="text-[11px] text-slate-500">Méthode : {result.method}. Modèle entraîné sur {scan?.model?.meta?.n_samples || '—'} échantillons (précision test {scan?.model?.meta?.accuracy_test ? Math.round(scan.model.meta.accuracy_test*100)+'%' : '—'}). Diagnostic indicatif.</p>
            </div>
          ) : (
            <div className="card p-10 text-center text-slate-400">
              <ScanLine className="w-10 h-10 text-emerald-500 mx-auto mb-3" />
              <p className="font-medium text-slate-200">Aucun scan pour l’instant</p>
              <p className="text-sm mt-1">Ajoutez une photo de feuille, puis lancez le scan.</p>
              <div className="mt-6 grid grid-cols-3 gap-3 text-xs text-left max-w-md mx-auto">
                <div className="bg-[#0b1a13] rounded-lg p-3"><div className="text-emerald-400 font-semibold mb-1">1. Photo</div>Feuille nette, bien éclairée.</div>
                <div className="bg-[#0b1a13] rounded-lg p-3"><div className="text-emerald-400 font-semibold mb-1">2. Analyse</div>OpenCV détecte couleurs/taches.</div>
                <div className="bg-[#0b1a13] rounded-lg p-3"><div className="text-emerald-400 font-semibold mb-1">3. Conseil</div>Traitement & prévention.</div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
