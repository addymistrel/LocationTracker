"""
Local Tunnel Server
Starts a local Flask server and exposes it globally via ngrok tunnel.
Requirements: pip install flask pyngrok
"""

from flask import Flask, jsonify, request
from pyngrok import ngrok, conf
import threading
import signal
import sys
import logging

# ── Configuration ─────────────────────────────────────────────────────────────
PORT = 5000
NGROK_AUTH_TOKEN = "3GGDu31XmAPoegPdaOqODte8iI0_2mSUGZC3ahqrkkXHqoN81"   # Paste your token from https://dashboard.ngrok.com/

# ── Flask App ─────────────────────────────────────────────────────────────────
app = Flask(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)s  %(message)s")
log = logging.getLogger(__name__)


@app.route("/")
def index():
    return jsonify({
        "status": "ok",
        "message": "Server is running!",
        "remote_addr": request.remote_addr,
    })


@app.route("/ping")
def ping():
    return jsonify({"pong": True})


# ── Add your own routes below ──────────────────────────────────────────────────


# ── Tunnel helpers ─────────────────────────────────────────────────────────────
def start_ngrok_tunnel(port: int) -> str:
    """Open an ngrok HTTPS tunnel and return the public URL."""
    if NGROK_AUTH_TOKEN:
        conf.get_default().auth_token = NGROK_AUTH_TOKEN

    tunnel = ngrok.connect(port, "http")
    public_url: str = tunnel.public_url

    # Prefer HTTPS
    if public_url.startswith("http://"):
        public_url = public_url.replace("http://", "https://", 1)

    return public_url


def shutdown_handler(sig, frame):
    log.info("Shutting down … disconnecting ngrok tunnels.")
    ngrok.disconnect_all()
    ngrok.kill()
    sys.exit(0)


# ── Entry point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    signal.signal(signal.SIGINT, shutdown_handler)
    signal.signal(signal.SIGTERM, shutdown_handler)

    # Start tunnel BEFORE Flask (so the URL is printed first)
    log.info("Opening ngrok tunnel …")
    try:
        public_url = start_ngrok_tunnel(PORT)
        print("\n" + "=" * 55)
        print(f"  🌐  Public URL  : {public_url}")
        print(f"  🏠  Local URL   : http://127.0.0.1:{PORT}")
        print("=" * 55 + "\n")
    except Exception as e:
        log.error(f"Could not start ngrok tunnel: {e}")
        log.warning("Running in LOCAL-ONLY mode.")

    # Run Flask (use_reloader=False is required when ngrok is already running)
    app.run(host="0.0.0.0", port=PORT, debug=False, use_reloader=False)
