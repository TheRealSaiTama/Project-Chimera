from flask import Flask, request, jsonify
import re
import requests  # Added for notifying the notifier service

app = Flask(__name__)

# Simple email regex pattern
EMAIL_REGEX = re.compile(
    r"(^[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+"
    r"@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*$)"
)

def is_valid_email(email: str) -> bool:
    """Return True if email matches the EMAIL_REGEX pattern."""
    return bool(EMAIL_REGEX.fullmatch(email))

@app.route('/api/v1/validate_email', methods=['POST'])
def validate_email():
    if not request.is_json:
        return jsonify({"error": "Invalid content type, JSON expected"}), 400

    data = request.get_json(silent=True)
    if not data or 'email' not in data:
        return jsonify({"error": "Missing 'email' field"}), 400

    email = data['email']
    if not isinstance(email, str):
        return jsonify({"error": "'email' must be a string"}), 400

    valid = is_valid_email(email)

    # If the email is valid, notify the external notifier service
    if valid:
        try:
            notifier_url = "http://notifier:8000/api/v1/notify"
            payload = {"email": email, "message": "Email is valid."}
            # Fire‑and‑forget; ignore response content but log any exception
            requests.post(notifier_url, json=payload, timeout=5)
        except Exception as e:
            # In a real‑world scenario you would log this exception.
            # For now we silently ignore notifier failures to keep the API contract.
            pass

    return jsonify({"valid": valid}), 200

if __name__ == '__main__':
    # For production, use a proper WSGI server
    app.run(host='0.0.0.0', port=5000)
