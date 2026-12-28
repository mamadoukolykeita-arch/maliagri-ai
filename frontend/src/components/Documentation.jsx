import React, { useState } from 'react';
import { QRCodeSVG } from 'qrcode.react';
import { BookOpen, Copy, Check, Sprout, Activity, CloudSun, ShieldCheck, Share2, Smartphone } from 'lucide-react';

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
        <p className="text-sm text-slate-400 mt-1 max-w-2xl">SENEKELA IA aide à choisir une culture adaptée au Mali à partir d’un référentiel local vérifié (régions, sols, saisons, budget).</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-7 space-y-4">
          <div className="card p-5">
            <h3 className="font-semibold text-white mb-4 flex items-center gap-2"><BookOpen className="w-4 h-4 text-emerald-400" />Comment ça marche</h3>
            <div className="space-y-3 text-sm text-slate-200">
              <div className="flex gap-3"><span className="w-6 h-6 rounded-full bg-emerald-900/60 text-emerald-300 flex items-center justify-center text-xs font-bold">1</span><p><span className="font-medium text-white">Recommandation :</span> choisissez région, sol, surface, budget et saison. Le moteur calcule un score d’adéquation, un rendement indicatif et un bilan (coût/revenu/bénéfice).</p></div>
              <div className="flex gap-3"><span className="w-6 h-6 rounded-full bg-emerald-900/60 text-emerald-300 flex items-center justify-center text-xs font-bold">2</span><p><span className="font-medium text-white">Diagnostic :</span> cochez les symptômes observés (photo optionnelle). Le résultat est indicatif et basé sur le référentiel de maladies.</p></div>
              <div className="flex gap-3"><span className="w-6 h-6 rounded-full bg-emerald-900/60 text-emerald-300 flex items-center justify-center text-xs font-bold">3</span><p><span className="font-medium text-white">Météo :</span> consultez la normale saisonnière par région (et la donnée en direct quand disponible).</p></div>
              <div className="flex gap-3"><span className="w-6 h-6 rounded-full bg-emerald-900/60 text-emerald-300 flex items-center justify-center text-xs font-bold">4</span><p><span className="font-medium text-white">Historique :</span> enregistrez une analyse et exportez-la en CSV.</p></div>
            </div>
          </div>

          <div className="card p-5">
            <h3 className="font-semibold text-white mb-3 flex items-center gap-2"><ShieldCheck className="w-4 h-4 text-emerald-400" />À propos des données</h3>
            <ul className="text-sm text-slate-300 space-y-2 list-disc pl-5">
              <li>Référentiel local structuré (régions, sols, cultures, calendrier, maladies) stocké dans une base SQLite vérifiée.</li>
              <li>Recommandations <span className="text-slate-100">déterministes et explicables</span> (pas de hasard, pas de chiffres inventés).</li>
              <li>Les rendements et prix sont des <span className="text-slate-100">ordres de grandeur de planification</span> : à confirmer avec les services agricoles locaux.</li>
            </ul>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div className="card p-4"><Sprout className="w-5 h-5 text-emerald-400 mb-2" /><div className="font-medium text-white text-sm">Recommandation</div><div className="text-xs text-slate-400 mt-1">Culture, rendement, budget.</div></div>
            <div className="card p-4"><Activity className="w-5 h-5 text-amber-300 mb-2" /><div className="font-medium text-white text-sm">Diagnostic</div><div className="text-xs text-slate-400 mt-1">Symptômes et traitements.</div></div>
            <div className="card p-4"><CloudSun className="w-5 h-5 text-sky-300 mb-2" /><div className="font-medium text-white text-sm">Météo</div><div className="text-xs text-slate-400 mt-1">Normale saisonnière.</div></div>
          </div>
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
