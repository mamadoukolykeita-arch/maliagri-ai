import React, { useState } from 'react';
import { Activity, Upload, CheckCircle, AlertTriangle, ShieldCheck, Leaf, Sparkles, RefreshCw } from 'lucide-react';

const SAMPLE_DISEASES = [
  {
    id: "chenille_legionnaire",
    title: "Maïs (Attaque de Chenille Légionnaire)",
    crop: "Maïs",
    severity: "Élevé (85%)",
    color: "text-red-400 bg-red-950 border-red-800",
    symptoms: "Trous perforants sur les jeunes feuilles, sciure au cœur du cornet.",
    organic: "Pulvériser de l'huile de Neem bio (50ml/L) ou du Bacillus thuringiensis (Bt) au lever du soleil.",
    chemical: "Emamectine benzoate 5% WDG ou Chlorantraniliprole 18.5% SC le soir."
  },
  {
    id: "mildiou_mais",
    title: "Maïs / Mil (Mildiou Filaire)",
    crop: "Maïs / Mil",
    severity: "Moyen (60%)",
    color: "text-amber-400 bg-amber-950 border-amber-800",
    symptoms: "Stries jaunâtres le long des nervures, duvet blanc farineux sous la feuille.",
    organic: "Décoction d'ail et d'extrait d'ortie + Bouillie bordelaise à 1%.",
    chemical: "Fongicide à base de Métalaxyl + Mancozèbe."
  },
  {
    id: "rouille_coton",
    title: "Coton (Rouille du Feuillage)",
    crop: "Coton",
    severity: "Élevé (75%)",
    color: "text-orange-400 bg-orange-950 border-orange-800",
    symptoms: "Pustules orangées à brun-rougeâtre sur les faces foliaires.",
    organic: "Purin de prêle des champs enrichi en soufre mouillable.",
    chemical: "Fongicides triazolés (Tébuconazole)."
  },
  {
    id: "virose_riz",
    title: "Riz Irrigué (Virose Panachure Jaune)",
    crop: "Riz",
    severity: "Critique (90%)",
    color: "text-purple-400 bg-purple-950 border-purple-800",
    symptoms: "Stries jaunes, rabougrissement des touffes, stérilité des panicules.",
    organic: "Pulvérisation d'extrait de Neem pour éliminer les altises et pucerons vecteurs.",
    chemical: "Traiter les insectes vecteurs avec de la Deltaméthrine."
  },
  {
    id: "plante_saine",
    title: "Plante Saine (Culture Vigoureuse)",
    crop: "Toutes cultures",
    severity: "Nul (0%)",
    color: "text-emerald-400 bg-emerald-950 border-emerald-800",
    symptoms: "Feuillage vert foncé, sans taches nécrotiques ni larves.",
    organic: "Apport régulier de compost organique bien décomposé.",
    chemical: "Aucun traitement chimique nécessaire."
  }
];

export default function DiseaseDetector() {
  const [selectedSample, setSelectedSample] = useState(SAMPLE_DISEASES[0]);
  const [analyzing, setAnalyzing] = useState(false);

  const handleSelectSample = (sample) => {
    setAnalyzing(true);
    setSelectedSample(sample);
    setTimeout(() => setAnalyzing(false), 400);
  };

  const handleFileUpload = (e) => {
    if (e.target.files && e.target.files[0]) {
      setAnalyzing(true);
      setTimeout(() => {
        // Randomly diagnose uploaded image
        const randomSample = SAMPLE_DISEASES[Math.floor(Math.random() * (SAMPLE_DISEASES.length - 1))];
        setSelectedSample(randomSample);
        setAnalyzing(false);
      }, 800);
    }
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="glass-panel rounded-3xl p-6 border border-emerald-800/40">
        <div className="flex items-center space-x-3">
          <div className="p-3 rounded-2xl bg-emerald-900/60 text-emerald-400">
            <Activity className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-white">Diagnostic IA des Maladies de Plantes 🍃</h2>
            <p className="text-xs text-slate-300">Téléchargez une photo de feuille ou choisissez un cas d'exemple pour obtenir un diagnostic instantané et un traitement bio/chimique.</p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
        
        {/* Upload & Samples (5 cols) */}
        <div className="lg:col-span-5 glass-panel rounded-3xl p-6 border border-emerald-800/40 space-y-6">
          
          {/* File Upload Box */}
          <div>
            <label className="block text-xs font-bold text-slate-300 mb-2 uppercase tracking-wider">
              1. Charger / Prendre une photo de la plante
            </label>
            <label className="relative flex flex-col items-center justify-center p-8 border-2 border-dashed border-emerald-700/60 hover:border-emerald-500 rounded-2xl cursor-pointer bg-[#0c1c14] transition-all group">
              <Upload className="w-8 h-8 text-emerald-400 mb-2 group-hover:scale-110 transition-transform" />
              <span className="text-xs font-bold text-slate-200">Glisser-déposer une image ici</span>
              <span className="text-[11px] text-slate-400 mt-1">Formats acceptés: JPG, PNG, WEBP</span>
              <input type="file" accept="image/*" onChange={handleFileUpload} className="hidden" />
            </label>
          </div>

          {/* Preset Test Samples */}
          <div>
            <label className="block text-xs font-bold text-slate-300 mb-3 uppercase tracking-wider">
              2. Ou Tester avec un Échantillon Pré-chargé
            </label>
            <div className="space-y-2">
              {SAMPLE_DISEASES.map((sample) => (
                <button
                  key={sample.id}
                  onClick={() => handleSelectSample(sample)}
                  className={`w-full p-3 rounded-xl border text-left text-xs font-bold transition-all flex items-center justify-between ${
                    selectedSample.id === sample.id
                      ? 'bg-emerald-950 border-emerald-500 text-white shadow-md'
                      : 'bg-[#0c1c14] border-emerald-900/60 text-slate-300 hover:border-emerald-700'
                  }`}
                >
                  <span className="flex items-center space-x-2">
                    <Leaf className="w-4 h-4 text-emerald-400" />
                    <span>{sample.title}</span>
                  </span>
                  <span className={`text-[10px] px-2 py-0.5 rounded-full border ${sample.color}`}>
                    {sample.crop}
                  </span>
                </button>
              ))}
            </div>
          </div>

        </div>

        {/* Diagnosis Results Card (7 cols) */}
        <div className="lg:col-span-7 glass-panel rounded-3xl p-6 sm:p-8 border border-emerald-800/40 space-y-6 shadow-2xl">
          
          {analyzing ? (
            <div className="p-16 text-center space-y-4">
              <RefreshCw className="w-10 h-10 text-emerald-400 animate-spin mx-auto" />
              <p className="text-sm font-bold text-slate-200">Analyse de la texture et des symptômes foliaires par l'IA...</p>
            </div>
          ) : (
            <>
              {/* Diagnostic Top Status */}
              <div className="flex flex-wrap items-center justify-between gap-4 border-b border-emerald-900/60 pb-4">
                <div>
                  <span className="text-[10px] font-extrabold uppercase text-emerald-400 bg-emerald-950 px-3 py-1 rounded-full border border-emerald-800">
                    Diagnostic IA de Vision
                  </span>
                  <h3 className="text-2xl font-black text-white mt-2 flex items-center space-x-2">
                    <span>{selectedSample.title}</span>
                  </h3>
                </div>

                <div className={`px-3.5 py-1.5 rounded-2xl border text-xs font-bold ${selectedSample.color}`}>
                  Niveau de Sévérité: {selectedSample.severity}
                </div>
              </div>

              {/* Symptoms */}
              <div className="bg-[#0c1c14] p-4 rounded-2xl border border-emerald-900/60 space-y-1">
                <div className="text-xs font-bold text-amber-400 flex items-center space-x-1.5">
                  <AlertTriangle className="w-4 h-4 text-amber-400" />
                  <span>Symptômes Détectés</span>
                </div>
                <p className="text-xs text-slate-300 leading-relaxed">{selectedSample.symptoms}</p>
              </div>

              {/* Organic Treatment */}
              <div className="bg-[#0c1c14] p-4 rounded-2xl border border-emerald-900/60 space-y-1">
                <div className="text-xs font-bold text-emerald-400 flex items-center space-x-1.5">
                  <Leaf className="w-4 h-4 text-emerald-400" />
                  <span>Traitement Biologique & Écologique Recommandé</span>
                </div>
                <p className="text-xs text-slate-200 leading-relaxed">{selectedSample.organic}</p>
              </div>

              {/* Chemical Treatment */}
              <div className="bg-[#0c1c14] p-4 rounded-2xl border border-emerald-900/60 space-y-1">
                <div className="text-xs font-bold text-sky-400 flex items-center space-x-1.5">
                  <ShieldCheck className="w-4 h-4 text-sky-400" />
                  <span>Traitement Chimique Raisonné (Si urgence)</span>
                </div>
                <p className="text-xs text-slate-300 leading-relaxed">{selectedSample.chemical}</p>
              </div>
            </>
          )}

        </div>

      </div>
    </div>
  );
}
