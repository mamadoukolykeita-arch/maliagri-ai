import React from 'react';
import { Sprout, Map, Box, Activity, CloudSun, BookOpen, Globe } from 'lucide-react';

export default function Navbar({ activeTab, setActiveTab, lang, setLang }) {
  const tabs = [
    { id: 'prediction', label: 'Recommandation IA', icon: Sprout },
    { id: 'map', label: 'Carte du Mali', icon: Map },
    { id: '3d', label: 'Ferme 3D', icon: Box },
    { id: 'disease', label: 'Détection Maladies', icon: Activity },
    { id: 'weather', label: 'Météo & Climat', icon: CloudSun },
    { id: 'doc', label: "Mode d'emploi & QR Code", icon: BookOpen },
  ];

  return (
    <header className="sticky top-0 z-50 glass-panel border-b border-emerald-900/50 px-4 lg:px-8 py-3">
      <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
        
        {/* Brand logo */}
        <div className="flex items-center space-x-3 cursor-pointer" onClick={() => setActiveTab('prediction')}>
          <div className="relative flex items-center justify-center w-11 h-11 rounded-2xl bg-gradient-to-tr from-emerald-600 to-teal-400 shadow-lg glow-emerald">
            <Sprout className="w-6 h-6 text-slate-950" />
            <span className="absolute -top-1 -right-1 flex h-3 w-3">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"></span>
            </span>
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h1 className="text-xl font-extrabold tracking-tight bg-gradient-to-r from-emerald-400 via-teal-200 to-amber-300 bg-clip-text text-transparent">
                MaliAgri AI
              </h1>
              <span className="text-xs px-2 py-0.5 rounded-full bg-emerald-950 border border-emerald-700/60 text-emerald-300 font-medium">
                🇲🇱 v2.0 ML
              </span>
            </div>
            <p className="text-xs text-slate-400">Plateforme IA Agronomique du Mali</p>
          </div>
        </div>

        {/* Navigation Tabs */}
        <nav className="flex items-center space-x-1 overflow-x-auto max-w-full py-1 px-1 bg-[#0c1c14] border border-emerald-900/40 rounded-2xl">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center space-x-2 px-3.5 py-2 rounded-xl text-xs font-semibold transition-all whitespace-nowrap ${
                  isActive
                    ? 'bg-gradient-to-r from-emerald-600 to-teal-600 text-white shadow-md glow-emerald'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-emerald-950/50'
                }`}
              >
                <Icon className={`w-4 h-4 ${isActive ? 'text-white' : 'text-emerald-400'}`} />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </nav>

        {/* Language & Status Toggle */}
        <div className="flex items-center space-x-3">
          <button
            onClick={() => setLang(lang === 'fr' ? 'bm' : 'fr')}
            className="flex items-center space-x-1.5 px-3 py-1.5 rounded-xl bg-emerald-950/80 border border-emerald-700/50 text-xs text-emerald-300 hover:border-emerald-500 transition-colors"
            title="Changer de langue"
          >
            <Globe className="w-3.5 h-3.5 text-emerald-400" />
            <span className="font-bold">{lang === 'fr' ? 'FR 🇫🇷' : 'BAMBARA 🇲🇱'}</span>
          </button>
          
          <div className="hidden sm:flex items-center space-x-2 px-3 py-1.5 rounded-xl bg-emerald-950/40 border border-emerald-900/40 text-xs text-slate-300">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
            <span className="text-[11px] font-medium text-emerald-400">Modèle ML Actif</span>
          </div>
        </div>

      </div>
    </header>
  );
}
