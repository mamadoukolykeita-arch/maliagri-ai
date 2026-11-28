#!/usr/bin/env bash
# MaliAgri AI : lance backend + frontend + tunnel public et affiche le lien.
# Usage : ./partager.sh
set -euo pipefail
cd "$(dirname "$0")"

# 1. Backend FastAPI (port 8000)
if ! curl -sf http://localhost:8000/health >/dev/null 2>&1; then
  echo "=== Lancement du backend FastAPI (8000) ==="
  (cd backend && nohup venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > /tmp/maliagri_backend.log 2>&1 &)
fi

# 2. Frontend React Vite (port 5173)
if ! curl -sf http://localhost:5173/ >/dev/null 2>&1; then
  echo "=== Lancement du frontend React (5173) ==="
  (cd frontend && nohup npm run dev -- --host 0.0.0.0 > /tmp/maliagri_frontend.log 2>&1 &)
fi

# 3. Tunnel public cloudflared vers le frontend
if ! pgrep -f "cloudflared tunnel.*localhost:5173" >/dev/null 2>&1; then
  echo "=== Lancement du tunnel public ==="
  : > /tmp/maliagri_tunnel.log
  nohup /opt/homebrew/bin/cloudflared tunnel --protocol http2 --url http://localhost:5173 > /tmp/maliagri_tunnel.log 2>&1 &
fi

# 4. Attendre l'URL publique (max 40 s)
URL=""
for i in $(seq 1 40); do
  URL=$(grep -Eo 'https://[a-zA-Z0-9.-]+\.trycloudflare\.com' /tmp/maliagri_tunnel.log 2>/dev/null | tail -1 || true)
  [ -n "$URL" ] && break
  sleep 1
done

echo ""
echo "============================================================"
if [ -n "$URL" ]; then
  echo "LIEN PUBLIC MALIAGRI AI A ENVOYER :"
  echo "$URL"
  echo ""
  echo "QR CODE (image PNG à scanner depuis le téléphone) :"
  backend/venv/bin/python -c 'import qrcode,sys; q=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H,box_size=12,border=4); q.add_data(sys.argv[1]); q.make(fit=True); q.make_image(fill_color="#09150E",back_color="white").save("QR_CODE_MALIAGRI.png")' "$URL" || true
  echo "Fichier : QR_CODE_MALIAGRI.png"
else
  echo "URL pas encore disponible. Regarde : tail -20 /tmp/maliagri_tunnel.log"
fi
echo "Garde ce Mac allumé pendant les tests."
echo "============================================================"
