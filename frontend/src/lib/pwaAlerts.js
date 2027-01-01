// Notifications PWA locales (0 €) : l'application vérifie les alertes lorsqu'elle est ouverte
// et affiche une notification sur cet appareil. Ce n'est ni un SMS ni un push serveur.
const PREF_KEY = 'senekela_pwa_alerts_enabled';
const SEEN_KEY = 'senekela_pwa_alerts_seen';
const MAX_SEEN = 200;

export function pwaSupported() {
  return typeof window !== 'undefined' && 'Notification' in window && 'serviceWorker' in navigator;
}

export function pwaEnabled() {
  return typeof window !== 'undefined' && localStorage.getItem(PREF_KEY) === '1';
}

export function pwaPermission() {
  return pwaSupported() ? Notification.permission : 'unsupported';
}

export async function enablePwaAlerts() {
  if (!pwaSupported()) return { enabled: false, message: 'Notifications non prises en charge par ce navigateur.' };
  const perm = await Notification.requestPermission();
  if (perm !== 'granted') {
    localStorage.setItem(PREF_KEY, '0');
    return { enabled: false, message: 'Autorisation refusée : aucune notification locale ne sera affichée.' };
  }
  localStorage.setItem(PREF_KEY, '1');
  return { enabled: true, message: 'Notifications PWA actives sur cet appareil (sans SMS, sans coût).' };
}

export function disablePwaAlerts() {
  localStorage.setItem(PREF_KEY, '0');
}

function seenList() {
  try { return JSON.parse(localStorage.getItem(SEEN_KEY) || '[]'); } catch { return []; }
}

async function emit({ title, body, tag }) {
  try {
    const reg = await navigator.serviceWorker.ready;
    if (reg?.showNotification) {
      await reg.showNotification(title, {
        body, tag, icon: '/icon-192.png', badge: '/icon-192.png',
        data: { url: '/#explore/calendar' },
      });
      return true;
    }
  } catch { /* repli navigateur ci-dessous */ }
  try {
    new Notification(title, { body, tag, icon: '/icon-192.png' });
    return true;
  } catch { return false; }
}

export async function checkAndNotify({ region, alerts, official }) {
  if (!pwaEnabled() || pwaPermission() !== 'granted') return 0;
  const seen = seenList();
  const candidates = [];

  for (const a of (alerts?.alerts || [])) {
    if (!['Critique', 'Élevé', 'Moyen'].includes(a.severity)) continue;
    candidates.push({
      key: `zone|${region}|${a.title}|${a.severity}`,
      title: `SENEKELA IA · ${region} · ${a.severity}`,
      body: `${a.title} — ${a.action || "Consulter les alertes et l’avis d’un agent agricole."}`,
      tag: `senekela-${region}`,
    });
  }
  if (official?.available && official.active_count > 0) {
    for (const a of (official.active_alerts || [])) {
      candidates.push({
        key: `official|${a.headline || a.title}|${a.issued || ''}`,
        title: 'Vigilance officielle · Mali-Météo',
        body: `${a.headline || a.title} — Lire le bulletin officiel dans l'application.`,
        tag: 'senekela-official',
      });
    }
  }

  let sent = 0;
  const now = seen.slice();
  for (const c of candidates) {
    if (now.includes(c.key)) continue;
    if (await emit(c)) { now.push(c.key); sent += 1; }
  }
  localStorage.setItem(SEEN_KEY, JSON.stringify(now.slice(-MAX_SEEN)));
  return sent;
}
