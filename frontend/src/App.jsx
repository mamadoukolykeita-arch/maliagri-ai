import React, { useEffect, useState } from 'react';
import { Header, BottomNav } from './components/Navbar';
import PredictionForm from './components/PredictionForm';
import CalendarAlerts from './components/CalendarAlerts';
import DiseaseDetector from './components/DiseaseDetector';
import WeatherWidget from './components/WeatherWidget';
import MarketPrices from './components/MarketPrices';
import VoiceAssistant from './components/VoiceAssistant';
import Documentation from './components/Documentation';
import { Sprout, ScanLine, CalendarDays, CloudSun, Store, Mic, WifiOff, ArrowRight } from 'lucide-react';
import { saveReference } from './lib/referenceCache';

const EXPLORE = [
  { id: 'calendar', label: 'Calendrier', icon: CalendarDays, component: CalendarAlerts },
  { id: 'weather', label: 'Météo', icon: CloudSun, component: WeatherWidget },
  { id: 'markets', label: 'Marchés', icon: Store, component: MarketPrices },
  { id: 'assistant', label: 'Assistant', icon: Mic, component: VoiceAssistant },
];

export default function App() {
  const [activeTab, setActiveTab] = useState('home');
  const [exploreTab, setExploreTab] = useState('calendar');
  const [online, setOnline] = useState(navigator.onLine);

  useEffect(() => {
    const on = () => setOnline(true), off = () => setOnline(false);
    window.addEventListener('online', on); window.addEventListener('offline', off);
    fetch('/api/reference').then(r => r.ok ? r.json() : null).then(d => { if (d) saveReference(d); }).catch(() => {});
    if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(() => {});
    return () => { window.removeEventListener('online', on); window.removeEventListener('offline', off); };
  }, []);

  const go = (tab, sub) => {
    setActiveTab(tab);
    if (sub) setExploreTab(sub);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const ExploreComponent = EXPLORE.find(e => e.id === exploreTab)?.component || CalendarAlerts;

  return (
    <div className="min-h-screen bg-[#f5f8f4] text-[#172b20] flex flex-col">
      <Header online={online} />

      {!online && (
        <div className="bg-sky-50 border-b border-sky-200 text-sky-900 text-xs px-4 py-2 flex items-center justify-center gap-2">
          <WifiOff className="w-3.5 h-3.5" />Mode hors ligne : fiches, calendriers et prix déjà chargés restent accessibles. Scan photo, assistant et SMS nécessitent une connexion.
        </div>
      )}

      <main className="max-w-5xl mx-auto px-4 lg:px-6 py-6 pb-28 flex-1 w-full">
        {activeTab === 'home' && (
          <div className="space-y-6">
            <section className="card p-6 sm:p-7">
              <p className="text-xs font-bold uppercase tracking-wider text-emerald-700 mb-1">SENEKELA IA · ACCUEIL</p>
              <h2 className="text-2xl sm:text-3xl font-extrabold text-[#10241a]">Votre assistant agricole au Mali</h2>
              <p className="text-sm text-[#5c7063] mt-2 max-w-2xl">Choisissez une action ci-dessous. Chaque conseil indique sa source, sa confiance et vous oriente vers un agent agricole en cas de doute.</p>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-5">
                <button onClick={() => document.getElementById('recommandation')?.scrollIntoView({ behavior: 'smooth' })}
                  className="text-left rounded-xl border border-[#d9e5da] bg-[#f7faf7] hover:border-emerald-500 hover:bg-emerald-50/50 p-4 transition-colors flex items-start gap-3">
                  <span className="w-10 h-10 rounded-xl bg-emerald-100 text-emerald-800 flex items-center justify-center shrink-0"><Sprout className="w-5 h-5" /></span>
                  <div><div className="font-semibold text-[#10241a]">Choisir une culture</div><div className="text-xs text-[#5c7063] mt-0.5">Région, sol, budget, saison</div></div>
                  <ArrowRight className="w-4 h-4 text-emerald-700 ml-auto mt-2" />
                </button>
                <button onClick={() => go('scan')}
                  className="text-left rounded-xl border border-[#d9e5da] bg-[#f7faf7] hover:border-emerald-500 hover:bg-emerald-50/50 p-4 transition-colors flex items-start gap-3">
                  <span className="w-10 h-10 rounded-xl bg-amber-100 text-amber-800 flex items-center justify-center shrink-0"><ScanLine className="w-5 h-5" /></span>
                  <div><div className="font-semibold text-[#10241a]">Scanner une feuille</div><div className="text-xs text-[#5c7063] mt-0.5">Photo + OpenCV, maladies</div></div>
                  <ArrowRight className="w-4 h-4 text-emerald-700 ml-auto mt-2" />
                </button>
                <button onClick={() => go('explore', 'calendar')}
                  className="text-left rounded-xl border border-[#d9e5da] bg-[#f7faf7] hover:border-emerald-500 hover:bg-emerald-50/50 p-4 transition-colors flex items-start gap-3">
                  <span className="w-10 h-10 rounded-xl bg-sky-100 text-sky-800 flex items-center justify-center shrink-0"><CalendarDays className="w-5 h-5" /></span>
                  <div><div className="font-semibold text-[#10241a]">Calendrier & alertes</div><div className="text-xs text-[#5c7063] mt-0.5">Semis, météo, SMS par zone</div></div>
                  <ArrowRight className="w-4 h-4 text-emerald-700 ml-auto mt-2" />
                </button>
                <button onClick={() => go('explore', 'markets')}
                  className="text-left rounded-xl border border-[#d9e5da] bg-[#f7faf7] hover:border-emerald-500 hover:bg-emerald-50/50 p-4 transition-colors flex items-start gap-3">
                  <span className="w-10 h-10 rounded-xl bg-orange-100 text-orange-800 flex items-center justify-center shrink-0"><Store className="w-5 h-5" /></span>
                  <div><div className="font-semibold text-[#10241a]">Prix des marchés</div><div className="text-xs text-[#5c7063] mt-0.5">Cours indicatifs datés</div></div>
                  <ArrowRight className="w-4 h-4 text-emerald-700 ml-auto mt-2" />
                </button>
              </div>
              <button onClick={() => go('explore', 'assistant')} className="mt-3 w-full text-left rounded-xl border border-[#d9e5da] bg-[#f7faf7] hover:border-emerald-500 hover:bg-emerald-50/50 p-3.5 transition-colors flex items-center gap-3">
                <span className="w-9 h-9 rounded-xl bg-violet-100 text-violet-800 flex items-center justify-center shrink-0"><Mic className="w-4 h-4" /></span>
                <div className="flex-1"><span className="font-semibold text-[#10241a]">Assistant vocal agricole</span><span className="text-xs text-[#5c7063] ml-2">Posez une question à la voix, réponses documentées et sourcées</span></div>
                <ArrowRight className="w-4 h-4 text-emerald-700" />
              </button>
            </section>

            <div id="recommandation"><PredictionForm embedded /></div>
          </div>
        )}

        {activeTab === 'scan' && <DiseaseDetector />}
        {activeTab === 'explore' && (
          <div className="space-y-4">
            <div className="flex gap-2 overflow-x-auto pb-1">
              {EXPLORE.map(e => {
                const Icon = e.icon;
                const active = exploreTab === e.id;
                return (
                  <button key={e.id} onClick={() => setExploreTab(e.id)}
                    className={`inline-flex items-center gap-2 px-4 py-2 rounded-full text-xs font-semibold whitespace-nowrap border transition-colors ${active ? 'bg-emerald-700 text-white border-emerald-700' : 'bg-white text-[#43594c] border-[#d9e5da] hover:border-emerald-500'}`}>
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

      <footer className="border-t border-[#dce7dd] bg-white py-4 px-4 text-xs text-[#667a6d] pb-20">
        <div className="max-w-5xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2">
          <span className="font-semibold text-[#10241a]">SENEKELA IA · Conseil agronomique du Mali</span>
          <span>Référentiel v3.1 · sources & confiance affichées · lien stable maliagri-ai.onrender.com</span>
        </div>
      </footer>

      <BottomNav activeTab={activeTab} setActiveTab={go} />
    </div>
  );
}
