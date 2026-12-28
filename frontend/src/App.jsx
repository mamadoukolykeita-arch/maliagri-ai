import React, { useEffect, useState } from 'react';
import Navbar from './components/Navbar';
import PredictionForm from './components/PredictionForm';
import CalendarAlerts from './components/CalendarAlerts';
import DiseaseDetector from './components/DiseaseDetector';
import WeatherWidget from './components/WeatherWidget';
import MarketPrices from './components/MarketPrices';
import VoiceAssistant from './components/VoiceAssistant';
import Documentation from './components/Documentation';
import { Sprout, WifiOff, Wifi } from 'lucide-react';
import { loadReference, saveReference } from './lib/referenceCache';

export default function App() {
  const [activeTab, setActiveTab] = useState('prediction');
  const [online, setOnline] = useState(navigator.onLine);

  useEffect(() => {
    const on = () => setOnline(true), off = () => setOnline(false);
    window.addEventListener('online', on); window.addEventListener('offline', off);
    // mise en cache du référentiel pour le mode hors ligne
    fetch('/api/reference').then(r => r.ok ? r.json() : null).then(d => { if (d) saveReference(d); }).catch(() => {});
    // enregistrement du service worker PWA
    if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(() => {});
    return () => { window.removeEventListener('online', on); window.removeEventListener('offline', off); };
  }, []);

  return (
    <div className="min-h-screen bg-[#0b1610] text-slate-100 flex flex-col">
      <Navbar activeTab={activeTab} setActiveTab={setActiveTab} online={online} />

      {!online && (
        <div className="bg-sky-950/80 border-b border-sky-800/60 text-sky-200 text-xs px-4 py-2 flex items-center justify-center gap-2">
          <WifiOff className="w-3.5 h-3.5" />Mode hors ligne : fiches, calendriers et prix déjà chargés restent accessibles. Le scan photo, l'assistant RAG et les SMS nécessitent une connexion.
        </div>
      )}

      <main className="max-w-7xl mx-auto px-4 lg:px-8 py-8 flex-1 w-full">
        {activeTab === 'prediction' && <PredictionForm />}
        {activeTab === 'calendar' && <CalendarAlerts />}
        {activeTab === 'disease' && <DiseaseDetector />}
        {activeTab === 'weather' && <WeatherWidget />}
        {activeTab === 'markets' && <MarketPrices />}
        {activeTab === 'assistant' && <VoiceAssistant />}
        {activeTab === 'doc' && <Documentation />}
      </main>

      <footer className="border-t border-emerald-900/40 py-6 px-4 text-xs text-slate-400">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <Sprout className="w-4 h-4 text-emerald-400" />
            <span className="font-semibold text-slate-200">SENEKELA IA</span>
            <span>· Conseil agronomique du Mali</span>
          </div>
          <div className="flex items-center gap-4">
            <span>Référentiel vérifié v3.1 · sources & confiance affichées</span>
            <span className={`inline-flex items-center gap-1 ${online ? 'text-emerald-400' : 'text-sky-400'}`}>{online ? <Wifi className="w-3 h-3" /> : <WifiOff className="w-3 h-3" />}{online ? 'En ligne' : 'Hors ligne'}</span>
            <button onClick={() => setActiveTab('doc')} className="text-emerald-400 hover:underline">Guide & partage</button>
          </div>
        </div>
      </footer>
    </div>
  );
}
