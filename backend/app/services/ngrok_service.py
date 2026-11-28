# backend/app/services/ngrok_service.py
import os
import logging
import socket
from pyngrok import ngrok, conf
import qrcode
import io
import base64

logger = logging.getLogger("maliagri.ngrok")

class NgrokService:
    def __init__(self):
        self.active_url = None

    def get_local_ip_url(self, port: int = 5173):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return f"http://{ip}:{port}"
        except Exception:
            return f"http://localhost:{port}"

    def get_active_tunnel(self):
        """Retourne l'URL du tunnel actif s'il existe."""
        try:
            tunnels = ngrok.get_tunnels()
            for t in tunnels:
                if t.public_url.startswith("https://") or t.public_url.startswith("http://"):
                    self.active_url = t.public_url
                    return self.active_url
        except Exception as e:
            logger.warning(f"Erreur lors de la récupération des tunnels: {e}")
        return self.active_url or self.get_local_ip_url()

    def start_tunnel(self, port: int = 5173, auth_token: str = None):
        """Démarre un tunnel Ngrok avec un jeton optionnel."""
        token = auth_token or os.getenv("NGROK_AUTHTOKEN")
        if token:
            conf.get_default().auth_token = token
            try:
                ngrok.set_auth_token(token)
            except Exception:
                pass

        # Vérifier si un tunnel existe déjà
        tunnels = ngrok.get_tunnels()
        if tunnels:
            self.active_url = tunnels[0].public_url
            return {"url": self.active_url, "status": "existing"}

        try:
            tunnel = ngrok.connect(port, "http")
            self.active_url = tunnel.public_url
            logger.info(f"Tunnel Ngrok démarré sur {self.active_url}")
            return {"url": self.active_url, "status": "started"}
        except Exception as e:
            logger.error(f"Erreur démarrage Ngrok: {e}")
            fallback_url = self.get_local_ip_url(port)
            self.active_url = fallback_url
            return {
                "url": fallback_url, 
                "status": "local_fallback", 
                "error": str(e),
                "auth_required": "ERR_NGROK_4018" in str(e) or "authentication failed" in str(e)
            }

    def generate_qr_base64(self, url: str):
        """Génère un QR Code en image PNG base64."""
        if not url:
            return None
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=8,
            border=2,
        )
        qr.add_data(url)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        
        buffered = io.BytesIO()
        img.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        return f"data:image/png;base64,{img_str}"

ngrok_service = NgrokService()
