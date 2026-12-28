import React from 'react';
import { ShieldCheck, BookOpen, AlertTriangle, PhoneCall } from 'lucide-react';

const LEVEL = {
  'Élevée': 'bg-emerald-950/60 border-emerald-700 text-emerald-300',
  'Moyenne': 'bg-amber-950/30 border-amber-800 text-amber-300',
  'Faible': 'bg-red-950/40 border-red-800 text-red-300',
  'Indicative': 'bg-sky-950/40 border-sky-800 text-sky-300',
};

export function ConfidencePill({ confidence }) {
  if (!confidence) return null;
  const level = confidence.level || 'Indicative';
  return (
    <span className={`chip ${LEVEL[level] || LEVEL['Indicative']}`} title={confidence.basis || ''}>
      <ShieldCheck className="w-3 h-3 mr-1" />
      Confiance : {level}{confidence.score != null ? ` (${Math.round(confidence.score)}%)` : ''}
    </span>
  );
}

export function SourceBlock({ source, compact = false }) {
  if (!source) return null;
  const entries = Object.entries(source).filter(([, v]) => v && typeof v !== 'object');
  const nested = Object.entries(source).filter(([, v]) => v && typeof v === 'object');
  return (
    <div className="bg-[#0b1a13] rounded-lg p-3 text-xs text-slate-300 space-y-1">
      <div className="flex items-center gap-1.5 text-emerald-300 font-semibold"><BookOpen className="w-3.5 h-3.5" />Source & traçabilité</div>
      {entries.map(([k, v]) => <div key={k}><span className="text-slate-500">{k} :</span> <span className="text-slate-200">{String(v)}</span></div>)}
      {nested.map(([k, v]) => <div key={k}><span className="text-slate-500">{k} :</span> <span className="text-slate-200">{v.name || v.reference || v.title || JSON.stringify(v)}</span></div>)}
      {!compact && <div className="text-[11px] text-slate-500 pt-1">Conseil indicatif basé sur le référentiel vérifié, pas un diagnostic de laboratoire.</div>}
    </div>
  );
}

export function AgentReferral({ referral, always = false }) {
  const required = referral?.required || referral?.pesticide_warning;
  if (!always && !required) return null;
  return (
    <div className={`rounded-lg p-3 text-xs flex items-start gap-2 border ${required ? 'bg-amber-950/30 border-amber-800 text-amber-100' : 'bg-slate-900/50 border-slate-700 text-slate-300'}`}>
      <AlertTriangle className={`w-4 h-4 mt-0.5 shrink-0 ${required ? 'text-amber-400' : 'text-slate-400'}`} />
      <div>
        <div className="font-semibold flex items-center gap-1.5"><PhoneCall className="w-3.5 h-3.5" />{required ? 'Orientation vers un agent agricole' : 'Prudence'}</div>
        <p className="mt-0.5 leading-relaxed">{referral?.message || 'En cas de doute, et surtout avant tout pesticide, consultez un agent agricole local.'}</p>
      </div>
    </div>
  );
}
