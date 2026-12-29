import React from 'react';
import { ShieldCheck, BookOpen, AlertTriangle, PhoneCall } from 'lucide-react';

const LEVEL = {
  'Élevée': 'bg-emerald-50 border-emerald-400 text-emerald-900',
  'Moyenne': 'bg-amber-50 border-amber-300 text-amber-900',
  'Faible': 'bg-red-50 border-red-300 text-red-900',
  'Indicative': 'bg-sky-50 border-sky-300 text-sky-900',
};

export function ConfidencePill({ confidence }) {
  if (!confidence) return null;
  const level = confidence.level || 'Indicative';
  return (
    <span className={`chip ${LEVEL[level] || LEVEL['Indicative']}`} title={confidence.basis || ''}>
      <ShieldCheck className="w-3.5 h-3.5 mr-1" />
      Confiance : {level}{confidence.score != null ? ` (${Math.round(confidence.score)}%)` : ''}
    </span>
  );
}

export function SourceBlock({ source, compact = false }) {
  if (!source) return null;
  const entries = Object.entries(source).filter(([, v]) => v && typeof v !== 'object');
  const nested = Object.entries(source).filter(([, v]) => v && typeof v === 'object');
  return (
    <div className="soft-panel rounded-2xl p-3.5 text-xs text-[#3c5446] space-y-1.5">
      <div className="flex items-center gap-1.5 text-emerald-900 font-bold"><BookOpen className="w-3.5 h-3.5" />Source & traçabilité</div>
      {entries.map(([k, v]) => <div key={k}><span className="text-[#819188]">{k} :</span> <span className="text-[#173325]">{String(v)}</span></div>)}
      {nested.map(([k, v]) => <div key={k}><span className="text-[#819188]">{k} :</span> <span className="text-[#173325]">{v.name || v.reference || v.title || JSON.stringify(v)}</span></div>)}
      {!compact && <div className="text-[11px] text-[#819188] pt-1">Conseil indicatif basé sur le référentiel vérifié, pas un diagnostic de laboratoire.</div>}
    </div>
  );
}

export function AgentReferral({ referral, always = false }) {
  const required = referral?.required || referral?.pesticide_warning;
  if (!always && !required) return null;
  return (
    <div className={`rounded-2xl p-3.5 text-xs flex items-start gap-2.5 border ${required ? 'bg-[#fff8eb] border-[#e8c98c] text-[#5c3d0c]' : 'bg-[#f3f6f2] border-[#dce4db] text-[#3c5446]'}`}>
      <AlertTriangle className={`w-4 h-4 mt-0.5 shrink-0 ${required ? 'text-[#b87b19]' : 'text-[#6d8073]'}`} />
      <div>
        <div className="font-bold flex items-center gap-1.5"><PhoneCall className="w-3.5 h-3.5" />{required ? 'Orientation vers un agent agricole' : 'Prudence'}</div>
        <p className="mt-0.5 leading-relaxed">{referral?.message || 'En cas de doute, et surtout avant tout pesticide, consultez un agent agricole local.'}</p>
      </div>
    </div>
  );
}
