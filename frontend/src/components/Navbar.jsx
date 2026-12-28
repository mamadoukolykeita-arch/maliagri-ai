import React from 'react';
import { Sprout, CalendarDays, Activity, CloudSun, Store, Mic, BookOpen, Wifi, WifiOff } from 'lucide-react';

export default function Navbar({ activeTab, setActiveTab, online = true }) {
  const tabs = [
    { id: 'prediction', label: 'Recommandation', icon: Sprout },
    { id: 'calendar', label: 'Calendrier & alertes', icon: CalendarDays },
    { id: 'disease', label: 'Diagnostic', icon: Activity },
    { id: 'weather', label: 'Météo', icon: CloudSun },
    { id: 'markets', label: 'Marchés', icon: Store },
    { id: 'assistant', label: 'Assistant vocal', icon: Mic },
    { id: 'doc', label: 'Guide', icon: BookOpen },
  ];

  return (
    <header className="sticky top-0 z-50 bg-[#0f1f16]/95 backdrop-blur border-b border-emerald-900/50 px-4 lg:px-8 py-3">
      <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
        <button className="flex items-center space-x-3" onClick={() => setActiveTab('prediction')}>
          <div className="w-10 h-10 rounded-xl bg-emerald-600 flex items-center justify-center text-white font-black text-lg">S</div>
          <div className="text-left">
            <h1 className="text-lg font-extrabold tracking-tight text-white">SENEKELA <span className="text-emerald-400">IA</span></h1>
            <p className="text-[11px] text-slate-400">Conseil agronomique du Mali</p>
          </div>
        </button>

        <nav className="flex items-center gap-1 overflow-x-auto max-w-full py-1">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            const active = activeTab === tab.id;
            return (
              <button key={tab.id} onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-semibold whitespace-nowrap transition-colors ${active ? 'bg-emerald-600 text-white' : 'text-slate-300 hover:bg-emerald-950 hover:text-white'}`}>
                <Icon className="w-4 h-4" />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </nav>

        <div className={`hidden sm:flex items-center gap-2 text-xs ${online ? 'text-emerald-300' : 'text-sky-300'}`}>
          {online ? <Wifi className="w-3.5 h-3.5" /> : <WifiOff className="w-3.5 h-3.5" />}
          <span>{online ? 'Référentiel vérifié' : 'Mode hors ligne'}</span>
        </div>
      </div>
    </header>
  );
}
