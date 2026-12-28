import React, { useState } from 'react';
import { QRCodeSVG } from 'qrcode.react';
import { BookOpen, Copy, Check, Sprout, Activity, CloudSun, ShieldCheck, Share2, Smartphone, Store, Mic, CalendarDays, WifiOff, MessageSquare, PhoneCall } from 'lucide-react';

const PERMANENT_URL = 'https://maliagri-ai.onrender.com';

export default function Documentation() {
  const [copied, setCopied] = useState(false);
  const url = PERMANENT_URL;

  const copy = async () => {
    try { await navigator.clipboard.writeText(url); setCopied(true); setTimeout(() => setCopied(false), 2000); } catch {}
  };

  return (
    <div className="space-y-6">
      <div className="card p-6">
        <p className="text-emerald-400 text-xs font-semibold uppercase tracking-wide mb-1">SENEKELA IA · Guide</p>
        <h2 className="text-2xl font-bold text-white">Guide rapide</h2>
        <p className="text-sm text-slate-400 mt-1 max-w-3xl">Assistant agronomique du Mali : choix de culture, scan de feuille par photo, assistant documentaire vocal, calendriers, alertes, météo et prix des marchés. Chaque conseil affiche sa source et son niveau de confiance.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-7 space-y-4">
          <div className="card p-5">
            <h3 className="font-semibold text-white mb-4 flex items-center gap-2"><BookOpen className="w-4 h-4 text-emerald-400" />Comment ça marche</h3>
            <div className="space-y-3 text-sm text-slate-200">
              <div className="flex gap-3"><span className="w-6 h-6 rounded-full bg-emerald-900/60 text-emerald-300 flex items-center justify-center text-xs font-bold">1</span><p><span className="font-medium text-white">Recommandation :</span> région, sol, surface, budget et saison → score, rendement, coût/revenu/bénéfice, fenêtre de semis, source et confiance, avec enregistrement et export CSV.</p></div>
              <div className="flex gap-3"><span className="w-6 h-6 rounded-full bg-emerald-900/60 text-emerald-300 flex items-center justify-center text-xs font-bold">2</span><p><span className="font-medium text-white">Diagnostic / scan feuille :</span> importez une photo (OpenCV + modèle entraîné sur 24 000 échantillons), ajoutez des symptômes si besoin → probabilités, indicateurs visuels, qualité de la photo, traitements et orientation agent.</p></div>
              <div className="flex gap-3"><span className="w-6 h-6 rounded-full bg-emerald-900/60 text-emerald-300 flex items-center justify-center text-xs font-bold">3</span><p><span className="font-medium text-white">Calendrier & alertes :</span> fenêtres de semis par zone, alertes agroclimatiques datées avec source/confiance, inscription SMS avec consentement (aperçu si le service n'est pas configuré).</p></div>
              <div className="flex gap-3"><span className="w-6 h-6 rounded-full bg-emerald-900/60 text-emerald-300 flex items-center justify-center text-xs font-bold">4</span><p><span className="font-medium text-white">Assistant vocal RAG :</span> posez une question à la voix ou au clavier ; les réponses proviennent uniquement des documents vérifiés indexés, avec citations, pertinence et confiance.</p></div>
              <div className="flex gap-3"><span className="w-6 h-6 rounded-full bg-emerald-900/60 text-emerald-300 flex items-center justify-center text-xs font-bold">5</span><p><span className="font-medium text-white">Météo & Marchés :</span> normale saisonnière (option Open-Meteo en direct) et prix indicatifs par région avec marché et date de relevé.</p></div>
            </div>
          </div>

          <div className="card p-5">
            <h3 className="font-semibold text-white mb-3 flex items-center gap-2"><ShieldCheck className="w-4 h-4 text-emerald-400" />Sources, confiance et prudence</h3>
            <ul className="text-sm text-slate-300 space-y-2 list-disc pl-5">
              <li>Référentiel structuré et vérifié (SQLite + JSON v3.1) : 10 régions, 5 sols, 12 cultures, 120 scores, 30 calendriers, 8 maladies, 47 relevés de prix indicatifs, 9 documents sources.</li>
              <li>Moteur <span className="text-slate-100">déterministe et explicable</span> : pas de hasard, pas de météo inventée, pas de réponse générée sans document.</li>
              <li>Chaque conseil indique sa <span className="text-slate-100">source</span>, sa <span className="text-slate-100">date</span> et un <span className="text-slate-100">niveau de confiance</span> motivé.</li>
              <li>En cas de doute — et <span className="text-amber-300">surtout avant tout pesticide</span> — l'application renvoie vers un agent agricole ou le service phytosanitaire local (produit homologué au Mali, dose, délai avant récolte).</li>
              <li>Pour les alertes officielles : Direction Nationale de la Météorologie du Mali (DNM).</li>
            </ul>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div className="card p-4"><Sprout className="w-5 h-5 text-emerald-400 mb-2" /><div className="font-medium text-white text-sm">Recommandation</div><div className="text-xs text-slate-400 mt-1">Score, rendement, budget.</div></div>
            <div className="card p-4"><Activity className="w-5 h-5 text-amber-300 mb-2" /><div className="font-medium text-white text-sm">Scan feuille</div><div className="text-xs text-slate-400 mt-1">OpenCV + modèle.</div></div>
            <div className="card p-4"><CalendarDays className="w-5 h-5 text-emerald-300 mb-2" /><div className="font-medium text-white text-sm">Calendrier & SMS</div><div className="text-xs text-slate-400 mt-1">Semis, alertes, zone.</div></div>
            <div className="card p-4"><Mic className="w-5 h-5 text-sky-300 mb-2" /><div className="font-medium text-white text-sm">Assistant vocal</div><div className="text-xs text-slate-400 mt-1">RAG + sources citées.</div></div>
            <div className="card p-4"><CloudSun className="w-5 h-5 text-sky-300 mb-2" /><div className="font-medium text-white text-sm">Météo</div><div className="text-xs text-slate-400 mt-1">Normale + direct.</div></div>
            <div className="card p-4"><Store className="w-5 h-5 text-amber-300 mb-2" /><div className="font-medium text-white text-sm">Marchés</div><div className="text-xs text-slate-400 mt-1">Prix datés par région.</div></div>
            <div className="card p-4"><WifiOff className="w-5 h-5 text-slate-300 mb-2" /><div className="font-medium text-white text-sm">Hors ligne</div><div className="text-xs text-slate-400 mt-1">Fiches & prix en cache.</div></div>
            <div className="card p-4"><PhoneCall className="w-5 h-5 text-amber-400 mb-2" /><div className="font-medium text-white text-sm">Agent agricole</div><div className="text-xs text-slate-400 mt-1">Avant tout pesticide.</div></div>
          </div>

          <div className="card p-4 text-xs text-slate-300 flex items-start gap-2"><MessageSquare className="w-4 h-4 text-emerald-400 mt-0.5 shrink-0" /><div><strong>Mode hors ligne & SMS :</strong> les fiches, calendriers et prix déjà chargés restent lisibles sans réseau (PWA + cache local). Les SMS ne sont envoyés qu'avec consentement explicite et si un fournisseur SMS est configuré par l'administrateur ; sinon un aperçu est affiché sans prétendre à un envoi.</div></div>
        </div>

        <div className="lg:col-span-5 space-y-4">
          <div className="card p-5">
            <h3 className="font-semibold text-white mb-3 flex items-center gap-2"><Share2 className="w-4 h-4 text-emerald-400" />Partager l’application</h3>
            <p className="text-sm text-slate-400 mb-4">Lien public (stable) :</p>
            <div className="bg-white rounded-xl p-3 w-fit mx-auto mb-4">
              <QRCodeSVG value={url} size={180} level="M" includeMargin={false} bgColor="#ffffff" fgColor="#102219" />
            </div>
            <div className="bg-[#0b1a13] border border-emerald-900/50 rounded-lg p-3 text-xs text-slate-200 break-all mb-3">{url}</div>
            <button onClick={copy} className="btn-secondary inline-flex items-center gap-2 w-full justify-center">
              {copied ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
              {copied ? 'Lien copié' : 'Copier le lien'}
            </button>
            <p className="text-[11px] text-slate-500 mt-3 flex items-start gap-2"><Smartphone className="w-3.5 h-3.5 mt-0.5" />Ce lien reste le même (QR code existant compatible).</p>
          </div>
        </div>
      </div>
    </div>
  );
}
