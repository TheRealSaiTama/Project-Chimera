import os
from flask import Flask, request, jsonify
from email_validator import validate_email, EmailNotValidError

app = Flask(__name__)

# Configuration from environment variables
DEBUG = os.getenv("DEBUG", "false").lower() == "true"
ALLOWED_DOMAINS = os.getenv("ALLOWED_DOMAINS", "")
if ALLOWED_DOMAINS:
    ALLOWED_DOMAINS = {domain.strip().lower() for domain in ALLOWED_DOMAINS.split(",")}
else:
    ALLOWED_DOMAINS = set()

app.config["DEBUG"] = DEBUG


def is_domain_allowed(domain: str) -> bool:
    """Check if the domain is in the allowed list (if any)."""
    if not ALLOWED_DOMAINS:
        return True
    return domain.lower() in ALLOWED_DOMAINS


@app.route("/validate", methods=["POST"])
def validate():
    """
    Expects JSON payload:
    {
        "email": "user@example.com"
    }

    Returns JSON:
    {
        "email": "user@example.com",
        "is_valid": true,
        "reason": null
    }
    """
    data = request.get_json(silent=True)
    if not data or "email" not in data:
        return jsonify(
            {
                "error": "Invalid request payload. 'email' field is required."
            }
        ), 400

    email = data["email"]
    try:
        result = validate_email(email, check_deliverability=False)
        normalized_email = result.email
        domain = result.domain

        if not is_domain_allowed(domain):
            return (
                jsonify(
                    {
                        "email": normalized_email,
                        "is_valid": False,
                        "reason": f"Domain '{domain}' is not allowed.",
                    }
                ),
                200,
            )

        return (
            jsonify(
                {
                    "email": normalized_email,
                    "is_valid": True,
                    "reason": None,
                }
            ),
            200,
        )
    except EmailNotValidError as e:
        return (
            jsonify(
                {
                    "email": email,
                    "is_valid": False,
                    "reason": str(e),
                }
            ),
            200,
        )


@app.route("/healthz", methods=["GET"])
def health_check():
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8080"))
    app.run(host=host, port=port)