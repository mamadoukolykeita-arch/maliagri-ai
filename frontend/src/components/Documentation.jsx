import React, { useEffect, useState } from 'react';
import PageHeader from './PageHeader';
import { QRCodeSVG } from 'qrcode.react';
import { BookOpen, Copy, Check, ShieldCheck, Share2, Smartphone, Mic, MessageSquare, Cpu, Loader2 } from 'lucide-react';

const PERMANENT_URL = 'https://senekela-ia.onrender.com';

function ModelsPanel() {
  const [models, setModels] = useState(null);
  const [error, setError] = useState(false);

  useEffect(() => {
    let alive = true;
    fetch('/api/models')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error('indisponible'))))
      .then((d) => { if (alive) setModels(d); })
      .catch(() => { if (alive) setError(true); });
    return () => { alive = false; };
  }, []);

  if (error || !models) {
    return (
      <div className="card p-5">
        <h3 className="font-semibold text-[#102a20] mb-2 flex items-center gap-2"><Cpu className="w-4 h-4 text-emerald-700" />Modèles entraînés</h3>
        <p className="text-xs text-[#65776c] flex items-center gap-2">
          {!error && <Loader2 className="w-3.5 h-3.5 animate-spin" />}
          {error ? 'Informations sur les modèles momentanément indisponibles.' : 'Chargement des métriques…'}
        </p>
      </div>
    );
  }

  const leaf = models.leaf_disease || {};
  const crop = models.crop_type || {};
  const yieldM = models.crop_yield || {};
  const pct = (v) => (typeof v === 'number' ? `${Math.round(v * 1000) / 10} %` : '—');
  const nb = (v) => (typeof v === 'number' ? v.toLocaleString('fr-FR') : '—');

  const rows = [
    { label: 'Scan de feuille (OpenCV)', value: `${nb(leaf.n_samples)} échantillons · ${pct(leaf.accuracy_test)}`, sub: `${leaf.model || '—'}${leaf.cv_macro_f1_mean ? ` · CV F1 ${pct(leaf.cv_macro_f1_mean)}` : ''}` },
    { label: 'Choix de culture', value: `${nb(crop.n_samples)} échantillons · ${pct(crop.accuracy_test)}`, sub: `${crop.model || '—'}${crop.cv_macro_f1_mean ? ` · CV F1 ${pct(crop.cv_macro_f1_mean)}` : ''}` },
    { label: 'Rendement indicatif', value: `R² ${yieldM.r2 ?? '—'} · MAE ${yieldM.mae_t_ha ?? '—'} t/ha`, sub: `${yieldM.model || '—'}${yieldM.cv_r2_mean ? ` · CV R² ${yieldM.cv_r2_mean}` : ''}` },
  ];

  return (
    <div className="card p-5">
      <h3 className="font-semibold text-[#102a20] mb-1 flex items-center gap-2"><Cpu className="w-4 h-4 text-emerald-700" />Modèles entraînés · v{models.version || '6.3.0'}</h3>
      <p className="text-[11px] text-[#65776c] mb-3">Sélection par validation croisée (3 plis), métriques finales sur jeu de test intact (données synthétiques calibrées).</p>
      <div className="space-y-2.5">
        {rows.map((r) => (
          <div key={r.label} className="soft-panel rounded-xl px-3 py-2.5">
            <div className="text-xs font-semibold text-[#102a20]">{r.label}</div>
            <div className="text-xs text-emerald-800 font-semibold mt-0.5">{r.value}</div>
            <div className="text-[10px] text-[#65776c] mt-0.5">{r.sub}</div>
          </div>
        ))}
      </div>
      <p className="text-[11px] text-[#7b8e81] mt-3 leading-relaxed">
        {models.honesty_note || 'Résultats indicatifs : ne remplacent pas de vraies photos étiquetées, des essais de terrain ou l’avis d’un agent agricole.'}
      </p>
    </div>
  );
}

function RealDataPanel() {
  const [sources, setSources] = useState([]);
  useEffect(() => {
    let alive = true;
    fetch('/api/reference')
      .then((r) => (r.ok ? r.json() : null))
      .then((d) => { if (alive && d?.real_data_sources) setSources(d.real_data_sources); })
      .catch(() => {});
    return () => { alive = false; };
  }, []);
  if (!sources.length) return null;
  return (
    <div className="card p-5">
      <h3 className="font-semibold text-[#102a20] mb-1 flex items-center gap-2"><ShieldCheck className="w-4 h-4 text-emerald-700" />Données réelles intégrées</h3>
      <p className="text-[11px] text-[#65776c] mb-3">Sources publiques vérifiées, datées et citées dans l’application.</p>
      <div className="space-y-2.5">
        {sources.map((s) => (
          <div key={s.name} className="soft-panel rounded-xl px-3 py-2.5">
            <div className="text-xs font-semibold text-[#102a20]">{s.name}</div>
            <div className="text-[11px] text-[#65776c] mt-0.5">{s.scope} · <span className="text-emerald-800 font-medium">{s.updated}</span></div>
            <a href={s.url} target="_blank" rel="noreferrer" className="text-[11px] text-emerald-800 underline break-all">{s.url}</a>
          </div>
        ))}
      </div>
    </div>
  );
}

export default function Documentation() {
  const [copied, setCopied] = useState(false);
  const url = PERMANENT_URL;

  const copy = async () => {
    try { await navigator.clipboard.writeText(url); setCopied(true); setTimeout(() => setCopied(false), 2000); } catch {}
  };

  return (
    <div className="space-y-6">
      <PageHeader eyebrow="Guide" title="Guide rapide" subtitle="Assistant agronomique du Mali : choix de culture, scan de feuille par photo, assistant documentaire vocal, calendriers, alertes, météo et prix des marchés. Chaque conseil affiche sa source et son niveau de confiance." />

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-7 space-y-4">
          <div className="card p-5">
            <h3 className="font-semibold text-[#102a20] mb-4 flex items-center gap-2"><BookOpen className="w-4 h-4 text-emerald-700" />Comment ça marche</h3>
            <div className="space-y-3 text-sm text-[#24382c]">
              <div className="flex gap-3"><span className="w-6 h-6 rounded-full bg-emerald-100 text-emerald-800 flex items-center justify-center text-xs font-bold shrink-0">1</span><p><span className="font-medium text-[#102a20]">Recommandation :</span> région, sol, surface, budget et saison → score, rendement, coût/revenu/bénéfice, fenêtre de semis, source et confiance, avec enregistrement et export CSV.</p></div>
              <div className="flex gap-3"><span className="w-6 h-6 rounded-full bg-emerald-100 text-emerald-800 flex items-center justify-center text-xs font-bold shrink-0">2</span><p><span className="font-medium text-[#102a20]">Diagnostic / scan feuille :</span> prenez ou importez une photo (détection automatique, OpenCV + modèle ML entraîné sur 320 000 échantillons calibrés, validation croisée), ajoutez des symptômes si besoin → probabilités, indicateurs visuels, qualité de la photo, traitements et orientation agent.</p></div>
              <div className="flex gap-3"><span className="w-6 h-6 rounded-full bg-emerald-100 text-emerald-800 flex items-center justify-center text-xs font-bold shrink-0">3</span><p><span className="font-medium text-[#102a20]">Calendrier & alertes :</span> fenêtres de semis par zone, alertes agroclimatiques datées avec source/confiance, inscription SMS avec consentement (aperçu si le service n'est pas configuré).</p></div>
              <div className="flex gap-3"><span className="w-6 h-6 rounded-full bg-emerald-100 text-emerald-800 flex items-center justify-center text-xs font-bold shrink-0">4</span><p><span className="font-medium text-[#102a20]">Assistant vocal RAG :</span> posez une question à la voix ou au clavier ; les réponses proviennent uniquement des documents vérifiés indexés, avec citations, pertinence et confiance.</p></div>
              <div className="flex gap-3"><span className="w-6 h-6 rounded-full bg-emerald-100 text-emerald-800 flex items-center justify-center text-xs font-bold shrink-0">5</span><p><span className="font-medium text-[#102a20]">Météo & Marchés :</span> prévisions réelles en direct (Open-Meteo, repli MET Norway) et prix de marché réels observés (WFP/PAM VAM Mali) quand disponibles ; sinon estimation indicative clairement marquée.</p></div>
            </div>
          </div>

          <div className="card p-5">
            <h3 className="font-semibold text-[#102a20] mb-3 flex items-center gap-2"><ShieldCheck className="w-4 h-4 text-emerald-700" />Sources, confiance et prudence</h3>
            <ul className="text-sm text-[#3f5648] space-y-2 list-disc pl-5">
              <li>Référentiel structuré et vérifié (SQLite + JSON) : 20 régions du Mali, 5 sols, 20 cultures, scores de compatibilité, calendriers, 8 maladies, 81 prix de détail réels observés (WFP/PAM VAM) + estimations indicatives, 9 documents sources.</li>
              <li><span className="text-[#172b20]">Données réelles intégrées :</span> météo en direct Open-Meteo (repli MET Norway), prix marchés observés WFP/PAM (HDX) et rendements nationaux réels 2024 FAOSTAT (base du calibrage parcellier). Les photos de feuilles et les modèles ML restent entraînés sur des jeux synthétiques calibrés, non validés sur photos de terrain.</li>
              <li>Moteur <span className="text-[#172b20]">déterministe et explicable</span> : pas de hasard, pas de météo inventée, pas de réponse générée sans document.</li>
              <li>Chaque conseil indique sa <span className="text-[#172b20]">source</span>, sa <span className="text-[#172b20]">date</span> et un <span className="text-[#172b20]">niveau de confiance</span> motivé.</li>
              <li>En cas de doute — et <span className="text-[#b87b19]">surtout avant tout pesticide</span> — l'application renvoie vers un agent agricole ou le service phytosanitaire local (produit homologué au Mali, dose, délai avant récolte).</li>
              <li>Pour les vigilances officielles : <a href="https://malimeteo.ml/alertes/" target="_blank" rel="noreferrer" className="underline">Agence Nationale de la Météorologie du Mali (Mali-Météo, ex-DNM)</a> — alertes lues en direct dans l'onglet Calendrier. Avant tout pesticide : <a href="https://www.ippc.int/fr/countries/mali/" target="_blank" rel="noreferrer" className="underline">Office de Protection des Végétaux (OPV)</a> / agent agricole local.</li>
              <li><span className="text-[#172b20]">Circuit terrain :</span> l'onglet « Explorer → Terrain » permet de déposer des photos de feuilles et relevés parcelliers réels, validés uniquement après revue agronome ; tant que les seuils ne sont pas atteints, les modèles restent étiquetés « non validés sur terrain ».</li>
            </ul>
          </div>

          <div className="card p-5">
            <h3 className="font-semibold text-[#102a20] mb-3">En bref</h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-sm text-[#3f5648]">
              <div className="soft-panel rounded-xl px-3 py-2"><span className="font-semibold text-[#102a20]">Recommandation</span> · score, budget, rendement.</div>
              <div className="soft-panel rounded-xl px-3 py-2"><span className="font-semibold text-[#102a20]">Scan feuille</span> · OpenCV + modèle ML.</div>
              <div className="soft-panel rounded-xl px-3 py-2"><span className="font-semibold text-[#102a20]">Météo / marchés</span> · météo réelle + prix observés WFP.</div>
              <div className="soft-panel rounded-xl px-3 py-2"><span className="font-semibold text-[#102a20]">Assistant vocal</span> · RAG, réponses citées.</div>
            </div>
          </div>

          <div className="card p-4 text-xs text-[#3f5648] flex items-start gap-2"><MessageSquare className="w-4 h-4 text-emerald-700 mt-0.5 shrink-0" /><div><strong>Mode hors ligne & SMS :</strong> les fiches, calendriers et prix déjà chargés restent lisibles sans réseau (PWA + cache local). Les SMS ne sont envoyés qu'avec consentement explicite et si un fournisseur SMS est configuré par l'administrateur ; sinon un aperçu est affiché sans prétendre à un envoi.</div></div>
        </div>

        <div className="lg:col-span-5 space-y-4">
          <div className="card p-5">
            <h3 className="font-semibold text-[#102a20] mb-3 flex items-center gap-2"><Share2 className="w-4 h-4 text-emerald-700" />Partager SENEKELA IA</h3>
            <p className="text-sm text-[#65776c] mb-4">Lien public officiel :</p>
            <div className="bg-white rounded-xl p-3 w-fit mx-auto mb-4">
              <QRCodeSVG value={url} size={180} level="M" includeMargin={false} bgColor="#ffffff" fgColor="#0e3b2c" />
            </div>
            <div className="bg-[#f7f9f5] border border-[#e6ece3] rounded-lg p-3 text-xs text-[#24382c] break-all mb-3">{url}</div>
            <button onClick={copy} className="btn-secondary inline-flex items-center gap-2 w-full justify-center">
              {copied ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
              {copied ? 'Lien copié' : 'Copier le lien'}
            </button>
            <p className="text-[11px] text-[#7b8e81] mt-3 flex items-start gap-2"><Smartphone className="w-3.5 h-3.5 mt-0.5 shrink-0" />QR code et lien pointent vers le domaine officiel SENEKELA IA. Ajoutez l'application à l'écran d'accueil pour l'utiliser comme une appli.</p>
          </div>

          <div className="card p-5">
            <h3 className="font-semibold text-[#102a20] mb-2 flex items-center gap-2"><BookOpen className="w-4 h-4 text-emerald-700" />Documentation SENEKELA IA</h3>
            <p className="text-xs text-[#65776c] mb-3">Fiche de synthèse officielle (nommée SENEKELA IA) : modules, architecture, sources réelles, modèles ML v6.2, limites et prudence.</p>
            <div className="flex flex-col gap-2">
              <a href="/docs/SENEKELA_IA_Documentation.pdf" className="btn-secondary inline-flex items-center justify-center gap-2" download>Télécharger le PDF</a>
              <a href="/docs/SENEKELA_IA_Documentation.docx" className="btn-secondary inline-flex items-center justify-center gap-2" download>Télécharger le Word (.docx)</a>
            </div>
          </div>

          <RealDataPanel />
          <ModelsPanel />
        </div>
      </div>
    </div>
  );
}
