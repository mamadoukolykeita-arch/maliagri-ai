import React, { useState } from 'react';
import Navbar from './components/Navbar';
import PredictionForm from './components/PredictionForm';
import MaliMap from './components/MaliMap';
import Farm3DViewer from './components/Farm3DViewer';
import DiseaseDetector from './components/DiseaseDetector';
import WeatherWidget from './components/WeatherWidget';
import Documentation from './components/Documentation';
import { Sprout, ShieldCheck, Cpu, Heart, QrCode } from 'lucide-react';

export default function App() {
  const [activeTab, setActiveTab] = useState('prediction');
  const [lang, setLang] = useState('fr');

  return (
    <div className="min-h-screen bg-[#09150E] text-slate-100 flex flex-col justify-between">
      
      {/* Navigation */}
      <Navbar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        lang={lang}
        setLang={setLang}
      />

      {/* Main Container */}
      <main className="max-w-7xl mx-auto px-4 lg:px-8 py-8 flex-1 w-full space-y-8">
        {activeTab === 'prediction' && <PredictionForm lang={lang} />}
        {activeTab === 'map' && <MaliMap />}
        {activeTab === '3d' && <Farm3DViewer />}
        {activeTab === 'disease' && <DiseaseDetector />}
        {activeTab === 'weather' && <WeatherWidget />}
        {activeTab === 'doc' && <Documentation lang={lang} />}
      </main>

      {/* Footer */}
      <footer className="glass-panel border-t border-emerald-900/60 py-8 px-4 lg:px-8 mt-12">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-6">
          <div className="flex items-center space-x-3">
            <div className="p-2 rounded-xl bg-emerald-900/60 text-emerald-400">
              <Sprout className="w-5 h-5" />
            </div>
            <div>
              <div className="font-bold text-white text-sm">MaliAgri AI 🌱</div>
              <div className="text-xs text-slate-400">Plateforme IA Agronomique & Décisionnelle du Mali</div>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-4 text-xs text-slate-400">
            <span className="flex items-center space-x-1">
              <Cpu className="w-3.5 h-3.5 text-emerald-400" />
              <span>Scikit-Learn ML v2.0</span>
            </span>
            <button 
              onClick={() => setActiveTab('doc')}
              className="flex items-center space-x-1 text-emerald-400 hover:underline cursor-pointer"
            >
              <QrCode className="w-3.5 h-3.5" />
              <span>Partager par QR Code</span>
            </button>
            <span className="flex items-center space-x-1">
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
              <span>Données Agrométéo Mali</span>
            </span>
          </div>

          <div className="text-xs text-slate-500 flex items-center space-x-1">
            <span>Développé pour l'Agriculture Malienne avec</span>
            <Heart className="w-3.5 h-3.5 text-emerald-400 fill-emerald-400 inline" />
          </div>
        </div>
      </footer>

    </div>
  );
}
