#!/usr/bin/env bash
# Affiche le lien permanent (Render) et les liens locaux, et régénère le QR code.
# Le lien permanent fonctionne même si ce Mac est éteint.
set -euo pipefail
cd "$(dirname "$0")"

URL="https://senekela-ia.onrender.com"

# Lancement local uniquement pour les tests sur ce Mac.
if ! curl -sf http://localhost:8000/health >/dev/null 2>&1; then
  echo "=== Lancement du backend local (8000) ==="
  (cd backend && nohup venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > /tmp/senekela_backend.log 2>&1 &)
fi
if ! curl -sf http://localhost:5173/ >/dev/null 2>&1; then
  echo "=== Lancement du frontend local (5173) ==="
  (cd frontend && nohup npm run dev -- --host 0.0.0.0 > /tmp/senekela_frontend.log 2>&1 &)
fi

echo ""
echo "============================================================"
echo "LIEN PERMANENT A ENVOYER A TES AMIS :"
echo "$URL"
echo ""
echo "Mac (local) :             http://localhost:8000 (interface + API)"
echo "Téléphone même Wi-Fi :    http://192.168.1.24:8000"
echo "API documentation :       http://localhost:8000/docs"
echo ""
backend/venv/bin/python -c 'import qrcode,sys; q=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H,box_size=12,border=4); q.add_data(sys.argv[1]); q.make(fit=True); q.make_image(fill_color="#0e3b2c",back_color="white").save("QR_CODE_SENEKELA.png")' "$URL"
echo "QR CODE : QR_CODE_SENEKELA.png (pointe vers le lien officiel SENEKELA IA)"
echo "Installer sur téléphone : Safari/Chrome → Ajouter à l'écran d'accueil"
echo "============================================================"
