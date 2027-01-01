import React, { useEffect, useState } from 'react';
import { Camera, Sprout, ShieldCheck, AlertTriangle, ExternalLink, RefreshCw, Download, Upload, HardDrive } from 'lucide-react';
import PageHeader from './PageHeader';
import { loadReference, saveReference } from '../lib/referenceCache';

const LABELS = [
  ['chenille_legionnaire', "Chenille légionnaire d'automne"],
  ['mildiou', 'Mildiou foliaire'],
  ['rouille', 'Rouille foliaire'],
  ['virose_riz', 'Virose de la panachure jaune du riz'],
  ['anthracnose', 'Anthracnose'],
  ['alternariose', 'Alternariose / taches foliaires'],
  ['fusariose', 'Fusariose / flétrissement'],
  ['plante_saine', 'Culture saine'],
];

export default function FieldValidation() {
  const [ref, setRef] = useState(() => loadReference()?.data || { regions: [], crops: [] });
  const [status, setStatus] = useState(null);
  const [photos, setPhotos] = useState([]);
  const [yields, setYields] = useState([]);
  const [referrals, setReferrals] = useState({});
  const [evaluation, setEvaluation] = useState(null);
  const [notice, setNotice] = useState('');
  const [error, setError] = useState('');

  const [photoForm, setPhotoForm] = useState({
    region: 'Sikasso', crop: 'Maïs', label: 'mildiou', observed_date: new Date().toISOString().slice(0, 10),
    observer: '', organization: '', consent: false, file: null,
  });
  const [yieldForm, setYieldForm] = useState({
    region: 'Sikasso', crop: 'Maïs', season: 'Hivernage (Saison des pluies)', year: new Date().getFullYear(),
    area_ha: '1', measured_yield_kg_ha: '', measurement_method: '', observed_date: new Date().toISOString().slice(0, 10),
    observer: '', organization: '', consent: false,
  });
  const [review, setReview] = useState({ reviewer: '', token: '' });
  const [backupFile, setBackupFile] = useState(null);
  const [busy, setBusy] = useState(false);

  const refresh = async () => {
    try {
      const [s, p, y, r] = await Promise.all([
        fetch('/api/field/status').then(r => r.json()),
        fetch('/api/field/photos').then(r => r.json()),
        fetch('/api/field/yields').then(r => r.json()),
        fetch('/api/referrals').then(r => r.json()),
      ]);
      setStatus(s); setPhotos(p); setYields(y); setReferrals(r);
    } catch (e) { setError(e.message); }
  };

  useEffect(() => {
    refresh();
    fetch('/api/reference').then(r => r.ok ? r.json() : null).then(d => { if (d) { setRef(d); saveReference(d); } }).catch(() => {});
  }, []);

  const submitPhoto = async (e) => {
    e.preventDefault(); setError(''); setNotice('');
    if (!photoForm.consent) { setError('Consentement explicite requis.'); return; }
    if (!photoForm.file) { setError('Sélectionnez une photo réelle de feuille.'); return; }
    const data = new FormData();
    Object.entries(photoForm).forEach(([k, v]) => { if (k !== 'file' && k !== 'consent') data.append(k, v); });
    data.append('consent', 'true');
    data.append('file', photoForm.file);
    try {
      const r = await fetch('/api/field/photos', { method: 'POST', body: data });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || 'Dépôt impossible');
      setNotice(`Photo #${d.id} enregistrée en attente de validation agronome (elle n'est pas comptée comme donnée réelle validée).`);
      setPhotoForm(f => ({ ...f, file: null, observer: '', organization: '', consent: false }));
      refresh();
    } catch (err) { setError(err.message); }
  };

  const submitYield = async (e) => {
    e.preventDefault(); setError(''); setNotice('');
    if (!yieldForm.consent) { setError('Consentement explicite requis.'); return; }
    try {
      const r = await fetch('/api/field/yields', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...yieldForm, year: Number(yieldForm.year), area_ha: Number(yieldForm.area_ha),
          measured_yield_kg_ha: Number(yieldForm.measured_yield_kg_ha), consent: true,
        }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || 'Dépôt impossible');
      setNotice(`Relevé #${d.id} enregistré en attente de validation agronome.`);
      setYieldForm(f => ({ ...f, measured_yield_kg_ha: '', measurement_method: '', observer: '', organization: '', consent: false }));
      refresh();
    } catch (err) { setError(err.message); }
  };

  const doReview = async (kind, id, decision) => {
    setError(''); setNotice('');
    try {
      const r = await fetch(`/api/field/${kind}/${id}/review`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...review, decision }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || 'Revue impossible');
      setNotice(`${kind === 'photos' ? 'Photo' : 'Relevé'} #${id} : ${decision === 'validated' ? 'validé par agronome' : 'rejeté'}.`);
      refresh();
    } catch (err) { setError(err.message); }
  };

  const runEvaluation = async () => {
    setError(''); setNotice('');
    try {
      const d = await fetch('/api/field/evaluation').then(r => r.json());
      setEvaluation(d);
    } catch (err) { setError(err.message); }
  };

  const exportBundle = async () => {
    setError(''); setNotice(''); setBusy(true);
    try {
      const r = await fetch('/api/field/export');
      if (!r.ok) throw new Error('Export impossible');
      const blob = await r.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `senekela_terrain_${new Date().toISOString().slice(0, 10)}.zip`;
      document.body.appendChild(a); a.click(); a.remove();
      URL.revokeObjectURL(url);
      setNotice('Sauvegarde ZIP téléchargée : photos + métadonnées. Conservez-la avant tout redéploiement.');
    } catch (err) { setError(err.message); } finally { setBusy(false); }
  };

  const importBundle = async (e) => {
    e.preventDefault(); setError(''); setNotice('');
    if (!backupFile) { setError('Sélectionnez une sauvegarde ZIP.'); return; }
    setBusy(true);
    try {
      const data = new FormData();
      data.append('file', backupFile);
      if (review.reviewer) data.append('reviewer', review.reviewer);
      if (review.token) data.append('token', review.token);
      const r = await fetch('/api/field/import', { method: 'POST', body: data });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || 'Réimport impossible');
      setNotice(`Réimport terminé : ${d.imported_photos} photo(s), ${d.imported_yields} relevé(s) ajoutés ; ${d.skipped_photos + d.skipped_yields} doublon(s) ignorés. ${d.note}`);
      setBackupFile(null);
      refresh();
    } catch (err) { setError(err.message); } finally { setBusy(false); }
  };

  const mv = status?.model_validation;
  const pendingPhotos = photos.filter(p => p.status === 'pending');
  const pendingYields = yields.filter(y => y.status === 'pending');

  return (
    <div className="space-y-6">
      <PageHeader eyebrow="Données terrain" title="Photos & relevés réels, validation agronome"
        subtitle="Circuit honnête d'acquisition : le jeu terrain démarre à zéro. Aucune photo ni mesure n'est inventée ; seule une revue agronome rend une donnée « réelle validée »."
        aside={<button onClick={refresh} className="btn-secondary inline-flex items-center gap-1.5"><RefreshCw className="w-3.5 h-3.5" />Actualiser</button>} />

      {error && <div className="text-xs text-red-900 bg-red-50 border border-red-300 rounded-lg p-3">{error}</div>}
      {notice && <div className="text-xs text-emerald-800 bg-emerald-50 border border-emerald-300 rounded-lg p-3">{notice}</div>}

      <div className="card p-5">
        <div className="flex items-start gap-3">
          {mv?.synthetic_only ? <AlertTriangle className="w-5 h-5 text-amber-600 mt-0.5 shrink-0" /> : <ShieldCheck className="w-5 h-5 text-emerald-600 mt-0.5 shrink-0" />}
          <div>
            <div className="font-semibold text-[var(--ink)]">État de validation des modèles : {mv?.leaf_scan === 'validé_terrain' ? 'scan validé sur photos terrain' : 'scan NON validé sur terrain'} · {mv?.crop_yield === 'validé_terrain' ? 'rendement validé sur parcelles' : 'rendement NON validé sur parcelles'}</div>
            <p className="text-xs text-[var(--muted)] mt-1">{mv?.message || 'Chargement…'}</p>
            <div className="flex flex-wrap gap-2 mt-3">
              <span className="chip bg-slate-100 border-slate-300 text-slate-600">Photos validées : {status?.photos?.validated ?? 0} / en attente : {status?.photos?.pending ?? 0}</span>
              <span className="chip bg-slate-100 border-slate-300 text-slate-600">Relevés parcellaires validés : {status?.yields?.validated ?? 0} / en attente : {status?.yields?.pending ?? 0}</span>
              <span className="chip bg-slate-100 border-slate-300 text-slate-600">Seuil : {status?.photos?.min_per_class ?? 20} photos/class (≥6 classes) · {status?.yields?.min_records ?? 30} relevés</span>
              <span className={`chip ${status?.photos?.review_configured ? 'bg-emerald-50 border-emerald-300 text-emerald-900' : 'bg-amber-50 border-amber-300 text-amber-900'}`}>
                Revue agronome : {status?.photos?.review_configured ? 'configurée' : 'non configurée (AGRONOMIST_REVIEW_TOKEN absent)'}
              </span>
            </div>
            <button onClick={runEvaluation} className="btn-secondary mt-3 text-xs">Lancer l'évaluation sur les données validées</button>
            {evaluation && (
              <pre className="mt-3 text-[11px] bg-[var(--bg)] border border-[var(--border)] rounded-lg p-3 overflow-x-auto text-[var(--ink)]">{JSON.stringify(evaluation, null, 2)}</pre>
            )}
            <p className="text-[11px] text-[var(--muted)] mt-2">{status?.storage_note}</p>
          </div>
        </div>
      </div>

      <div className="card p-5">
        <h3 className="font-semibold text-[var(--ink)] mb-1 flex items-center gap-2"><HardDrive className="w-4 h-4 text-emerald-700" />Sauvegarde & restauration du jeu terrain (sans disque payant)</h3>
        <p className="text-xs text-[var(--muted)] mb-3">Sur Render Free, le disque est éphémère : <strong>exportez le ZIP avant chaque redéploiement ou redémarrage</strong>, puis réimportez-le pour retrouver photos, relevés et statuts de revue. Le réimport de données « validées » exige le jeton agronome ci-dessous.</p>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div className="bg-[var(--bg)] rounded-lg p-3">
            <div className="text-xs font-semibold mb-2 flex items-center gap-1.5"><Download className="w-3.5 h-3.5" />Exporter le jeu complet</div>
            <button onClick={exportBundle} disabled={busy} className="btn-secondary text-xs">Télécharger le ZIP (photos + métadonnées)</button>
          </div>
          <form onSubmit={importBundle} className="bg-[var(--bg)] rounded-lg p-3 space-y-2">
            <div className="text-xs font-semibold flex items-center gap-1.5"><Upload className="w-3.5 h-3.5" />Réimporter une sauvegarde ZIP</div>
            <input type="file" accept=".zip,application/zip" className="input" onChange={e => setBackupFile(e.target.files?.[0] || null)} required />
            <button type="submit" disabled={busy} className="btn-secondary text-xs">Réimporter (doublons ignorés)</button>
          </form>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card p-5">
          <h3 className="font-semibold text-[var(--ink)] mb-1 flex items-center gap-2"><Camera className="w-4 h-4 text-emerald-700" />Déposer une photo de feuille réelle</h3>
          <p className="text-xs text-[var(--muted)] mb-4">Photo prise sur le terrain au Mali, étiquetée par l'observateur puis confirmée par un agronome.</p>
          <form onSubmit={submitPhoto} className="space-y-3">
            <input type="file" accept="image/*" className="input" onChange={e => setPhotoForm(f => ({ ...f, file: e.target.files?.[0] || null }))} required />
            <div className="grid grid-cols-2 gap-3">
              <div><label className="label">Région</label><select className="input" value={photoForm.region} onChange={e => setPhotoForm(f => ({ ...f, region: e.target.value }))}>{(ref.regions || []).map(r => <option key={r.name}>{r.name}</option>)}</select></div>
              <div><label className="label">Culture</label><select className="input" value={photoForm.crop} onChange={e => setPhotoForm(f => ({ ...f, crop: e.target.value }))}>{(ref.crops || []).map(c => <option key={c.name}>{c.name}</option>)}</select></div>
              <div><label className="label">Maladie / état</label><select className="input" value={photoForm.label} onChange={e => setPhotoForm(f => ({ ...f, label: e.target.value }))}>{LABELS.map(([id, name]) => <option key={id} value={id}>{name}</option>)}</select></div>
              <div><label className="label">Date d'observation</label><input type="date" className="input" value={photoForm.observed_date} onChange={e => setPhotoForm(f => ({ ...f, observed_date: e.target.value }))} required /></div>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div><label className="label">Observateur</label><input className="input" value={photoForm.observer} onChange={e => setPhotoForm(f => ({ ...f, observer: e.target.value }))} required /></div>
              <div><label className="label">Structure (optionnel)</label><input className="input" value={photoForm.organization} onChange={e => setPhotoForm(f => ({ ...f, organization: e.target.value }))} /></div>
            </div>
            <label className="flex items-start gap-2 text-xs text-[var(--muted)] cursor-pointer"><input type="checkbox" className="mt-0.5 accent-emerald-500" checked={photoForm.consent} onChange={e => setPhotoForm(f => ({ ...f, consent: e.target.checked }))} /><span>Je certifie que cette photo est une prise de vue réelle et j'autorise son usage pour la validation du modèle.</span></label>
            <button type="submit" className="btn-primary">Déposer la photo (en attente)</button>
          </form>
        </div>

        <div className="card p-5">
          <h3 className="font-semibold text-[var(--ink)] mb-1 flex items-center gap-2"><Sprout className="w-4 h-4 text-emerald-700" />Déposer un relevé parcellier réel</h3>
          <p className="text-xs text-[var(--muted)] mb-4">Rendement mesuré (kg/ha) sur une parcelle identifiée, avec méthode de mesure et observateur.</p>
          <form onSubmit={submitYield} className="space-y-3">
            <div className="grid grid-cols-2 gap-3">
              <div><label className="label">Région</label><select className="input" value={yieldForm.region} onChange={e => setYieldForm(f => ({ ...f, region: e.target.value }))}>{(ref.regions || []).map(r => <option key={r.name}>{r.name}</option>)}</select></div>
              <div><label className="label">Culture</label><select className="input" value={yieldForm.crop} onChange={e => setYieldForm(f => ({ ...f, crop: e.target.value }))}>{(ref.crops || []).map(c => <option key={c.name}>{c.name}</option>)}</select></div>
              <div><label className="label">Saison</label><input className="input" value={yieldForm.season} onChange={e => setYieldForm(f => ({ ...f, season: e.target.value }))} required /></div>
              <div><label className="label">Année</label><input type="number" className="input" value={yieldForm.year} onChange={e => setYieldForm(f => ({ ...f, year: e.target.value }))} required /></div>
              <div><label className="label">Surface (ha)</label><input type="number" step="0.01" min="0.01" className="input" value={yieldForm.area_ha} onChange={e => setYieldForm(f => ({ ...f, area_ha: e.target.value }))} required /></div>
              <div><label className="label">Rendement mesuré (kg/ha)</label><input type="number" step="1" min="1" className="input" value={yieldForm.measured_yield_kg_ha} onChange={e => setYieldForm(f => ({ ...f, measured_yield_kg_ha: e.target.value }))} required /></div>
              <div><label className="label">Méthode de mesure</label><input className="input" placeholder="Pesée sur parcelle délimitée" value={yieldForm.measurement_method} onChange={e => setYieldForm(f => ({ ...f, measurement_method: e.target.value }))} required /></div>
              <div><label className="label">Date d'observation</label><input type="date" className="input" value={yieldForm.observed_date} onChange={e => setYieldForm(f => ({ ...f, observed_date: e.target.value }))} required /></div>
              <div><label className="label">Observateur</label><input className="input" value={yieldForm.observer} onChange={e => setYieldForm(f => ({ ...f, observer: e.target.value }))} required /></div>
              <div><label className="label">Structure (optionnel)</label><input className="input" value={yieldForm.organization} onChange={e => setYieldForm(f => ({ ...f, organization: e.target.value }))} /></div>
            </div>
            <label className="flex items-start gap-2 text-xs text-[var(--muted)] cursor-pointer"><input type="checkbox" className="mt-0.5 accent-emerald-500" checked={yieldForm.consent} onChange={e => setYieldForm(f => ({ ...f, consent: e.target.checked }))} /><span>Je certifie que ce relevé correspond à une mesure réelle et j'autorise son usage pour la validation.</span></label>
            <button type="submit" className="btn-primary">Déposer le relevé (en attente)</button>
          </form>
        </div>
      </div>

      <div className="card p-5">
        <h3 className="font-semibold text-[var(--ink)] mb-2">Revue agronome (validation)</h3>
        <p className="text-xs text-[var(--muted)] mb-3">La validation exige le nom de l'agronome et le jeton serveur AGRONOMIST_REVIEW_TOKEN. Sans ce jeton, aucune donnée n'est promue « réelle validée ».</p>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mb-4">
          <input className="input" placeholder="Nom de l'agronome réviseur" value={review.reviewer} onChange={e => setReview(r => ({ ...r, reviewer: e.target.value }))} />
          <input type="password" className="input" placeholder="Jeton de revue agronome" value={review.token} onChange={e => setReview(r => ({ ...r, token: e.target.value }))} />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div>
            <div className="text-xs font-semibold mb-2">Photos en attente ({pendingPhotos.length})</div>
            {pendingPhotos.length === 0 ? <p className="text-xs text-[var(--muted)]">Aucune photo en attente.</p> : pendingPhotos.map(p => (
              <div key={p.id} className="bg-[var(--bg)] rounded-lg p-3 text-xs mb-2 flex flex-wrap items-center justify-between gap-2">
                <div>#{p.id} · {p.crop} · {p.label} · {p.region} · {p.observer}</div>
                <div className="flex gap-2">
                  <button className="btn-secondary text-xs" onClick={() => doReview('photos', p.id, 'validated')}>Valider</button>
                  <button className="btn-secondary text-xs" onClick={() => doReview('photos', p.id, 'rejected')}>Rejeter</button>
                </div>
              </div>
            ))}
          </div>
          <div>
            <div className="text-xs font-semibold mb-2">Relevés en attente ({pendingYields.length})</div>
            {pendingYields.length === 0 ? <p className="text-xs text-[var(--muted)]">Aucun relevé en attente.</p> : pendingYields.map(y => (
              <div key={y.id} className="bg-[var(--bg)] rounded-lg p-3 text-xs mb-2 flex flex-wrap items-center justify-between gap-2">
                <div>#{y.id} · {y.crop} · {y.measured_yield_kg_ha} kg/ha · {y.region} · {y.observer}</div>
                <div className="flex gap-2">
                  <button className="btn-secondary text-xs" onClick={() => doReview('yields', y.id, 'validated')}>Valider</button>
                  <button className="btn-secondary text-xs" onClick={() => doReview('yields', y.id, 'rejected')}>Rejeter</button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="card p-5">
        <h3 className="font-semibold text-[var(--ink)] mb-2">Orientations officielles</h3>
        <div className="flex flex-wrap gap-2">
          {Object.entries(referrals).map(([k, v]) => (
            <a key={k} href={v.url} target="_blank" rel="noreferrer" className="chip bg-slate-100 border-slate-300 text-slate-600 inline-flex items-center gap-1 hover:underline">
              {v.name} <ExternalLink className="w-3 h-3" />
            </a>
          ))}
        </div>
      </div>
    </div>
  );
}
