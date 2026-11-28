import React, { useState, useEffect } from 'react';
import { QRCodeSVG } from 'qrcode.react';
import { 
  BookOpen, QrCode, Globe, Copy, Check, Play, RefreshCw, 
  Sprout, Map, Box, Activity, CloudSun, ShieldCheck, Terminal, Cpu, Share2, Smartphone, Info, Key, AlertCircle
} from 'lucide-react';

export default function Documentation({ lang = 'fr' }) {
  const [tunnelUrl, setTunnelUrl] = useState('');
  const [customUrl, setCustomUrl] = useState('');
  const [authToken, setAuthToken] = useState('');
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);
  const [tunnelActive, setTunnelActive] = useState(false);
  const [authNeeded, setAuthNeeded] = useState(false);
  const [activeDocSection, setActiveDocSection] = useState('ngrok');

  useEffect(() => {
    fetchTunnelStatus();
  }, []);

  const fetchTunnelStatus = async () => {
    setLoading(true);
    try {
      const res = await fetch('/api/ngrok/tunnel');
      if (res.ok) {
        const data = await res.json();
        if (data.active && data.url) {
          setTunnelUrl(data.url);
          setTunnelActive(data.url.includes('ngrok') || data.url.includes('loca.lt'));
        } else {
          setTunnelUrl(window.location.origin);
          setTunnelActive(false);
        }
      }
    } catch {
      setTunnelUrl(window.location.origin);
    } finally {
      setLoading(false);
    }
  };

  const handleStartNgrok = async () => {
    setLoading(true);
    setAuthNeeded(false);
    try {
      const res = await fetch('/api/ngrok/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ port: 5173, auth_token: authToken.trim() || undefined })
      });
      if (res.ok) {
        const data = await res.json();
        if (data.url) {
          setTunnelUrl(data.url);
          setTunnelActive(data.status === 'started' || data.status === 'existing');
          if (data.auth_required) {
            setAuthNeeded(true);
          }
        }
      }
    } catch (err) {
      console.error('Erreur démarrage Ngrok:', err);
    } finally {
      setLoading(false);
    }
  };

  const displayUrl = customUrl.trim() || tunnelUrl || window.location.origin;

  const handleCopy = () => {
    navigator.clipboard.writeText(displayUrl);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="space-y-8 max-w-7xl mx-auto">
      
      {/* Header Banner */}
      <div className="glass-panel rounded-3xl p-6 sm:p-8 border border-emerald-800/40 relative overflow-hidden bg-gradient-to-r from-emerald-950/80 via-[#0c1c14] to-teal-950/60">
        <div className="relative z-10 flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div className="space-y-2">
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-emerald-900/60 border border-emerald-700/50 text-emerald-300 text-xs font-bold">
              <BookOpen className="w-3.5 h-3.5" />
              <span>Guide Utilisateur & Partage Réseau</span>
            </div>
            <h2 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
              Mode d'Emploi & Accès Public (QR Code) 📱🌱
            </h2>
            <p className="text-xs sm:text-sm text-slate-300 max-w-3xl leading-relaxed">
              Consultez la documentation complète du projet MaliAgri AI et partagez l'accès en temps réel sur smartphone ou à distance grâce aux tunnels publics (Ngrok / Localtunnel) et au QR Code interactif.
            </p>
          </div>

          <div className="flex items-center space-x-2">
            <button
              onClick={() => setActiveDocSection('ngrok')}
              className={`px-4 py-2.5 rounded-xl text-xs font-bold transition-all flex items-center space-x-2 ${
                activeDocSection === 'ngrok'
                  ? 'bg-gradient-to-r from-emerald-600 to-teal-600 text-white shadow-lg glow-emerald'
                  : 'bg-emerald-950/80 text-slate-300 border border-emerald-900 hover:border-emerald-700'
              }`}
            >
              <QrCode className="w-4 h-4" />
              <span>Accès & QR Code</span>
            </button>
            <button
              onClick={() => setActiveDocSection('guide')}
              className={`px-4 py-2.5 rounded-xl text-xs font-bold transition-all flex items-center space-x-2 ${
                activeDocSection === 'guide'
                  ? 'bg-gradient-to-r from-emerald-600 to-teal-600 text-white shadow-lg glow-emerald'
                  : 'bg-emerald-950/80 text-slate-300 border border-emerald-900 hover:border-emerald-700'
              }`}
            >
              <BookOpen className="w-4 h-4" />
              <span>Mode d'Emploi</span>
            </button>
            <button
              onClick={() => setActiveDocSection('tech')}
              className={`px-4 py-2.5 rounded-xl text-xs font-bold transition-all flex items-center space-x-2 ${
                activeDocSection === 'tech'
                  ? 'bg-gradient-to-r from-emerald-600 to-teal-600 text-white shadow-lg glow-emerald'
                  : 'bg-emerald-950/80 text-slate-300 border border-emerald-900 hover:border-emerald-700'
              }`}
            >
              <Terminal className="w-4 h-4" />
              <span>Tech & Lancement</span>
            </button>
          </div>
        </div>
      </div>

      {/* SECTION 1: NGROK / LOCALTUNNEL & QR CODE SHARING */}
      {activeDocSection === 'ngrok' && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          
          {/* Left Column: QR Code Display Card (5 cols) */}
          <div className="lg:col-span-5 glass-panel rounded-3xl p-6 sm:p-8 border border-emerald-700/50 flex flex-col items-center justify-between text-center space-y-6 shadow-2xl bg-gradient-to-b from-[#0c1c14] to-[#09150E]">
            <div className="space-y-2">
              <span className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full bg-emerald-950 border border-emerald-800 text-emerald-400 text-[11px] font-bold">
                <Share2 className="w-3.5 h-3.5" />
                <span>Scanner avec un Téléphone</span>
              </span>
              <h3 className="text-xl font-black text-white">Scanner le QR Code</h3>
              <p className="text-xs text-slate-300">
                Chaque personne qui scanne ce code accède directement à MaliAgri AI et peut naviguer en toute autonomie.
              </p>
            </div>

            {/* QR Code Graphic Box */}
            <div className="p-5 bg-white rounded-3xl shadow-2xl border-4 border-emerald-500/80 transition-all hover:scale-105">
              <QRCodeSVG
                value={displayUrl}
                size={210}
                bgColor={"#FFFFFF"}
                fgColor={"#062316"}
                level={"H"}
                includeMargin={true}
              />
            </div>

            {/* URL Status */}
            <div className="w-full space-y-3">
              <div className="p-3 rounded-2xl bg-emerald-950/80 border border-emerald-800/60 flex items-center justify-between gap-2 text-xs">
                <span className="text-slate-400 truncate max-w-[220px] font-mono text-[11px]">
                  {displayUrl}
                </span>
                <button
                  onClick={handleCopy}
                  className="px-3 py-1.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold transition-all flex items-center space-x-1 shrink-0"
                >
                  {copied ? <Check className="w-3.5 h-3.5 text-white" /> : <Copy className="w-3.5 h-3.5" />}
                  <span>{copied ? 'Copié !' : 'Copier'}</span>
                </button>
              </div>

              <div className="flex items-center justify-center space-x-2 text-[11px] text-slate-400">
                <span className={`w-2 h-2 rounded-full ${tunnelActive ? 'bg-emerald-400 animate-pulse' : 'bg-amber-400'}`}></span>
                <span>Statut Tunnel: {tunnelActive ? 'Tunnel Public Actif 🌐' : 'Réseau Local / IP Directe'}</span>
              </div>
            </div>
          </div>

          {/* Right Column: Ngrok / Localtunnel Setup & Instructions (7 cols) */}
          <div className="lg:col-span-7 glass-panel rounded-3xl p-6 sm:p-8 border border-emerald-800/40 space-y-6">
            
            <div className="flex items-center justify-between border-b border-emerald-900/60 pb-4">
              <div>
                <h3 className="text-xl font-bold text-white flex items-center space-x-2">
                  <Globe className="w-5 h-5 text-emerald-400" />
                  <span>Configuration du Tunnel Public & Authtoken</span>
                </h3>
                <p className="text-xs text-slate-400 mt-1">
                  Permettez à vos visiteurs et collaborateurs de tester l'application simultanément depuis leur smartphone ou domicile.
                </p>
              </div>
            </div>

            {/* Features Highlight Grid */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="p-4 rounded-2xl bg-[#0c1c14] border border-emerald-900/60 space-y-2">
                <div className="flex items-center space-x-2 text-emerald-400 font-bold text-xs">
                  <Smartphone className="w-4 h-4" />
                  <span>Navigation Indépendante</span>
                </div>
                <p className="text-xs text-slate-300">
                  Les utilisateurs distants effectuent leurs propres calculs agronomiques sans modifier votre affichage.
                </p>
              </div>

              <div className="p-4 rounded-2xl bg-[#0c1c14] border border-emerald-900/60 space-y-2">
                <div className="flex items-center space-x-2 text-teal-400 font-bold text-xs">
                  <ShieldCheck className="w-4 h-4" />
                  <span>Connexion Sécurisée HTTPS</span>
                </div>
                <p className="text-xs text-slate-300">
                  Les tunnels publics fournissent un certificat SSL gratuit compatible avec tous les smartphones.
                </p>
              </div>
            </div>

            {/* Ngrok / AuthToken Control Box */}
            <div className="p-5 rounded-2xl bg-[#06140c] border border-emerald-800/50 space-y-4">
              <h4 className="text-xs font-extrabold uppercase text-emerald-400 tracking-wider">
                1. Configurer un AuthToken Ngrok (Gratuit)
              </h4>
              
              <div className="space-y-2">
                <div className="flex items-center space-x-2 text-xs text-slate-300">
                  <Key className="w-4 h-4 text-emerald-400" />
                  <span>Saisir votre jeton Ngrok Authtoken (obtenu gratuitement sur ngrok.com):</span>
                </div>
                <input
                  type="password"
                  placeholder="ex: 2aX8yZ... (Coller votre AuthToken Ngrok ici)"
                  value={authToken}
                  onChange={(e) => setAuthToken(e.target.value)}
                  className="w-full px-3.5 py-2 rounded-xl bg-[#0c1c14] border border-emerald-900 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-emerald-500 font-mono"
                />
              </div>

              <div className="flex flex-col sm:flex-row items-center gap-3 pt-2">
                <button
                  onClick={handleStartNgrok}
                  disabled={loading}
                  className="w-full sm:w-auto px-5 py-2.5 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-500 hover:to-teal-500 text-white font-bold text-xs transition-all shadow-md flex items-center justify-center space-x-2 disabled:opacity-50"
                >
                  {loading ? (
                    <RefreshCw className="w-4 h-4 animate-spin text-white" />
                  ) : (
                    <Play className="w-4 h-4 fill-white" />
                  )}
                  <span>Activer le Tunnel Ngrok</span>
                </button>

                <button
                  onClick={fetchTunnelStatus}
                  className="w-full sm:w-auto px-4 py-2.5 rounded-xl bg-emerald-950 border border-emerald-800 text-emerald-300 font-bold text-xs hover:bg-emerald-900 transition-all flex items-center justify-center space-x-1.5"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  <span>Rafraîchir Statut</span>
                </button>
              </div>

              {authNeeded && (
                <div className="p-3 rounded-xl bg-amber-950/60 border border-amber-800/80 flex items-start space-x-2 text-xs text-amber-300">
                  <AlertCircle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
                  <div>
                    <strong className="block">AuthToken Ngrok Requis :</strong>
                    Ngrok nécessite un compte gratuit. Vous pouvez vous inscrire sur <a href="https://dashboard.ngrok.com/signup" target="_blank" rel="noreferrer" className="underline font-bold text-amber-200">dashboard.ngrok.com</a> pour récupérer votre AuthToken, ou utiliser le mode Localtunnel ci-dessous !
                  </div>
                </div>
              )}

              {/* Option 2: Localtunnel & Custom URL */}
              <div className="border-t border-emerald-900/60 pt-4 space-y-2">
                <h4 className="text-xs font-extrabold uppercase text-teal-400 tracking-wider">
                  2. Ou Saisir une URL Réseau / Localtunnel Manuellement
                </h4>
                <input
                  type="text"
                  placeholder="ex: https://maliagri.loca.lt ou http://192.168.1.50:5173"
                  value={customUrl}
                  onChange={(e) => setCustomUrl(e.target.value)}
                  className="w-full px-3.5 py-2 rounded-xl bg-[#0c1c14] border border-emerald-900 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-emerald-500 font-mono"
                />
              </div>

            </div>

            {/* Quick Launch Instruction */}
            <div className="p-4 rounded-2xl bg-emerald-950/40 border border-emerald-800/40 flex items-start space-x-3 text-xs text-emerald-200">
              <Info className="w-5 h-5 text-emerald-400 shrink-0 mt-0.5" />
              <div>
                <span className="font-bold block text-emerald-300">Astuce de Lancement Automatique :</span>
                Exécutez <code className="bg-slate-900 px-2 py-0.5 rounded text-emerald-300 font-mono">python3 start_ngrok.py</code>. Si Ngrok ne dispose pas d'AuthToken, le script bascule automatiquement sur <strong>Localtunnel (0 inscription nécessaire)</strong> pour vous fournir une adresse publique valide immédiatement !
              </div>
            </div>

          </div>

        </div>
      )}

      {/* SECTION 2: MODE D'EMPLOI DE LA PLATEFORME */}
      {activeDocSection === 'guide' && (
        <div className="space-y-6">
          <div className="glass-panel rounded-3xl p-6 sm:p-8 border border-emerald-800/40 space-y-6">
            
            <div className="border-b border-emerald-900/60 pb-4">
              <h3 className="text-2xl font-black text-white flex items-center space-x-3">
                <BookOpen className="w-6 h-6 text-emerald-400" />
                <span>Guide et Fonctionnalités de MaliAgri AI</span>
              </h3>
              <p className="text-xs text-slate-300 mt-1">
                Description détaillée de chaque module décisionnel et agronomique disponible dans l'application.
              </p>
            </div>

            {/* Modules Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              
              {/* Module 1 */}
              <div className="p-6 rounded-3xl bg-[#0c1c14] border border-emerald-900/60 space-y-3 hover:border-emerald-700/60 transition-all">
                <div className="flex items-center space-x-3">
                  <div className="p-2.5 rounded-2xl bg-emerald-950 border border-emerald-800 text-emerald-400">
                    <Sprout className="w-5 h-5" />
                  </div>
                  <div>
                    <h4 className="font-bold text-white text-base">1. Recommandation IA des Cultures</h4>
                    <span className="text-[10px] text-emerald-400 font-semibold">Machine Learning (Scikit-Learn)</span>
                  </div>
                </div>
                <p className="text-xs text-slate-300 leading-relaxed">
                  Sélectionnez la **région malienne**, le **type de sol**, la **superficie (ha)**, le **budget (FCFA)** et la **saison**. L'algorithme calcule le classement optimal des cultures (Maïs, Coton, Riz, Sorgho, Niébé, Arachide, Sésame), estime le rendement global (t) et le **bénéfice net en FCFA**.
                </p>
              </div>

              {/* Module 2 */}
              <div className="p-6 rounded-3xl bg-[#0c1c14] border border-emerald-900/60 space-y-3 hover:border-emerald-700/60 transition-all">
                <div className="flex items-center space-x-3">
                  <div className="p-2.5 rounded-2xl bg-emerald-950 border border-emerald-800 text-teal-400">
                    <Map className="w-5 h-5" />
                  </div>
                  <div>
                    <h4 className="font-bold text-white text-base">2. Carte Agrométéorologique du Mali</h4>
                    <span className="text-[10px] text-teal-400 font-semibold">Zonage par Région</span>
                  </div>
                </div>
                <p className="text-xs text-slate-300 leading-relaxed">
                  Explorez les 10 régions du Mali (Sikasso, Ségou, Koulikoro, Kayes, Mopti, Tombouctou, Gao, Kidal, Bamako, Ménaka). Visualisez la pluviosité moyenne, les types de sols dominants et les opportunités agricoles locales.
                </p>
              </div>

              {/* Module 3 */}
              <div className="p-6 rounded-3xl bg-[#0c1c14] border border-emerald-900/60 space-y-3 hover:border-emerald-700/60 transition-all">
                <div className="flex items-center space-x-3">
                  <div className="p-2.5 rounded-2xl bg-emerald-950 border border-emerald-800 text-amber-400">
                    <Box className="w-5 h-5" />
                  </div>
                  <div>
                    <h4 className="font-bold text-white text-base">3. Visualisation 3D de la Ferme</h4>
                    <span className="text-[10px] text-amber-400 font-semibold">Three.js & Canvas Interactif</span>
                  </div>
                </div>
                <p className="text-xs text-slate-300 leading-relaxed">
                  Simulez votre parcelle agricole en 3D ! Modifiez l'éclairage (Soleil/Pluie/Nuit), visualisez la croissance animée des plants de maïs et de coton et contrôlez le système d'irrigation par aspersion.
                </p>
              </div>

              {/* Module 4 */}
              <div className="p-6 rounded-3xl bg-[#0c1c14] border border-emerald-900/60 space-y-3 hover:border-emerald-700/60 transition-all">
                <div className="flex items-center space-x-3">
                  <div className="p-2.5 rounded-2xl bg-emerald-950 border border-emerald-800 text-rose-400">
                    <Activity className="w-5 h-5" />
                  </div>
                  <div>
                    <h4 className="font-bold text-white text-base">4. Détection des Maladies de Plantes</h4>
                    <span className="text-[10px] text-rose-400 font-semibold">Analyse de Vision & Traitements</span>
                  </div>
                </div>
                <p className="text-xs text-slate-300 leading-relaxed">
                  Chargez une photo de feuille atteinte (Chenille légionnaire, Mildiou, Rouille, Virose du riz). Obtenez un diagnostic instantané et des conseils précis sur le **traitement biologique** (Huile de Neem, purin) et chimique raisonné.
                </p>
              </div>

              {/* Module 5 */}
              <div className="p-6 rounded-3xl bg-[#0c1c14] border border-emerald-900/60 space-y-3 hover:border-emerald-700/60 transition-all md:col-span-2">
                <div className="flex items-center space-x-3">
                  <div className="p-2.5 rounded-2xl bg-emerald-950 border border-emerald-800 text-sky-400">
                    <CloudSun className="w-5 h-5" />
                  </div>
                  <div>
                    <h4 className="font-bold text-white text-base">5. Météo Agronomique & Fenêtre de Semis</h4>
                    <span className="text-[10px] text-sky-400 font-semibold">Prévisions 7 Jours & Humidité</span>
                  </div>
                </div>
                <p className="text-xs text-slate-300 leading-relaxed">
                  Consultez les conditions météorologiques en direct par région : températures max/min, humidité de l'air et du sol, précipitations et indice de la fenêtre idéale de semis.
                </p>
              </div>

            </div>

          </div>
        </div>
      )}

      {/* SECTION 3: TECH & ARCHITECTURE */}
      {activeDocSection === 'tech' && (
        <div className="glass-panel rounded-3xl p-6 sm:p-8 border border-emerald-800/40 space-y-6">
          <div className="border-b border-emerald-900/60 pb-4">
            <h3 className="text-xl font-bold text-white flex items-center space-x-2">
              <Terminal className="w-5 h-5 text-emerald-400" />
              <span>Architecture Technique & Instructions de Lancement</span>
            </h3>
            <p className="text-xs text-slate-400 mt-1">
              Spécifications de la pile logicielle et commandes d'exécution.
            </p>
          </div>

          <div className="space-y-4">
            <div className="p-4 rounded-2xl bg-[#06140c] border border-emerald-800/50 space-y-2">
              <div className="text-xs font-bold text-emerald-400 flex items-center space-x-2">
                <Cpu className="w-4 h-4" />
                <span>Pile Technologique Légère</span>
              </div>
              <ul className="text-xs text-slate-300 space-y-1 font-mono list-disc list-inside">
                <li><strong className="text-white">Backend:</strong> Python 3.12, FastAPI, Scikit-Learn, PyNgrok, QRCode</li>
                <li><strong className="text-white">Frontend:</strong> React 18, Vite, Three.js (@react-three/fiber), Tailwind CSS, QRCode.react</li>
                <li><strong className="text-white">Réseau:</strong> Tunneling Ngrok & Localtunnel automatique (Port 5173) avec génération QR Code</li>
              </ul>
            </div>

            <div className="p-4 rounded-2xl bg-[#0c1c14] border border-emerald-900/60 space-y-2">
              <span className="text-xs font-bold text-teal-300">Commandes de Démarrage Rapide :</span>
              <div className="bg-[#060c08] p-4 rounded-xl border border-emerald-900 font-mono text-xs text-emerald-300 space-y-2 overflow-x-auto">
                <div># Option 1 : Lancement Tout-en-Un (Prise en charge automatique Ngrok + Localtunnel + QR Code)</div>
                <div className="text-white font-bold">python3 start_ngrok.py</div>
                <div className="pt-2"># Option 2 : Ajouter votre token Ngrok gratuit avant lancement (Facultatif)</div>
                <div className="text-slate-300">export NGROK_AUTHTOKEN="votre_token_ici" && python3 start_ngrok.py</div>
              </div>
            </div>
          </div>
        </div>
      )}

    </div>
  );
}
