import React, { useEffect, useRef, useState } from 'react';
import { Mic, MicOff, Send, Volume2, VolumeX, BookOpen, MessageCircle, ExternalLink, WifiOff } from 'lucide-react';
import { ConfidencePill, AgentReferral, SourceBlock } from './SourceBadge';

const QUICK = [
  'Quand semer le maïs à Sikasso ?',
  'Quel est le prix du riz à Ségou ?',
  "Comment irriguer l'oignon en saison sèche ?",
  'Quels pesticides contre la chenille légionnaire ?',
];

export default function VoiceAssistant() {
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState(null);
  const [docs, setDocs] = useState([]);
  const [showDocs, setShowDocs] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [listening, setListening] = useState(false);
  const [speak, setSpeak] = useState(true);
  const [speechSupported, setSpeechSupported] = useState(false);
  const [offline, setOffline] = useState(!navigator.onLine);
  const recognitionRef = useRef(null);

  useEffect(() => {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    setSpeechSupported(Boolean(SR));
    if (SR) {
      const rec = new SR();
      rec.lang = 'fr-FR';
      rec.interimResults = false;
      rec.maxAlternatives = 1;
      rec.onresult = (event) => {
        const text = event.results?.[0]?.[0]?.transcript || '';
        if (text) { setQuestion(text); ask(text); }
      };
      rec.onerror = () => setError("La reconnaissance vocale n'a pas pu capturer votre question. Vous pouvez la saisir au clavier.");
      rec.onend = () => setListening(false);
      recognitionRef.current = rec;
    }
    fetch('/api/assistant/documents').then(r => r.ok ? r.json() : []).then(setDocs).catch(() => {});
    const on = () => setOffline(false), off = () => setOffline(true);
    window.addEventListener('online', on); window.addEventListener('offline', off);
    return () => { window.removeEventListener('online', on); window.removeEventListener('offline', off); recognitionRef.current?.abort(); };
  }, []);

  const tell = (text) => {
    if (!speak || !('speechSynthesis' in window)) return;
    try {
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(text.slice(0, 700));
      u.lang = 'fr-FR'; u.rate = 1.0;
      window.speechSynthesis.speak(u);
    } catch {}
  };

  const ask = async (q) => {
    const text = (q || '').trim();
    if (text.length < 3) return;
    setLoading(true); setError('');
    try {
      const r = await fetch('/api/assistant/ask', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question: text }),
      });
      const d = await r.json();
      if (!r.ok) throw new Error(d.detail || 'Erreur de l’assistant');
      setAnswer(d);
      tell(d.answer);
    } catch (err) { setError(offline ? 'Mode hors ligne : l’assistant documentaire nécessite une connexion.' : err.message); }
    finally { setLoading(false); }
  };

  const toggleMic = () => {
    if (!recognitionRef.current) { setError('Reconnaissance vocale non disponible dans ce navigateur (utilisez Chrome/Edge ou saisissez la question).'); return; }
    if (listening) { recognitionRef.current.stop(); setListening(false); }
    else { setError(''); setListening(true); try { recognitionRef.current.start(); } catch { setListening(false); } }
  };

  return (
    <div className="space-y-6">
      <div className="card p-6">
        <p className="text-emerald-700 text-xs font-semibold uppercase tracking-wide mb-1">SENEKELA IA · Assistant vocal RAG</p>
        <h2 className="text-2xl font-bold text-[#10241a]">Posez votre question agricole</h2>
        <p className="text-sm text-[#63786a] mt-1 max-w-3xl">Parlez ou écrivez : l'assistant recherche dans les <span className="text-[#24382c]">documents vérifiés</span> du référentiel (calendriers, sols, irrigation, maladies, météo, prix) et cite ses sources avec un niveau de confiance. Aucune réponse inventée.</p>
      </div>

      {offline && <div className="rounded-lg p-3 text-xs bg-sky-50 border border-sky-300 text-sky-900 flex items-center gap-2"><WifiOff className="w-4 h-4" />Mode hors ligne : l'assistant RAG nécessite une connexion pour interroger les documents.</div>}

      <div className="card p-5">
        <form onSubmit={e => { e.preventDefault(); ask(question); }} className="space-y-3">
          <div className="flex gap-2">
            <input className="input flex-1" placeholder="Ex. Quand semer le riz à Ségou ?" value={question} onChange={e => setQuestion(e.target.value)} />
            <button type="button" onClick={toggleMic}
              className={`px-4 rounded-xl border flex items-center justify-center gap-2 text-sm font-semibold transition-colors ${listening ? 'bg-red-600 border-red-500 text-white animate-pulse' : 'bg-[#f6f9f6] border-emerald-300 text-emerald-800 hover:bg-emerald-50'}`}
              title={speechSupported ? 'Poser la question à la voix' : 'Reconnaissance vocale non supportée'}>
              {listening ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
            </button>
            <button type="submit" disabled={loading || question.trim().length < 3} className="btn-primary !w-auto px-5 inline-flex items-center gap-2"><Send className="w-4 h-4" />{loading ? '…' : 'Demander'}</button>
          </div>
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex flex-wrap gap-2">
              {QUICK.map(q => <button type="button" key={q} onClick={() => { setQuestion(q); ask(q); }} className="chip bg-[#f6f9f6] border-[#d9e5da]/60 text-[#3f5648] hover:border-emerald-500 hover:text-[#10241a] text-[11px]">{q}</button>)}
            </div>
            <button type="button" onClick={() => { setSpeak(s => !s); if (speak && 'speechSynthesis' in window) window.speechSynthesis.cancel(); }}
              className="chip bg-[#f6f9f6] border-[#d9e5da]/60 text-[#3f5648] hover:text-[#10241a] text-[11px]">
              {speak ? <Volume2 className="w-3.5 h-3.5 mr-1" /> : <VolumeX className="w-3.5 h-3.5 mr-1" />}
              Réponse vocale {speak ? 'activée' : 'désactivée'}
            </button>
          </div>
          {listening && <p className="text-xs text-emerald-800">🎙️ Écoute en cours… parlez en français.</p>}
          {error && <div className="text-xs text-red-300 bg-red-50 border border-red-300 rounded-lg p-2.5">{error}</div>}
        </form>
      </div>

      {answer && (
        <div className="card p-5 space-y-4">
          <div className="flex items-start justify-between gap-3 flex-wrap">
            <div>
              <p className="text-xs text-emerald-700 font-semibold mb-1 flex items-center gap-1.5"><MessageCircle className="w-3.5 h-3.5" />Question</p>
              <h3 className="text-lg font-bold text-[#10241a]">{answer.question}</h3>
            </div>
            <ConfidencePill confidence={answer.confidence} />
          </div>

          <div className="bg-[#f6f9f6] rounded-lg p-4 text-sm text-[#172b20] leading-relaxed whitespace-pre-line">{answer.answer}</div>

          <AgentReferral referral={answer.agent_referral} />

          <div>
            <div className="text-xs font-semibold text-emerald-800 mb-2 flex items-center gap-1.5"><BookOpen className="w-4 h-4" />Sources citées ({answer.sources?.length || 0})</div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
              {(answer.sources || []).map((s, i) => (
                <div key={`${s.document_id}-${i}`} className="bg-[#f6f9f6] rounded-lg p-3 text-xs space-y-1">
                  <div className="font-semibold text-[#172b20]">{s.title}</div>
                  <div className="text-[#63786a]">{s.source} · {s.date}</div>
                  <div className="flex items-center gap-2 flex-wrap">
                    <span className="chip bg-emerald-50/50 border-emerald-300 text-emerald-800 text-[10px]">Pertinence {s.relevance}%</span>
                    {s.url && <a href={s.url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 text-emerald-700 hover:underline text-[11px]"><ExternalLink className="w-3 h-3" />Document externe</a>}
                  </div>
                </div>
              ))}
            </div>
          </div>
          <p className="text-[11px] text-[#7b8e81]">{answer.method} · Confiance : {answer.confidence?.basis}. {answer.disclaimer}</p>
        </div>
      )}

      <div className="card p-5">
        <button onClick={() => setShowDocs(s => !s)} className="flex items-center justify-between w-full text-left">
          <span className="font-semibold text-[#10241a] flex items-center gap-2"><BookOpen className="w-4 h-4 text-emerald-700" />Documents vérifiés indexés ({docs.length})</span>
          <span className="text-xs text-emerald-700">{showDocs ? 'Masquer' : 'Afficher'}</span>
        </button>
        {showDocs && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2 mt-4">
            {docs.map(d => <div key={d.id} className="bg-[#f6f9f6] rounded-lg p-3 text-xs">
              <div className="font-semibold text-[#172b20]">{d.title}</div>
              <div className="text-[#63786a] mt-0.5">{d.category} · {d.source} · {d.date}</div>
            </div>)}
          </div>
        )}
        <div className="mt-3"><SourceBlock compact source={{ 'Corpus': `${docs.length} documents + fiches régions, calendriers, prix et maladies`, 'Méthode': 'Recherche documentaire pondérée (RAG déterministe)' }} /></div>
      </div>
    </div>
  );
}
