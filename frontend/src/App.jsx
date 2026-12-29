import React, { useEffect, useState } from 'react';
import { Header, BottomNav } from './components/Navbar';
import PredictionForm from './components/PredictionForm';
import CalendarAlerts from './components/CalendarAlerts';
import DiseaseDetector from './components/DiseaseDetector';
import WeatherWidget from './components/WeatherWidget';
import MarketPrices from './components/MarketPrices';
import VoiceAssistant from './components/VoiceAssistant';
import Documentation from './components/Documentation';
import { Sprout, ScanLine, CalendarDays, CloudSun, Store, Mic, WifiOff, ArrowUpRight, Sparkles, ShieldCheck } from 'lucide-react';
import { saveReference } from './lib/referenceCache';

const EXPLORE = [
  { id: 'calendar', label: 'Calendrier', icon: CalendarDays, component: CalendarAlerts },
  { id: 'weather', label: 'Météo', icon: CloudSun, component: WeatherWidget },
  { id: 'markets', label: 'Marchés', icon: Store, component: MarketPrices },
  { id: 'assistant', label: 'Assistant', icon: Mic, component: VoiceAssistant },
];

const ACTIONS = [
  { no: '01', title: 'Choisir une culture', sub: 'Région, sol, budget, saison', icon: Sprout, tint: 'bg-emerald-100 text-emerald-800', run: () => document.getElementById('recommandation')?.scrollIntoView({ behavior: 'smooth' }) },
  { no: '02', title: 'Scanner une feuille', sub: 'Photo + OpenCV, maladies', icon: ScanLine, tint: 'bg-amber-100 text-amber-800', run: (go) => go('scan') },
  { no: '03', title: 'Calendrier & alertes', sub: 'Semis, météo, SMS par zone', icon: CalendarDays, tint: 'bg-sky-100 text-sky-800', run: (go) => go('explore', 'calendar') },
  { no: '04', title: 'Prix des marchés', sub: 'Cours indicatifs datés', icon: Store, tint: 'bg-orange-100 text-orange-800', run: (go) => go('explore', 'markets') },
];

const HERO_STATS = [
  ['10', 'régions'],
  ['12', 'cultures'],
  ['47', 'relevés de prix'],
  ['9', 'documents sources'],
];

function readHash() {
  const raw = window.location.hash.replace(/^#\/?/, '');
  const [tab, sub] = raw.split('/');
  const valid = ['home', 'scan', 'explore', 'guide'];
  const t = valid.includes(tab) ? tab : 'home';
  const s = EXPLORE.some(e => e.id === sub) ? sub : 'calendar';
  return { tab: t, sub: s };
}

export default function App() {
  const initial = readHash();
  const [activeTab, setActiveTab] = useState(initial.tab);
  const [exploreTab, setExploreTab] = useState(initial.sub);
  const [online, setOnline] = useState(navigator.onLine);

  useEffect(() => {
    const on = () => setOnline(true), off = () => setOnline(false);
    const onHash = () => { const h = readHash(); setActiveTab(h.tab); setExploreTab(h.sub); };
    window.addEventListener('online', on); window.addEventListener('offline', off);
    window.addEventListener('popstate', onHash);
    window.addEventListener('hashchange', onHash);
    fetch('/api/reference').then(r => r.ok ? r.json() : null).then(d => { if (d) saveReference(d); }).catch(() => {});
    if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(() => {});
    return () => {
      window.removeEventListener('online', on); window.removeEventListener('offline', off);
      window.removeEventListener('popstate', onHash); window.removeEventListener('hashchange', onHash);
    };
  }, []);

  const go = (tab, sub) => {
    setActiveTab(tab);
    const nextSub = sub || (tab === 'explore' ? exploreTab : null);
    if (sub) setExploreTab(sub);
    const hash = `#${tab}${tab === 'explore' && nextSub ? `/${nextSub}` : ''}`;
    if (window.location.hash !== hash) window.history.pushState(null, '', hash);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const ExploreComponent = EXPLORE.find(e => e.id === exploreTab)?.component || CalendarAlerts;

  return (
    <div className="min-h-screen flex flex-col">
      <Header online={online} onHome={() => go('home')} />

      {!online && (
        <div className="bg-sky-50 border-b border-sky-200 text-sky-900 text-xs px-4 py-2 flex items-center justify-center gap-2">
          <WifiOff className="w-3.5 h-3.5" />Mode hors ligne : fiches, calendriers et prix déjà chargés restent accessibles. Scan photo, assistant et SMS nécessitent une connexion.
        </div>
      )}

      <main className="max-w-5xl mx-auto px-4 lg:px-6 py-6 pb-36 flex-1 w-full">
        {activeTab === 'home' && (
          <div className="space-y-6">
            <section className="hero text-white">
              <svg className="hero-emblem" viewBox="0 0 200 200" fill="none" aria-hidden="true">
                <circle cx="100" cy="100" r="84" stroke="currentColor" strokeWidth="1" />
                <circle cx="100" cy="100" r="62" stroke="currentColor" strokeWidth="1" strokeDasharray="4 6" />
                <path d="M100 152V86M100 106c-24 0-38-16-38-38 24 0 38 16 38 38ZM100 92c22 0 36-15 36-36-22 0-36 15-36 36Z" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
              </svg>
              <div className="relative z-10 px-7 sm:px-9 pt-8 sm:pt-10 pb-8 max-w-2xl">
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/15 border border-white/25 text-[11px] font-bold tracking-wide mb-4">
                  <Sparkles className="w-3.5 h-3.5 text-[#f4d58d]" /> SENEKELA IA · VOTRE COPILOTE AGRICOLE
                </span>
                <h2 className="display text-3xl sm:text-[44px] leading-[1.1] font-bold">Cultivez mieux,<br /><span className="text-[#f4d58d]">décidez avec confiance.</span></h2>
                <p className="text-sm sm:text-base text-white/80 mt-3 leading-relaxed">Choix de culture, scan de feuille, calendriers, alertes et prix du marché — chaque conseil est sourcé, explicable et adapté au Mali.</p>
                <div className="flex flex-wrap gap-3 mt-6">
                  <button onClick={() => document.getElementById('recommandation')?.scrollIntoView({ behavior: 'smooth' })}
                    className="px-5 py-3 rounded-2xl bg-white text-[#0e3b2c] text-sm font-bold hover:bg-[#f2f7f2] transition-colors shadow-lg">
                    Choisir une culture
                  </button>
                  <button onClick={() => go('scan')}
                    className="px-5 py-3 rounded-2xl bg-white/10 border border-white/30 text-white text-sm font-semibold hover:bg-white/20 transition-colors">
                    Scanner une feuille
                  </button>
                </div>
              </div>
              <div className="stat-strip relative z-10">
                {HERO_STATS.map(([n, label]) => (
                  <div key={label} className="bg-[#0e3b2c]/35 px-5 py-3.5">
                    <div className="display text-xl font-bold text-[#f4d58d]">{n}</div>
                    <div className="text-[11px] text-white/75">{label}</div>
                  </div>
                ))}
              </div>
            </section>

            <div className="trust-bar">
              <ShieldCheck className="w-4 h-4 shrink-0" />
              <span>Chaque conseil est <strong>sourcé</strong> et accompagné d'un <strong>niveau de confiance</strong> — en cas de doute, orientation vers un agent agricole.</span>
            </div>

            <section>
              <div className="flex items-end justify-between mb-3">
                <h3 className="display text-xl font-bold text-[#102a20]">Que voulez-vous faire ?</h3>
                <span className="text-xs text-[#65776c]">Tout en un seul endroit</span>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {ACTIONS.map((a) => {
                  const Icon = a.icon;
                  return (
                    <button key={a.title} onClick={() => a.run(go)} className="action-tile p-4 flex items-center gap-3.5 text-left group">
                      <span className={`w-12 h-12 rounded-2xl flex items-center justify-center shrink-0 ${a.tint}`}><Icon className="w-5 h-5" /></span>
                      <div className="flex-1">
                        <div className="text-[10px] font-extrabold tracking-[0.18em] text-[#c49a4b]">{a.no}</div>
                        <div className="font-bold text-sm text-[#102a20]">{a.title}</div>
                        <div className="text-xs text-[#65776c] mt-0.5">{a.sub}</div>
                      </div>
                      <ArrowUpRight className="w-4 h-4 text-[#9aab9f] group-hover:text-emerald-700 transition-colors" />
                    </button>
                  );
                })}
              </div>
              <button onClick={() => go('explore', 'assistant')} className="action-tile w-full mt-3 p-4 flex items-center gap-3.5 text-left group">
                <span className="w-12 h-12 rounded-2xl flex items-center justify-center shrink-0 bg-violet-100 text-violet-800"><Mic className="w-5 h-5" /></span>
                <div className="flex-1">
                  <div className="text-[10px] font-extrabold tracking-[0.18em] text-[#c49a4b]">05</div>
                  <div className="font-bold text-sm text-[#102a20]">Assistant vocal agricole <span className="ml-1.5 text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-violet-50 text-violet-700 border border-violet-200">RAG</span></div>
                  <div className="text-xs text-[#65776c] mt-0.5">Posez votre question à la voix · réponses documentées et citées</div>
                </div>
                <ArrowUpRight className="w-4 h-4 text-[#9aab9f] group-hover:text-emerald-700 transition-colors" />
              </button>
            </section>

            <div className="pt-2">
              <div className="flex items-center gap-3 mb-4">
                <span className="w-8 h-[2px] bg-[#d9a441] rounded-full" />
                <span className="eyebrow">Outil 01 · Recommandation de culture</span>
              </div>
              <div id="recommandation"><PredictionForm embedded /></div>
            </div>
          </div>
        )}

        {activeTab === 'scan' && <DiseaseDetector />}
        {activeTab === 'explore' && (
          <div className="space-y-5">
            <div className="soft-panel rounded-2xl p-1.5 flex gap-1.5 overflow-x-auto">
              {EXPLORE.map(e => {
                const Icon = e.icon;
                const active = exploreTab === e.id;
                return (
                  <button key={e.id} onClick={() => go('explore', e.id)}
                    className={`inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-bold whitespace-nowrap transition-all flex-1 justify-center ${active ? 'bg-[#0e3b2c] text-white shadow-[0_6px_16px_rgba(14,59,44,0.18)]' : 'text-[#43594c] hover:bg-white hover:text-[#0e3b2c]'}`}>
                    <Icon className="w-3.5 h-3.5" />{e.label}
                  </button>
                );
              })}
            </div>
            <ExploreComponent />
          </div>
        )}
        {activeTab === 'guide' && <Documentation />}
      </main>

      <footer className="border-t border-[#e6e9e1] bg-white/70 py-5 px-4 text-xs text-[#65776c] pb-28">
        <div className="max-w-5xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2">
          <span className="font-bold text-[#102a20]">SENEKELA IA · Conseil agronomique du Mali</span>
          <span>v5.0.0 · sources & confiance affichées · senekela-ia.onrender.com</span>
        </div>
      </footer>

      <BottomNav activeTab={activeTab} setActiveTab={go} />
    </div>
  );
}
