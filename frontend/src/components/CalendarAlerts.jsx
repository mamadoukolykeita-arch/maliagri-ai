import React, { useEffect, useState } from 'react';
import { CalendarDays, Bell, MessageSquare, CloudRain, Thermometer, MapPin, CheckCircle2, AlertTriangle, WifiOff } from 'lucide-react';
import { ConfidencePill, AgentReferral, SourceBlock } from './SourceBadge';
import MaliMap from './MaliMap';
import { loadReference, saveReference } from '../lib/referenceCache';

const SEVERITY = {
  'Critique': 'bg-red-950/40 border-red-800 text-red-300',
  'Élevé': 'bg-orange-950/30 border-orange-800 text-orange-300',
  'Moyen': 'bg-amber-950/30 border-amber-800 text-amber-300',
  'Info': 'bg-sky-950/30 border-sky-800 text-sky-300',
};
const ALERT_TYPES = [
  { id: 'meteo', label: 'Météo & irrigation' },
  { id: 'calendrier', label: 'Calendrier de semis' },
  { id: 'phytosanitaire', label: 'Alertes phytosanitaires' },
  { id: 'marches', label: 'Repères marchés' },
];

export default function CalendarAlerts() {
  const [ref, setRef] = useState(() => loadReference()?.data || { regions: [], calendars: {} });
  const [region, setRegion] = useState('Sikasso');
  const [alerts, setAlerts] = useState(null);
  const [smsStatus, setSmsStatus] = useState(null);
  const [phone, setPhone] = useState('');
  const [consent, setConsent] = useState(false);
  const [types, setTypes] = useState(['meteo', 'calendrier', 'phytosanitaire']);
  const [notice, setNotice] = useState('');
  const [preview, setPreview] = useState('');
  const [error, setError] = useState('');
  const [offline, setOffline] = useState(!navigator.onLine);

  useEffect(() => {
    const on = () => setOffline(false), off = () => setOffline(true);
    window.addEventListener('online', on); window.addEventListener('offline', off);
    return () => { window.removeEventListener('online', on); window.removeEventListener('offline', off); };
  }, []);

  useEffect(() => {
    (async () => {
      try {
        const r = await fetch('/api/reference');
        if (r.ok) { const d = await r.json(); setRef(d); saveReference(d); }
      } catch {}
      try { const r = await fetch('/api/sms/status'); if (r.ok) setSmsStatus(await r.json()); } catch {}
    })();
  }, []);

  useEffect(() => {
    let alive = true;
    (async () => {
      try {
        const r = await fetch(`/api/alerts?region=${encodeURIComponent(region)}`);
        if (r.ok && alive) setAlerts(await r.json());
      } catch {}
    })();
    return () => { alive = false; };
  }, [region]);

  const reg = (ref.regions || []).find(r => r.name === region);
  const calendar = (ref.calendars || {})[region] || {};

  const toggleType = (id) => setTypes(t => t.includes(id) ? t.filter(x => x !== id) : [...t, id]);

  const subscribe = async (e) => {
    e.preventDefault();
    setError(''); setNotice(''); setPreview('');
    if (!consent) { setError('Vous devez donner votre consentement explicite pour recevoir des SMS.'); return; }
    try {
      const r = await fetch('/api/sms/subscribe', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ phone, region, alert_types: types, consent }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || 'Inscription impossible');
      setSmsStatus(d);
      setNotice(d.configured ? 'Inscription SMS enregistrée et service actif.' : 'Inscription enregistrée. SMS non configuré sur le serveur : aucun message ne sera envoyé.');
      const s = await fetch('/api/sms/send', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ phone: d.phone, region }),
      });
      if (s.ok) setPreview((await s.json()).preview || '');
    } catch (err) { setError(err.message); }
  };

  const unsubscribe = async () => {
    setError(''); setNotice('');
    try {
      const r = await fetch('/api/sms/subscribe', {
        method: 'DELETE', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ phone, region, consent: true }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || 'Désabonnement impossible');
      setNotice('Abonnement SMS désactivé.');
      setSmsStatus(await (await fetch('/api/sms/status')).json());
    } catch (err) { setError(err.message); }
  };

  return (
    <div className="space-y-6">
      <div className="card p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <p className="text-emerald-400 text-xs font-semibold uppercase tracking-wide mb-1">SENEKELA IA · Calendrier & alertes</p>
          <h2 className="text-2xl font-bold text-white">Calendrier cultural et alertes par zone</h2>
          <p className="text-sm text-slate-400 mt-1">Fenêtres de semis, repères agroclimatiques et alertes datées avec leur source et leur confiance.</p>
        </div>
        <select className="input md:w-56" value={region} onChange={e => setRegion(e.target.value)}>
          {(ref.regions || []).map(r => <option key={r.name} value={r.name}>{r.name}</option>)}
        </select>
      </div>

      {offline && <div className="rounded-lg p-3 text-xs bg-sky-950/40 border border-sky-800 text-sky-200 flex items-center gap-2"><WifiOff className="w-4 h-4" />Mode hors ligne : le calendrier et les repères déjà chargés restent consultables ; les alertes en direct et les SMS nécessitent une connexion.</div>}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-6 space-y-4">
          <div className="card p-5">
            <h3 className="font-semibold text-white mb-3 flex items-center gap-2"><CalendarDays className="w-4 h-4 text-emerald-400" />Calendrier cultural · {region}</h3>
            <div className="space-y-2">
              {Object.entries(calendar).map(([season, txt]) => (
                <div key={season} className="bg-[#0b1a13] rounded-lg p-3">
                  <div className="text-xs text-emerald-300 font-semibold">{season}</div>
                  <div className="text-sm text-slate-200 mt-0.5">{txt}</div>
                </div>
              ))}
            </div>
            {reg && (
              <div className="grid grid-cols-2 gap-3 mt-4">
                <div className="bg-[#0b1a13] rounded-lg p-3"><div className="text-[11px] text-slate-400 flex items-center gap-1"><CloudRain className="w-3 h-3" />Pluie annuelle</div><div className="font-semibold mt-1 text-sm">{reg.rainfall_min_mm}–{reg.rainfall_max_mm} mm</div></div>
                <div className="bg-[#0b1a13] rounded-lg p-3"><div className="text-[11px] text-slate-400 flex items-center gap-1"><Thermometer className="w-3 h-3" />Temp. moyenne</div><div className="font-semibold mt-1 text-sm">{reg.temp_c} °C</div></div>
                <div className="bg-[#0b1a13] rounded-lg p-3 col-span-2"><div className="text-[11px] text-slate-400 flex items-center gap-1"><MapPin className="w-3 h-3" />Zone & saison</div><div className="text-sm mt-1">{reg.zone} · {reg.season_start} → {reg.season_end} (~{reg.growing_days} j)</div></div>
              </div>
            )}
            <p className="text-[11px] text-slate-500 mt-3">Source : calendrier cultural régional SENEKELA IA (référentiel {ref.version || 'v3.1'}, mis à jour {ref.updated || '2026-12-28'}). Confiance : élevée pour les repères saisonniers, indicative pour le calendrier réel de l'année.</p>
          </div>

          <div className="card p-5">
            <h3 className="font-semibold text-white mb-3 flex items-center gap-2"><Bell className="w-4 h-4 text-emerald-400" />Alertes pour {region}</h3>
            {alerts?.alerts?.length ? (
              <div className="space-y-3">
                {alerts.alerts.map(a => (
                  <div key={a.id} className="bg-[#0b1a13] rounded-lg p-3 border border-emerald-900/30 space-y-2">
                    <div className="flex items-center justify-between gap-2 flex-wrap">
                      <div className="font-semibold text-sm text-white">{a.title}</div>
                      <span className={`chip ${SEVERITY[a.severity] || SEVERITY['Info']}`}>{a.severity}</span>
                    </div>
                    <p className="text-xs text-slate-300">{a.message}</p>
                    <p className="text-xs text-slate-200">→ {a.action}</p>
                    <div className="flex flex-wrap gap-2 items-center">
                      <ConfidencePill confidence={a.confidence} />
                      <span className="chip bg-slate-900 border-slate-700 text-slate-400">{a.category}</span>
                    </div>
                    <div className="text-[11px] text-slate-500">Source : {a.source?.name} ({a.source?.updated})</div>
                    {a.agent_referral?.required && <div className="text-[11px] text-amber-300 flex items-start gap-1.5"><AlertTriangle className="w-3.5 h-3.5 mt-0.5 shrink-0" />{a.agent_referral.message}</div>}
                  </div>
                ))}
              </div>
            ) : <p className="text-sm text-slate-400">{offline ? 'Alertes indisponibles hors ligne.' : 'Chargement des alertes…'}</p>}
            <p className="text-[11px] text-slate-500 mt-3">{alerts?.official_source || 'Pour les avis officiels : Direction Nationale de la Météorologie du Mali (DNM).'}</p>
          </div>
        </div>

        <div className="lg:col-span-6 space-y-4">
          <div className="card p-5">
            <h3 className="font-semibold text-white mb-2 flex items-center gap-2"><MessageSquare className="w-4 h-4 text-emerald-400" />Alertes par SMS</h3>
            <p className="text-xs text-slate-400 mb-3">Recevez les alertes de votre zone sur votre téléphone. Consentement explicite obligatoire, désinscription à tout moment.</p>
            {smsStatus && (
              <div className={`rounded-lg p-3 text-xs mb-4 border flex items-start gap-2 ${smsStatus.configured ? 'bg-emerald-950/30 border-emerald-800 text-emerald-200' : 'bg-amber-950/20 border-amber-900/50 text-amber-200'}`}>
                {smsStatus.configured ? <CheckCircle2 className="w-4 h-4 mt-0.5 shrink-0" /> : <AlertTriangle className="w-4 h-4 mt-0.5 shrink-0" />}
                <div><div className="font-semibold">SMS {smsStatus.configured ? 'configuré' : 'non configuré'}</div><div className="mt-0.5">{smsStatus.message} ({smsStatus.subscribers} abonné(s)).</div></div>
              </div>
            )}
            <form onSubmit={subscribe} className="space-y-3">
              <div>
                <label className="label">Numéro de téléphone (Mali)</label>
                <input className="input" placeholder="76 12 34 56 ou +223 76 12 34 56" value={phone} onChange={e => setPhone(e.target.value)} required />
              </div>
              <div>
                <label className="label">Types d'alertes</label>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                  {ALERT_TYPES.map(t => (
                    <label key={t.id} className="flex items-center gap-2 text-xs text-slate-300 bg-[#0b1a13] rounded-lg p-2.5 border border-emerald-900/40 cursor-pointer">
                      <input type="checkbox" className="accent-emerald-500" checked={types.includes(t.id)} onChange={() => toggleType(t.id)} />
                      {t.label}
                    </label>
                  ))}
                </div>
              </div>
              <label className="flex items-start gap-2 text-xs text-slate-300 cursor-pointer">
                <input type="checkbox" className="mt-0.5 accent-emerald-500" checked={consent} onChange={e => setConsent(e.target.checked)} />
                <span>J'accepte de recevoir des SMS d'alertes agricoles de SENEKELA IA au numéro indiqué.</span>
              </label>
              {error && <div className="text-xs text-red-300 bg-red-950/40 border border-red-900/50 rounded-lg p-2.5">{error}</div>}
              {notice && <div className="text-xs text-emerald-300 bg-emerald-950/30 border border-emerald-900/50 rounded-lg p-2.5">{notice}</div>}
              <div className="flex gap-2">
                <button type="submit" className="btn-primary">Activer les alertes SMS</button>
                <button type="button" onClick={unsubscribe} className="btn-secondary shrink-0">Se désabonner</button>
              </div>
            </form>
            {preview && <div className="mt-4 bg-[#0b1a13] rounded-lg p-3 text-xs text-slate-300 border border-emerald-900/40"><div className="text-emerald-300 font-semibold mb-1">Aperçu du SMS (non envoyé si non configuré)</div>{preview}</div>}
          </div>
          <SourceBlock source={{ 'Stockage': 'Base SQLite locale (sms_subscribers)', 'Confidentialité': 'Consentement explicite, aucun numéro partagé', 'Note': smsStatus?.message || 'Vérification du service…' }} />
        </div>
      </div>

      <MaliMap />
    </div>
  );
}
