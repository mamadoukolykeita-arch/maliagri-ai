import React, { useEffect, useMemo, useState } from 'react';
import { Camera, Upload, AlertTriangle, Leaf, CheckCircle2, Info, ScanLine } from 'lucide-react';
import { ConfidencePill, SourceBlock, AgentReferral } from './SourceBadge';
import PageHeader from './PageHeader';
import { loadResults, saveResult } from '../lib/referenceCache';

const SEVERITY = {
  'Nul': 'bg-emerald-50 border-emerald-300 text-emerald-800',
  'Faible': 'bg-emerald-50 border-emerald-300 text-emerald-800',
  'Moyen': 'bg-amber-50 border-amber-300 text-amber-900',
  'Élevé': 'bg-orange-50 border-orange-300 text-orange-900',
  'Critique': 'bg-red-50 border-red-300 text-red-900',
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

  const runDiagnosis = async (selectedFile = file, selectedCrop = crop, selectedSymptoms = symptoms) => {
    if (!selectedFile && selectedSymptoms.length === 0) return;
    setLoading(true); setError(''); setResult(null);
    try {
      const fd = new FormData();
      if (selectedCrop) fd.append('crop', selectedCrop);
      if (selectedSymptoms.length) fd.append('symptoms', selectedSymptoms.join(','));
      if (selectedFile) fd.append('file', selectedFile);
      const r = await fetch('/api/disease/analyze', { method: 'POST', body: fd });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || 'Diagnostic impossible');
      setResult(d); saveResult('disease', d);
    } catch (err) { setError(err.message); }
    finally { setLoading(false); }
  };

  const diagnose = async (e) => {
    e.preventDefault();
    await runDiagnosis(file, crop, symptoms);
  };

  const onPickPhoto = (picked) => {
    const next = picked || null;
    setFile(next);
    if (next) {
      // Détection directe dès la photo sélectionnée
      runDiagnosis(next, crop, symptoms);
    }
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
      <PageHeader eyebrow="Diagnostic" title="Scanner une feuille" subtitle="Prenez ou importez une photo de feuille. L'image est analysée par OpenCV (couleurs, taches, texture) puis comparée à un modèle entraîné. Vous pouvez ajouter des symptômes pour affiner." />

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 card p-5">
          <form onSubmit={diagnose} className="space-y-4">
            <div>
              <label className="label">Photo de la feuille</label>
              <label className="block rounded-xl border border-dashed border-emerald-300 bg-[#f7f9f5] hover:border-emerald-500 cursor-pointer overflow-hidden">
                {preview ? (
                  <div className="relative">
                    <img src={preview} alt="Aperçu feuille" className="w-full h-52 object-cover" />
                    <div className="absolute bottom-2 left-2 chip bg-white/90 border-slate-300 text-[#102a20]"><Camera className="w-3 h-3 mr-1" />Changer la photo</div>
                    {loading && <div className="absolute inset-0 bg-white/60 flex items-center justify-center"><div className="chip bg-emerald-700 border-emerald-700 text-white"><ScanLine className="w-3 h-3 mr-1 animate-pulse" />Analyse en cours…</div></div>}
                  </div>
                ) : (
                  <div className="h-44 flex flex-col items-center justify-center gap-2 text-[#3f5648]">
                    <div className="w-12 h-12 rounded-full bg-emerald-50 flex items-center justify-center"><Upload className="w-5 h-5 text-emerald-700" /></div>
                    <div className="text-sm font-medium">Importer / prendre une photo</div>
                    <div className="text-xs text-[#7b8e81]">La détection se lance automatiquement</div>
                  </div>
                )}
                <input type="file" accept="image/*" capture="environment" className="hidden" onChange={e => onPickPhoto(e.target.files?.[0] || null)} />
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
                  <label key={t.id} className={`flex items-start gap-3 p-2.5 rounded-lg border cursor-pointer text-sm ${symptoms.includes(t.id) ? 'border-emerald-600 bg-emerald-50 text-[#102a20]' : 'border-[#e6ece3] bg-[#f7f9f5] text-[#3f5648]'}`}>
                    <input type="checkbox" className="mt-0.5 accent-emerald-500" checked={symptoms.includes(t.id)} onChange={() => toggle(t.id)} />
                    <span>{t.label}</span>
                  </label>
                ))}
              </div>
            </div>

            {error && <div className="text-sm text-red-900 bg-red-50 border border-red-300 rounded-lg p-3">{error}</div>}
            <button type="submit" disabled={loading || (!file && symptoms.length === 0)} className="btn-primary flex items-center justify-center gap-2">
              <ScanLine className="w-4 h-4" />{loading ? 'Analyse en cours…' : (file ? 'Relancer l’analyse' : 'Scanner la feuille')}
            </button>
            <p className="text-[11px] text-[#7b8e81] flex gap-2"><Info className="w-3.5 h-3.5 mt-0.5 shrink-0" />Dès que vous choisissez une photo, la détection se lance automatiquement. Résultat indicatif : pour confirmation, consultez un agent agricole.</p>
          </form>
        </div>

        <div className="lg:col-span-7 space-y-4">
          {diag ? (
            <div className="card p-5 space-y-4">
              <div className="flex items-start justify-between gap-4 flex-wrap">
                <div>
                  <p className="text-xs text-emerald-700 font-semibold mb-1">Résultat du scan</p>
                  <h3 className="text-xl font-bold text-[#102a20] flex items-center gap-2"><Leaf className="w-5 h-5 text-emerald-700" />{diag.disease_name}</h3>
                  <p className="text-sm text-[#65776c] mt-1">{diag.scientific_name} · {diag.crop}</p>
                </div>
                <div className="text-right space-y-2">
                  <div className={`chip ${SEVERITY[diag.severity] || SEVERITY['Moyen']}`}>Sévérité : {diag.severity}</div>
                  <div><ConfidencePill confidence={diag.confidence} /></div>
                </div>
              </div>

              {scan?.quality && <div className={`rounded-lg p-3 text-xs border ${scan.quality.level === 'Bon' ? 'bg-emerald-50 border-[#e6ece3] text-emerald-800' : 'bg-amber-50 border-amber-300 text-amber-900'}`}>
                Qualité de la photo : <strong>{scan.quality.level}</strong>{scan.quality.issues?.length ? ` (${scan.quality.issues.join(', ')})` : ' — cadrage et netteté satisfaisants'}.
              </div>}

              <AgentReferral referral={diag.agent_referral} always />
              <SourceBlock source={diag.source} compact />

              {probs.length > 0 && (
                <div className="bg-[#f7f9f5] rounded-lg p-4">
                  <div className="text-xs font-semibold text-[#24382c] mb-3">Analyse image (modèle entraîné)</div>
                  <div className="space-y-2">
                    {probs.map(([k, v]) => (
                      <div key={k}>
                        <div className="flex justify-between text-xs text-[#3f5648] mb-1"><span>{nameMap[k] || k}</span><span>{v}%</span></div>
                        <div className="h-2 bg-slate-200 rounded-full overflow-hidden"><div className="h-full bg-emerald-500 rounded-full" style={{ width: `${Math.min(100, v)}%` }} /></div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {scan?.features && (
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                  <div className="bg-[#f7f9f5] rounded-lg p-2.5"><div className="text-[11px] text-[#65776c]">Vert sain</div><div className="font-semibold">{scan.features.green_ratio}%</div></div>
                  <div className="bg-[#f7f9f5] rounded-lg p-2.5"><div className="text-[11px] text-[#65776c]">Jaunissement</div><div className="font-semibold">{scan.features.yellow_ratio}%</div></div>
                  <div className="bg-[#f7f9f5] rounded-lg p-2.5"><div className="text-[11px] text-[#65776c]">Brun/nécrose</div><div className="font-semibold">{scan.features.brown_ratio}%</div></div>
                  <div className="bg-[#f7f9f5] rounded-lg p-2.5"><div className="text-[11px] text-[#65776c]">Taches détectées</div><div className="font-semibold">{scan.features.spot_count}</div></div>
                </div>
              )}

              {diag.selected_symptoms?.length > 0 && <div className="text-xs text-[#3f5648]"><span className="text-[#65776c]">Symptômes :</span> {diag.selected_symptoms.join(' · ')}</div>}

              <div className="bg-[#f7f9f5] rounded-lg p-4"><div className="text-xs font-semibold text-[#b87b19] flex items-center gap-2 mb-1"><AlertTriangle className="w-4 h-4" />Symptômes typiques</div><p className="text-sm text-[#24382c]">{diag.symptoms}</p></div>
              <div className="bg-[#f7f9f5] rounded-lg p-4"><div className="text-xs font-semibold text-emerald-800 flex items-center gap-2 mb-1"><Leaf className="w-4 h-4" />Traitement biologique</div><p className="text-sm text-[#24382c]">{diag.organic_treatment}</p></div>
              <div className="bg-[#f7f9f5] rounded-lg p-4"><div className="text-xs font-semibold text-sky-700 flex items-center gap-2 mb-1"><CheckCircle2 className="w-4 h-4" />Traitement chimique (si nécessaire)</div><p className="text-sm text-[#24382c]">{diag.chemical_treatment}</p></div>
              <div className="bg-[#f7f9f5] rounded-lg p-4"><div className="text-xs font-semibold text-[#24382c] mb-1">Prévention</div><p className="text-sm text-[#24382c]">{diag.prevention}</p></div>

              {diag.differentials?.length > 0 && <div className="text-xs text-[#65776c]">À envisager aussi : {diag.differentials.map(d => `${d.name} (${d.score}%)`).join(', ')}.</div>}
              <p className="text-[11px] text-[#7b8e81]">Méthode : {result.method}. Modèle entraîné sur {scan?.model?.meta?.n_samples || '—'} échantillons (précision test {scan?.model?.meta?.accuracy_test ? Math.round(scan.model.meta.accuracy_test*100)+'%' : '—'}). Diagnostic indicatif.</p>
            </div>
          ) : (
            <div className="card p-10 text-center text-[#65776c]">
              <ScanLine className="w-10 h-10 text-emerald-500 mx-auto mb-3" />
              <p className="font-medium text-[#24382c]">Aucun scan pour l’instant</p>
              <p className="text-sm mt-1">Ajoutez une photo de feuille, puis lancez le scan.</p>
              <div className="mt-6 grid grid-cols-3 gap-3 text-xs text-left max-w-md mx-auto">
                <div className="bg-[#f7f9f5] rounded-lg p-3"><div className="text-emerald-700 font-semibold mb-1">1. Photo</div>Feuille nette, bien éclairée.</div>
                <div className="bg-[#f7f9f5] rounded-lg p-3"><div className="text-emerald-700 font-semibold mb-1">2. Analyse</div>OpenCV détecte couleurs/taches.</div>
                <div className="bg-[#f7f9f5] rounded-lg p-3"><div className="text-emerald-700 font-semibold mb-1">3. Conseil</div>Traitement & prévention.</div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
