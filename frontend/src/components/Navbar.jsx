import React from 'react';
import { Sprout, Home, ScanLine, Compass, BookOpen, Wifi, WifiOff } from 'lucide-react';

const MAIN = [
  { id: 'home', label: 'Accueil', icon: Home },
  { id: 'scan', label: 'Scanner', icon: ScanLine },
  { id: 'explore', label: 'Explorer', icon: Compass },
  { id: 'guide', label: 'Guide', icon: BookOpen },
];

export function Header({ online = true }) {
  return (
    <header className="sticky top-0 z-40 bg-white/95 backdrop-blur border-b border-[#dce7dd] px-4 lg:px-8 py-3">
      <div className="max-w-5xl mx-auto flex items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-emerald-700 flex items-center justify-center text-white font-black text-base">S</div>
          <div>
            <h1 className="text-base font-extrabold tracking-tight text-[#10241a]">SENEKELA <span className="text-emerald-700">IA</span></h1>
            <p className="text-[11px] text-[#667a6d]">Conseil agronomique du Mali</p>
          </div>
        </div>
        <div className={`inline-flex items-center gap-1.5 text-xs font-medium px-2.5 py-1 rounded-full border ${online ? 'text-emerald-800 bg-emerald-50 border-emerald-200' : 'text-sky-800 bg-sky-50 border-sky-200'}`}>
          {online ? <Wifi className="w-3.5 h-3.5" /> : <WifiOff className="w-3.5 h-3.5" />}
          <span className="hidden sm:inline">{online ? 'En ligne' : 'Hors ligne'}</span>
        </div>
      </div>
    </header>
  );
}

export function BottomNav({ activeTab, setActiveTab }) {
  return (
    <nav className="fixed bottom-0 inset-x-0 z-40 bg-white/95 backdrop-blur border-t border-[#dce7dd] shadow-[0_-4px_20px_rgba(16,36,26,0.05)]">
      <div className="max-w-lg mx-auto grid grid-cols-4">
        {MAIN.map((tab) => {
          const Icon = tab.icon;
          const active = activeTab === tab.id;
          return (
            <button key={tab.id} onClick={() => setActiveTab(tab.id)}
              className={`flex flex-col items-center justify-center gap-1 py-2.5 text-xs font-semibold transition-colors ${active ? 'text-emerald-800' : 'text-[#6b7e71] hover:text-[#10241a]'}`}>
              <span className={`w-10 h-7 rounded-full flex items-center justify-center ${active ? 'bg-emerald-100' : ''}`}>
                <Icon className="w-5 h-5" />
              </span>
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>
    </nav>
  );
}

export default function Navbar(props) {
  return <Header online={props.online} />;
}
