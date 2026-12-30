import React from 'react';
import { Sprout, Home, ScanLine, Compass, BookOpen, Wifi, WifiOff, Moon, Sun } from 'lucide-react';

const MAIN = [
  { id: 'home', label: 'Accueil', icon: Home },
  { id: 'scan', label: 'Scanner', icon: ScanLine },
  { id: 'explore', label: 'Explorer', icon: Compass },
  { id: 'guide', label: 'Guide', icon: BookOpen },
];

export function Header({ online = true, onHome, theme = 'light', onToggleTheme }) {
  const dark = theme === 'dark';
  return (
    <header className="sticky top-0 z-40 header-glass px-4 lg:px-8 py-3">
      <div className="max-w-5xl mx-auto flex items-center justify-between gap-3">
        <button type="button" onClick={onHome} className="flex items-center gap-3 text-left rounded-xl">
          <div className="w-10 h-10 rounded-2xl bg-gradient-to-br from-[#0e3b2c] to-[#1a7650] flex items-center justify-center text-white shadow-[0_6px_16px_rgba(14,59,44,0.25)]">
            <Sprout className="w-5 h-5" />
          </div>
          <div>
            <h1 className="text-base font-extrabold tracking-tight" style={{color:'var(--ink)'}}>SENEKELA <span className="text-emerald-600">IA</span></h1>
            <p className="text-[11px]" style={{color:'var(--muted)'}}>L'intelligence du champ malien</p>
          </div>
        </button>
        <div className="flex items-center gap-2">
          <button type="button" onClick={onToggleTheme} aria-label={dark ? 'Passer en mode clair' : 'Passer en mode sombre'}
            className="inline-flex items-center gap-1.5 text-xs font-semibold px-3 py-1.5 rounded-full border btn-ghost-soft">
            {dark ? <Sun className="w-3.5 h-3.5" /> : <Moon className="w-3.5 h-3.5" />}
            <span className="hidden sm:inline">{dark ? 'Clair' : 'Sombre'}</span>
          </button>
          <div className={`inline-flex items-center gap-1.5 text-xs font-semibold px-3 py-1.5 rounded-full border ${online ? 'text-emerald-700 bg-emerald-500/10 border-emerald-500/30' : 'text-sky-700 bg-sky-500/10 border-sky-500/30'}`}>
            {online ? <Wifi className="w-3.5 h-3.5" /> : <WifiOff className="w-3.5 h-3.5" />}
            <span className="hidden sm:inline">{online ? 'En ligne' : 'Hors ligne'}</span>
          </div>
        </div>
      </div>
    </header>
  );
}

export function BottomNav({ activeTab, setActiveTab }) {
  return (
    <div className="fixed bottom-4 inset-x-0 z-50 px-4 pointer-events-none">
      <nav className="dock max-w-md mx-auto grid grid-cols-4 p-1.5 pointer-events-auto">
        {MAIN.map((tab) => {
          const Icon = tab.icon;
          const active = activeTab === tab.id;
          return (
            <button key={tab.id} onClick={() => setActiveTab(tab.id)}
              className={`flex flex-col items-center justify-center gap-1 py-2 rounded-[16px] text-[11px] font-bold transition-all duration-200 ${active ? 'bg-gradient-to-br from-[#0e3b2c] to-[#1a7650] text-white shadow-[0_6px_16px_rgba(14,59,44,0.25)]' : 'text-[#6f8075] hover:text-[#0e3b2c]'}`}>
              <Icon className="w-5 h-5" strokeWidth={active ? 2.3 : 1.9} />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </nav>
    </div>
  );
}

export default function Navbar(props) {
  return <Header online={props.online} />;
}
