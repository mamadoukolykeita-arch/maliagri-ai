import React, { useState } from 'react';
import Navbar from './components/Navbar';
import PredictionForm from './components/PredictionForm';
import MaliMap from './components/MaliMap';
import DiseaseDetector from './components/DiseaseDetector';
import WeatherWidget from './components/WeatherWidget';
import Documentation from './components/Documentation';
import { Sprout } from 'lucide-react';

export default function App() {
  const [activeTab, setActiveTab] = useState('prediction');

  return (
    <div className="min-h-screen bg-[#0b1610] text-slate-100 flex flex-col">
      <Navbar activeTab={activeTab} setActiveTab={setActiveTab} />

      <main className="max-w-7xl mx-auto px-4 lg:px-8 py-8 flex-1 w-full">
        {activeTab === 'prediction' && <PredictionForm />}
        {activeTab === 'map' && <MaliMap />}
        {activeTab === 'disease' && <DiseaseDetector />}
        {activeTab === 'weather' && <WeatherWidget />}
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
            <span>Données locales vérifiées (référentiel v3)</span>
            <button onClick={() => setActiveTab('doc')} className="text-emerald-400 hover:underline">Guide & partage</button>
          </div>
        </div>
      </footer>
    </div>
  );
}
