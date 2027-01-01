import React, { useEffect, useState } from 'react';
import PageHeader from './PageHeader';
import { CalendarDays, Bell, MessageSquare, CloudRain, Thermometer, MapPin, CheckCircle2, AlertTriangle, WifiOff, Smartphone } from 'lucide-react';
import { ConfidencePill, AgentReferral, SourceBlock } from './SourceBadge';
import MaliMap from './MaliMap';
import { loadReference, saveReference } from '../lib/referenceCache';
import { pwaSupported, pwaEnabled, pwaPermission, enablePwaAlerts, disablePwaAlerts, checkAndNotify } from '../lib/pwaAlerts';

const SEVERITY = {
  'Critique': 'bg-red-50 border-red-300 text-red-900',
  'Élevé': 'bg-orange-50 border-orange-300 text-orange-900',
  'Moyen': 'bg-amber-50 border-amber-300 text-amber-900',
  'Info': 'bg-sky-50 border-sky-300 text-sky-900',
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
  const [official, setOfficial] = useState(null);
  const [smsStatus, setSmsStatus] = useState(null);
  const [phone, setPhone] = useState('');
  const [consent, setConsent] = useState(false);
  const [types, setTypes] = useState(['meteo', 'calendrier', 'phytosanitaire']);
  const [notice, setNotice] = useState('');
  const [preview, setPreview] = useState('');
  const [error, setError] = useState('');
  const [offline, setOffline] = useState(!navigator.onLine);
  const [pwa, setPwa] = useState(() => ({ enabled: pwaEnabled(), permission: pwaPermission(), message: '' }));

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
      try { const r = await fetch('/api/official-alerts'); if (r.ok) setOfficial(await r.json()); } catch {}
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

  useEffect(() => {
    if (!pwa.enabled) return;
    let alive = true;
    const poll = async () => {
      try {
        const [a, o] = await Promise.all([
          fetch(`/api/alerts?region=${encodeURIComponent(region)}`).then(r => r.ok ? r.json() : null),
          fetch('/api/official-alerts').then(r => r.ok ? r.json() : null),
        ]);
        if (!alive) return;
        if (a) setAlerts(a);
        if (o) setOfficial(o);
        await checkAndNotify({ region, alerts: a, official: o });
      } catch {}
    };
    poll();
    const timer = setInterval(poll, 600000);
    document.addEventListener('visibilitychange', poll);
    return () => { alive = false; clearInterval(timer); document.removeEventListener('visibilitychange', poll); };
  }, [pwa.enabled, region]);

  const togglePwa = async () => {
    if (pwa.enabled) {
      disablePwaAlerts();
      setPwa({ enabled: false, permission: pwaPermission(), message: 'Notifications PWA désactivées sur cet appareil.' });
      return;
    }
    const res = await enablePwaAlerts();
    setPwa({ enabled: res.enabled, permission: pwaPermission(), message: res.message });
  };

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
      <PageHeader eyebrow="Calendrier & alertes" title="Calendrier cultural et alertes par zone" subtitle="Fenêtres de semis, repères agroclimatiques et alertes datées avec leur source et leur confiance."
        aside={<select className="input md:w-56" value={region} onChange={e => setRegion(e.target.value)}>
          {(ref.regions || []).map(r => <option key={r.name} value={r.name}>{r.name}</option>)}
        </select>} />

      {offline && <div className="rounded-lg p-3 text-xs bg-sky-50 border border-sky-300 text-sky-900 flex items-center gap-2"><WifiOff className="w-4 h-4" />Mode hors ligne : le calendrier et les repères déjà chargés restent consultables ; les alertes en direct et les SMS nécessitent une connexion.</div>}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-6 space-y-4">
          <div className="card p-5">
            <h3 className="font-semibold text-[#102a20] mb-3 flex items-center gap-2"><CalendarDays className="w-4 h-4 text-emerald-700" />Calendrier cultural · {region}</h3>
            <div className="space-y-2">
              {Object.entries(calendar).map(([season, txt]) => (
                <div key={season} className="bg-[#f7f9f5] rounded-lg p-3">
                  <div className="text-xs text-emerald-800 font-semibold">{season}</div>
                  <div className="text-sm text-[#24382c] mt-0.5">{txt}</div>
                </div>
              ))}
            </div>
            {reg && (
              <div className="grid grid-cols-2 gap-3 mt-4">
                <div className="bg-[#f7f9f5] rounded-lg p-3"><div className="text-[11px] text-[#65776c] flex items-center gap-1"><CloudRain className="w-3 h-3" />Pluie annuelle</div><div className="font-semibold mt-1 text-sm">{reg.rainfall_min_mm}–{reg.rainfall_max_mm} mm</div></div>
                <div className="bg-[#f7f9f5] rounded-lg p-3"><div className="text-[11px] text-[#65776c] flex items-center gap-1"><Thermometer className="w-3 h-3" />Temp. moyenne</div><div className="font-semibold mt-1 text-sm">{reg.temp_c} °C</div></div>
                <div className="bg-[#f7f9f5] rounded-lg p-3 col-span-2"><div className="text-[11px] text-[#65776c] flex items-center gap-1"><MapPin className="w-3 h-3" />Zone & saison</div><div className="text-sm mt-1">{reg.zone} · {reg.season_start} → {reg.season_end} (~{reg.growing_days} j)</div></div>
              </div>
            )}
            <p className="text-[11px] text-[#7b8e81] mt-3">Source : calendrier cultural régional SENEKELA IA (référentiel {ref.version || 'v3.1'}, mis à jour {ref.updated || '2026-12-28'}). Confiance : élevée pour les repères saisonniers, indicative pour le calendrier réel de l'année.</p>
          </div>

          <div className="card p-5">
            <h3 className="font-semibold text-[#102a20] mb-3 flex items-center gap-2"><Bell className="w-4 h-4 text-emerald-700" />Alertes pour {region}</h3>
            {alerts?.alerts?.length ? (
              <div className="space-y-3">
                {alerts.alerts.map(a => (
                  <div key={a.id} className="bg-[#f7f9f5] rounded-lg p-3 border border-[#e2ebe3] space-y-2">
                    <div className="flex items-center justify-between gap-2 flex-wrap">
                      <div className="font-semibold text-sm text-[#102a20]">{a.title}</div>
                      <span className={`chip ${SEVERITY[a.severity] || SEVERITY['Info']}`}>{a.severity}</span>
                    </div>
                    <p className="text-xs text-[#3f5648]">{a.message}</p>
                    <p className="text-xs text-[#24382c]">→ {a.action}</p>
                    <div className="flex flex-wrap gap-2 items-center">
                      <ConfidencePill confidence={a.confidence} />
                      <span className="chip bg-slate-100 border-slate-300 text-slate-600">{a.category}</span>
                    </div>
                    <div className="text-[11px] text-[#7b8e81]">Source : {a.source?.name} ({a.source?.updated})</div>
                    {a.agent_referral?.required && <div className="text-[11px] text-[#b87b19] flex items-start gap-1.5"><AlertTriangle className="w-3.5 h-3.5 mt-0.5 shrink-0" />{a.agent_referral.message}</div>}
                  </div>
                ))}
              </div>
            ) : <p className="text-sm text-[#65776c]">{offline ? 'Alertes indisponibles hors ligne.' : 'Chargement des alertes…'}</p>}
            <p className="text-[11px] text-[#7b8e81] mt-3">{alerts?.official_source || 'Pour les avis officiels : Agence Nationale de la Météorologie du Mali (Mali-Météo, ex-DNM).'}</p>
          </div>

          <div className="card p-5">
            <h3 className="font-semibold text-[#102a20] mb-1 flex items-center gap-2"><AlertTriangle className="w-4 h-4 text-amber-600" />Vigilance officielle · Mali-Météo</h3>
            <p className="text-xs text-[#65776c] mb-3">Bulletin publié par l'Agence Nationale de la Météorologie du Mali (ex-DNM), lu en direct sur malimeteo.ml.</p>
            {!official && <p className="text-xs text-[#65776c]">Chargement du bulletin officiel…</p>}
            {official && !official.available && <div className="text-xs text-amber-900 bg-amber-50 border border-amber-300 rounded-lg p-3">{official.error}. Consulter directement <a className="underline" href={official.url} target="_blank" rel="noreferrer">malimeteo.ml/alertes</a>.</div>}
            {official?.available && (
              <>
                <div className={`rounded-lg p-3 text-xs mb-3 border ${official.active_count ? 'bg-red-50 border-red-300 text-red-900' : 'bg-emerald-50 border-emerald-300 text-emerald-900'}`}>
                  <div className="font-semibold">{official.active_count ? `${official.active_count} alerte(s) officielle(s) active(s)` : 'Aucune alerte officielle active actuellement'}</div>
                  <div className="mt-0.5 opacity-90">Vérifié le {official.checked_at} · <a className="underline" href={official.url} target="_blank" rel="noreferrer">Voir le bulletin officiel</a></div>
                </div>
                {official.active_alerts.map((a, i) => (
                  <div key={i} className="bg-[#f7f9f5] rounded-lg p-3 text-xs mb-2 border border-[#e2ebe3]">
                    <div className="font-semibold text-[#102a20]">{a.headline || a.title}</div>
                    <div className="text-[#65776c] mt-1">{a.severity} · {a.event} · Émis : {a.issued || 'non précisé'}</div>
                    <a className="text-emerald-700 underline inline-block mt-1" href={a.url} target="_blank" rel="noreferrer">Détail officiel</a>
                  </div>
                ))}
                {!official.active_count && official.latest_past_alerts.length > 0 && (
                  <details className="text-xs text-[#65776c]">
                    <summary className="cursor-pointer font-medium">Dernière alerte publiée (expirée)</summary>
                    <div className="bg-[#f7f9f5] rounded-lg p-3 mt-2">
                      <div className="text-[#24382c]">{official.latest_past_alerts[0].headline || official.latest_past_alerts[0].title}</div>
                      <div className="mt-1">Émis : {official.latest_past_alerts[0].issued} · <a className="underline" href={official.latest_past_alerts[0].url} target="_blank" rel="noreferrer">Lire</a></div>
                    </div>
                  </details>
                )}
                <div className="flex flex-wrap gap-2 mt-3">
                  {Object.entries(official.official_links || {}).map(([key, link]) => (
                    <a key={key} href={link.url} target="_blank" rel="noreferrer" className="chip bg-slate-100 border-slate-300 text-slate-600 hover:underline">{link.name.split(' — ')[0]}</a>
                  ))}
                </div>
                <p className="text-[11px] text-[#7b8e81] mt-2">{official.note}</p>
              </>
            )}
          </div>
        </div>

        <div className="lg:col-span-6 space-y-4">
          <div className="card p-5">
            <h3 className="font-semibold text-[#102a20] mb-2 flex items-center gap-2"><Smartphone className="w-4 h-4 text-emerald-700" />Notifications PWA · alternative gratuite aux SMS</h3>
            <p className="text-xs text-[#65776c] mb-3">Alertes de votre zone et vigilances officielles Mali-Météo affichées <strong>sur cet appareil lorsque l'application est ouverte</strong> (vérification toutes les 10 min). Aucun SMS, aucun coût, aucune donnée envoyée à un fournisseur.</p>
            <div className={`rounded-lg p-3 text-xs mb-3 border flex items-start gap-2 ${pwa.enabled ? 'bg-emerald-50 border-emerald-300 text-emerald-800' : 'bg-sky-50 border-sky-300 text-sky-900'}`}>
              {pwa.enabled ? <CheckCircle2 className="w-4 h-4 mt-0.5 shrink-0" /> : <Bell className="w-4 h-4 mt-0.5 shrink-0" />}
              <div>
                <div className="font-semibold">Notifications {pwa.enabled ? 'activées' : 'désactivées'}</div>
                <div className="mt-0.5">{pwa.message || (pwaSupported() ? `Permission : ${pwa.permission}. Ne remplace pas les bulletins officiels Mali-Météo consultés ci-contre.` : 'Ce navigateur ne prend pas en charge les notifications PWA.')}</div>
              </div>
            </div>
            <button type="button" onClick={togglePwa} disabled={!pwaSupported()} className="btn-secondary text-xs">
              {pwa.enabled ? 'Désactiver les notifications PWA' : 'Activer les notifications PWA'}
            </button>
            <p className="text-[11px] text-[#7b8e81] mt-2">Limite honnête : pas de réveil du téléphone ni d'envoi en arrière-plan fermé ; pour une alerte critique, vérifiez aussi le bulletin officiel Mali-Météo.</p>
          </div>

          <div className="card p-5">
            <h3 className="font-semibold text-[#102a20] mb-2 flex items-center gap-2"><MessageSquare className="w-4 h-4 text-emerald-700" />Alertes par SMS</h3>
            <p className="text-xs text-[#65776c] mb-3">Recevez les alertes de votre zone sur votre téléphone. Consentement explicite obligatoire, désinscription à tout moment.</p>
            {smsStatus && (
              <div className={`rounded-lg p-3 text-xs mb-4 border flex items-start gap-2 ${smsStatus.configured ? 'bg-emerald-50 border-emerald-300 text-emerald-800' : 'bg-amber-50 border-amber-300 text-amber-900'}`}>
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
                    <label key={t.id} className="flex items-center gap-2 text-xs text-[#3f5648] bg-[#f7f9f5] rounded-lg p-2.5 border border-[#e6ece3] cursor-pointer">
                      <input type="checkbox" className="accent-emerald-500" checked={types.includes(t.id)} onChange={() => toggleType(t.id)} />
                      {t.label}
                    </label>
                  ))}
                </div>
              </div>
              <label className="flex items-start gap-2 text-xs text-[#3f5648] cursor-pointer">
                <input type="checkbox" className="mt-0.5 accent-emerald-500" checked={consent} onChange={e => setConsent(e.target.checked)} />
                <span>J'accepte de recevoir des SMS d'alertes agricoles de SENEKELA IA au numéro indiqué.</span>
              </label>
              {error && <div className="text-xs text-red-900 bg-red-50 border border-red-300 rounded-lg p-2.5">{error}</div>}
              {notice && <div className="text-xs text-emerald-800 bg-emerald-50 border border-[#e6ece3] rounded-lg p-2.5">{notice}</div>}
              <div className="flex gap-2">
                <button type="submit" className="btn-primary">Activer les alertes SMS</button>
                <button type="button" onClick={unsubscribe} className="btn-secondary shrink-0">Se désabonner</button>
              </div>
            </form>
            {preview && <div className="mt-4 bg-[#f7f9f5] rounded-lg p-3 text-xs text-[#3f5648] border border-[#e6ece3]"><div className="text-emerald-800 font-semibold mb-1">Aperçu du SMS (non envoyé si non configuré)</div>{preview}</div>}
          </div>
          <SourceBlock source={{ 'Stockage': 'Base SQLite locale (sms_subscribers)', 'Confidentialité': 'Consentement explicite, aucun numéro partagé', 'Note': smsStatus?.message || 'Vérification du service…' }} />
        </div>
      </div>

      <MaliMap />
    </div>
  );
}
