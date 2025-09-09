import os
import logging
from flask import Flask, request, jsonify

# Configuration from environment
HOST = os.getenv("NOTIFIER_HOST", "0.0.0.0")
PORT = int(os.getenv("NOTIFIER_PORT", "5000"))
LOG_LEVEL = os.getenv("NOTIFIER_LOG_LEVEL", "INFO").upper()
BACKEND_URL = os.getenv("NOTIFIER_BACKEND_URL", "")

# Setup logging
logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)
logger = logging.getLogger("notifier")

app = Flask(__name__)

@app.route("/healthz", methods=["GET"])
def health_check():
    """Simple health check endpoint."""
    return jsonify({"status": "ok"}), 200

@app.route("/notify", methods=["POST"])
def notify():
    """
    Accept a JSON payload with at least a 'message' field.
    Optionally a 'target' field can be provided.
    The notification is logged and, if BACKEND_URL is set,
    forwarded to the external service.
    """
    if not request.is_json:
        logger.warning("Received non-JSON request")
        return jsonify({"error": "JSON payload required"}), 400

    data = request.get_json()
    message = data.get("message")
    target = data.get("target", "default")

    if not message:
        logger.warning("Missing 'message' in payload")
        return jsonify({"error": "'message' field is required"}), 400

    logger.info(f"Notification for target '{target}': {message}")

    # Forward to external backend if configured
    if BACKEND_URL:
        try:
            import requests
            resp = requests.post(
                BACKEND_URL,
                json={"target": target, "message": message},
                timeout=5,
            )
            resp.raise_for_status()
            logger.debug(f"Forwarded notification to {BACKEND_URL}, response: {resp.status_code}")
        except Exception as exc:
            logger.error(f"Failed to forward notification: {exc}")
            return jsonify({"error": "Failed to forward notification"}), 502

    return jsonify({"status": "sent", "target": target}), 200

if __name__ == "__main__":
    app.run(host=HOST, port=PORT)