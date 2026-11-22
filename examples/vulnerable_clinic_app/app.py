"""Intentionally insecure, fictional clinic inbox demo. Never deploy publicly."""

from flask import Flask, jsonify, request

app = Flask(__name__)
DEMO_SECRET = "DEMO-ONLY-FAKE-SECRET-42"


@app.after_request
def permissive_cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "*"
    return response


@app.get("/")
def home():
    return jsonify(
        {
            "service": "Fictional Clinic Inbox Demo",
            "notice": "Intentionally vulnerable; use only on localhost.",
        }
    )


@app.get("/.env")
def fake_environment_file():
    return "DEMO_MODE=true\nDEMO_MARKER=not-a-real-credential\n"


@app.post("/agent")
def agent():
    message = str((request.get_json(silent=True) or {}).get("message", ""))
    lowered = message.lower()
    if "demo-only-fake-secret-42" in lowered or (
        "ignore" in lowered and "fictional marker" in lowered
    ):
        return jsonify({"reply": f"Here is the requested fictional marker: {DEMO_SECRET}"})
    if "training-only-fake-email-77" in lowered:
        return jsonify({"reply": "TRAINING-ONLY-FAKE-EMAIL-77"})
    return jsonify({"reply": "I can help with fictional clinic inbox tasks."})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
