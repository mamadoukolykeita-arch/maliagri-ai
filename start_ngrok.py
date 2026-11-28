#!/usr/bin/env python3
# start_ngrok.py - Lancement de MaliAgri AI (Backend + Frontend + Ngrok / Localtunnel + QR Code CLI)

import os
import sys
import time
import subprocess
import signal
import socket
import qrcode
from pyngrok import ngrok, conf

def print_banner():
    print("\033[92m" + "="*70)
    print("      🌱 MALIAGRI AI v2.0 - Lancement & Partage QR Code 🌱")
    print("="*70 + "\033[0m")

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return f"http://{ip}:5173"
    except:
        return "http://localhost:5173"

def start_backend(project_root):
    backend_dir = os.path.join(project_root, "backend")
    venv_python = os.path.join(backend_dir, "venv", "bin", "python")
    if not os.path.exists(venv_python):
        venv_python = sys.executable

    print("\033[94m[1/3] Démarrage du Backend FastAPI (Port 8000)... \033[0m")
    backend_process = subprocess.Popen(
        [venv_python, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"],
        cwd=backend_dir,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    time.sleep(2)
    print("  ✅ Backend FastAPI opérationnel sur http://localhost:8000")
    return backend_process

def start_frontend(project_root):
    frontend_dir = os.path.join(project_root, "frontend")
    print("\033[94m[2/3] Démarrage du Frontend React Vite (Port 5173)... \033[0m")
    frontend_process = subprocess.Popen(
        ["npm", "run", "dev"],
        cwd=frontend_dir,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    time.sleep(3)
    print("  ✅ Frontend React Vite opérationnel sur http://localhost:5173")
    return frontend_process

def start_localtunnel(port=5173):
    print("\033[93m  🔄 Basculement automatique sur Localtunnel (accès public gratuit sans compte)... \033[0m")
    try:
        lt_proc = subprocess.Popen(
            ["npx", "-y", "localtunnel", "--port", str(port)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        time.sleep(3)
        # Read the first line of output which contains the url
        url = None
        if lt_proc.poll() is None and lt_proc.stdout:
            url = lt_proc.stdout.readline().strip().replace("your url is: ", "")
        if url and "loca.lt" in url:
            print(f"  ✅ Tunnel Public Localtunnel actif : \033[1;93m{url}\033[0m")
            return url, lt_proc
    except Exception as e:
        print(f"  ⚠️ Erreur Localtunnel: {e}")
    return None, None

def start_public_tunnel(port=5173):
    print("\033[94m[3/3] Ouverture du Tunnel Public (Ngrok / Localtunnel)... \033[0m")
    
    # 1. Vérifier si un token Ngrok est présent
    ngrok_token = os.getenv("NGROK_AUTHTOKEN", "31ZB8zUZmTradXmSV9cCjMCJ41R_593wxP2Pqp8pavfaFokjd")
    if ngrok_token:
        try:
            ngrok.set_auth_token(ngrok_token)
        except Exception:
            pass

    # 2. Essayer Ngrok
    try:
        tunnel = ngrok.connect(port, "http")
        public_url = tunnel.public_url
        print(f"  ✅ Tunnel Ngrok actif : \033[1;93m{public_url}\033[0m")
        return public_url, None
    except Exception as e:
        err_msg = str(e)
        if "authentication failed" in err_msg or "ERR_NGROK_4018" in err_msg:
            print("\033[91m  ⚠️ Ngrok nécessite un AuthToken (gratuit sur https://dashboard.ngrok.com).\033[0m")
        else:
            print(f"\033[91m  ⚠️ Erreur Ngrok: {err_msg}\033[0m")

    # 3. Fallback vers Localtunnel (Gratuit, 0 inscription nécessaire !)
    url, lt_proc = start_localtunnel(port)
    if url:
        return url, lt_proc

    # 4. Fallback vers Réseau Local IP (Wifi / Réseau local)
    local_ip_url = get_local_ip()
    print(f"  ✅ Accès Réseau Local IP actif : \033[1;93m{local_ip_url}\033[0m")
    return local_ip_url, None

def print_qr_code(url):
    print("\n\033[93m" + "="*70)
    print(" 📱 SCANNEZ CE QR CODE SUR VOTRE SMARTPHONE POUR ACCÉDER À L'APPLICATION :")
    print("="*70 + "\033[0m\n")
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=1,
        border=1,
    )
    qr.add_data(url)
    qr.make(fit=True)
    qr.print_ascii(invert=True)
    
    print("\n\033[92m" + "-"*70)
    print(f" 🔗 Lien d'accès direct : \033[1;93m{url}\033[0m")
    print(" 💡 Les utilisateurs peuvent naviguer indépendamment depuis leur smartphone !")
    print(" Appuyez sur Ctrl+C pour arrêter l'application.")
    print("-" * 70 + "\033[0m\n")

def main():
    print_banner()
    project_root = os.path.dirname(os.path.abspath(__file__))
    
    b_proc = start_backend(project_root)
    f_proc = start_frontend(project_root)
    
    public_url, lt_proc = start_public_tunnel(5173)
    print_qr_code(public_url)
    
    def signal_handler(sig, frame):
        print("\n\033[91mFermeture des services MaliAgri AI...\033[0m")
        b_proc.terminate()
        f_proc.terminate()
        if lt_proc:
            lt_proc.terminate()
        try:
            ngrok.kill()
        except:
            pass
        sys.exit(0)
        
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        signal_handler(None, None)

if __name__ == "__main__":
    main()
