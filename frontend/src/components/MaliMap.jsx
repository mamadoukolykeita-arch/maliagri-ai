import React, { useState } from 'react';
import { MapPin, CloudRain, Thermometer, Layers, Sprout, Info, ChevronRight } from 'lucide-react';

const REGION_DETAILS = {
  "Sikasso": {
    color: "#10B981",
    rainfall: "1000 - 1400 mm",
    soil: "Argilo-limoneux & Ferrugineux",
    crops: ["Coton", "Maïs", "Anacarde", "Mangue", "Igname"],
    temp: "28°C",
    desc: "Le grenier agricole du Mali. Zone à très forte pluviosité, idéale pour les cultures de rente et les vergers de mangues.",
    zone: "Soudano-Guinéenne"
  },
  "Ségou": {
    color: "#059669",
    rainfall: "500 - 800 mm",
    soil: "Limoneux-argileux (Office du Niger)",
    crops: ["Riz irrigué", "Sorgho", "Milet", "Oignon", "Échalote"],
    temp: "32°C",
    desc: "Capitale de la riziculture malienne grâce à l'aménagement hydro-agricole majeur de l'Office du Niger.",
    zone: "Sahelienne"
  },
  "Koulikoro": {
    color: "#34D399",
    rainfall: "700 - 1000 mm",
    soil: "Ferrugineux tropical",
    crops: ["Maïs", "Arachide", "Coton", "Niébé", "Sésame"],
    temp: "30°C",
    desc: "Région agricole charnière reliant Bamako et le centre. Très grande diversité d'oléagineux et céréales.",
    zone: "Soudanienne"
  },
  "Kayes": {
    color: "#F59E0B",
    rainfall: "600 - 900 mm",
    soil: "Sablonneux-argileux",
    crops: ["Arachide", "Maïs", "Sorgho", "Gombo"],
    temp: "36°C",
    desc: "Première région productrice d'arachide du Mali. Fortes températures en saison sèche.",
    zone: "Sahelo-Soudanienne"
  },
  "Mopti": {
    color: "#14B8A6",
    rainfall: "400 - 600 mm",
    soil: "Alluvial (Delta Central du Niger)",
    crops: ["Riz flottant", "Milet", "Sorgho", "Poisson/Élevage"],
    temp: "34°C",
    desc: "Le Delta Central du Niger favorise la riziculture de submersion et la culture du mil en zone sahélienne.",
    zone: "Sahelienne"
  },
  "Tombouctou": {
    color: "#D97706",
    rainfall: "150 - 300 mm",
    soil: "Sablonneux & Alluvial",
    crops: ["Milet", "Niébé", "Ble rouge", "Blé de décrue"],
    temp: "39°C",
    desc: "Agriculture de décrue sur les berges du fleuve Niger et pastoralisme transhumant.",
    zone: "Saharan"
  },
  "Gao": {
    color: "#EAB308",
    rainfall: "100 - 250 mm",
    soil: "Dunaire sablonneux",
    crops: ["Milet", "Bourgou", "Niébé"],
    temp: "40°C",
    desc: "Zone aride sahélienne. Cultures concentrées dans la bande fluviale du fleuve Niger.",
    zone: "Saharan"
  },
  "Kidal": {
    color: "#B45309",
    rainfall: "< 100 mm",
    soil: "Rocailleux & Sablonneux",
    crops: ["Maraîchage sous oasis", "Datte", "Pastoralisme"],
    temp: "41°C",
    desc: "Agriculture oasienne et pastoralisme d'altitude dans l'Adrar des Ifoghas.",
    zone: "Saharienne"
  },
  "Bamako": {
    color: "#10B981",
    rainfall: "800 - 1100 mm",
    soil: "Ferrugineux",
    crops: ["Maraîchage peri-urbain", "Légumes", "Volaille"],
    temp: "31°C",
    desc: "District de la capitale centré sur le maraîchage intensif et la distribution locale.",
    zone: "Soudanienne"
  },
  "Ménaka": {
    color: "#D97706",
    rainfall: "100 - 200 mm",
    soil: "Sablonneux",
    crops: ["Milet", "Gomme arabique", "Élevage"],
    temp: "39°C",
    desc: "Zone pastorale de l'est du Mali avec cultures de subsistance résistantes.",
    zone: "Saharienne"
  }
};

export default function MaliMap() {
  const [selectedRegion, setSelectedRegion] = useState("Sikasso");
  const details = REGION_DETAILS[selectedRegion];

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="glass-panel rounded-3xl p-6 border border-emerald-800/40">
        <div className="flex items-center space-x-3">
          <div className="p-3 rounded-2xl bg-emerald-900/60 text-emerald-400">
            <MapPin className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-white">Carte Agrométéorologique du Mali 🇲🇱</h2>
            <p className="text-xs text-slate-300">Cliquez sur une région pour explorer les données climatiques et les sols agricoles</p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        
        {/* SVG Interactive Map (7 cols) */}
        <div className="lg:col-span-7 glass-panel rounded-3xl p-6 border border-emerald-800/40 flex flex-col justify-between">
          <div className="text-xs text-slate-400 font-semibold mb-4 flex items-center justify-between">
            <span>SELECTIONNEZ UNE REGION SUR LA CARTE :</span>
            <span className="text-emerald-400 font-bold">{selectedRegion} Sélectionnée</span>
          </div>

          {/* Region Buttons Interactive Grid / Styled Map */}
          <div className="relative min-h-[380px] bg-[#07130c] rounded-2xl border border-emerald-900/60 p-4 flex flex-col justify-between overflow-hidden">
            <div className="absolute inset-0 bg-[radial-gradient(#10b981_1px,transparent_1px)] [background-size:16px_16px] opacity-10 pointer-events-none"></div>

            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 relative z-10">
              {Object.keys(REGION_DETAILS).map((reg) => {
                const isSelected = selectedRegion === reg;
                const info = REGION_DETAILS[reg];
                return (
                  <button
                    key={reg}
                    onClick={() => setSelectedRegion(reg)}
                    className={`p-3.5 rounded-2xl border text-left transition-all flex flex-col justify-between group ${
                      isSelected
                        ? 'bg-emerald-600 text-white border-emerald-400 shadow-lg glow-emerald scale-[1.02]'
                        : 'bg-[#0e2117] text-slate-200 border-emerald-900/60 hover:border-emerald-700 hover:bg-[#122b1f]'
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-sm">{reg}</span>
                      <span className={`w-2.5 h-2.5 rounded-full`} style={{ backgroundColor: info.color }}></span>
                    </div>
                    <div className="text-[10px] opacity-80 mt-2">
                      <div>Pluie: {info.rainfall}</div>
                      <div className="font-semibold text-amber-300">{info.crops[0]}</div>
                    </div>
                  </button>
                );
              })}
            </div>

            <div className="mt-4 pt-3 border-t border-emerald-900/60 flex items-center justify-between text-[11px] text-slate-400">
              <span className="flex items-center space-x-1">
                <Info className="w-3.5 h-3.5 text-emerald-400" />
                <span>Données basées sur les stations agrométéorologiques de Mali-Météo</span>
              </span>
              <span className="text-emerald-400 font-medium">10 Régions Couvertes</span>
            </div>
          </div>
        </div>

        {/* Region Detail Card (5 cols) */}
        <div className="lg:col-span-5 glass-panel rounded-3xl p-6 border border-emerald-800/40 space-y-6">
          <div className="flex items-center justify-between border-b border-emerald-900/60 pb-4">
            <div>
              <span className="text-[10px] font-extrabold uppercase text-emerald-400 bg-emerald-950 px-2.5 py-0.5 rounded-full border border-emerald-800">
                Zone Agro-Écologique: {details.zone}
              </span>
              <h3 className="text-2xl font-black text-white mt-1">{selectedRegion}</h3>
            </div>
            <div className="text-right">
              <div className="text-xs text-slate-400">Temp. Moyenne</div>
              <div className="text-xl font-bold text-amber-400 flex items-center justify-end space-x-1">
                <Thermometer className="w-4 h-4 text-amber-400" />
                <span>{details.temp}</span>
              </div>
            </div>
          </div>

          <p className="text-xs text-slate-300 leading-relaxed bg-[#0c1c14] p-3.5 rounded-2xl border border-emerald-900/60">
            {details.desc}
          </p>

          <div className="space-y-3">
            <div className="bg-[#0c1c14] p-3.5 rounded-2xl border border-emerald-900/60 flex items-center space-x-3">
              <CloudRain className="w-5 h-5 text-sky-400" />
              <div>
                <div className="text-[11px] text-slate-400">Pluviosité Annuelle Moyenne</div>
                <div className="text-sm font-bold text-white">{details.rainfall}</div>
              </div>
            </div>

            <div className="bg-[#0c1c14] p-3.5 rounded-2xl border border-emerald-900/60 flex items-center space-x-3">
              <Layers className="w-5 h-5 text-amber-400" />
              <div>
                <div className="text-[11px] text-slate-400">Types de Sols Dominants</div>
                <div className="text-sm font-bold text-white">{details.soil}</div>
              </div>
            </div>
          </div>

          {/* Key Recommended Crops for this region */}
          <div>
            <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider mb-2 flex items-center space-x-1.5">
              <Sprout className="w-4 h-4 text-emerald-400" />
              <span>Cultures Phares Recommandées</span>
            </h4>
            <div className="flex flex-wrap gap-2">
              {details.crops.map((c) => (
                <span
                  key={c}
                  className="px-3 py-1.5 rounded-xl bg-emerald-950/80 border border-emerald-700/60 text-xs font-bold text-emerald-300 flex items-center space-x-1"
                >
                  <ChevronRight className="w-3 h-3 text-emerald-400" />
                  <span>{c}</span>
                </span>
              ))}
            </div>
          </div>

        </div>

      </div>
    </div>
  );
}
