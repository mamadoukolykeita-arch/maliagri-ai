// Cache local pour le mode hors ligne : référentiel et derniers résultats consultés.
const REF_KEY = 'senekela_reference_v31';
const LAST_KEY = 'senekela_last_results_v31';

export function saveReference(data) {
  try { localStorage.setItem(REF_KEY, JSON.stringify({ saved_at: new Date().toISOString(), data })); } catch {}
}

export function loadReference() {
  try {
    const raw = localStorage.getItem(REF_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch { return null; }
}

export function saveResult(tab, data) {
  try {
    const all = loadResults();
    all[tab] = data;
    localStorage.setItem(LAST_KEY, JSON.stringify(all));
  } catch {}
}

export function loadResults() {
  try { return JSON.parse(localStorage.getItem(LAST_KEY) || '{}'); } catch { return {}; }
}
