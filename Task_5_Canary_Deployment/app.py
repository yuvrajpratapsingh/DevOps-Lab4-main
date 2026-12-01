import os
import time
from flask import Flask, jsonify, make_response

app = Flask(__name__)
version = os.environ.get("APP_VERSION", "unknown")
failed = False

@app.get("/")
def index():
    time.sleep(0.003 if version == "v1" else 0.005)
    status = 500 if failed and version == "v2" else 200
    response = make_response(jsonify(version=version, status="error" if status == 500 else "ok"), status)
    response.headers["X-App-Version"] = version
    return response

@app.get("/health")
def health():
    return jsonify(version=version, healthy=not failed), 503 if failed else 200

@app.post("/control/failure")
def control_failure():
    global failed
    failed = True
    return jsonify(version=version, failure_enabled=True)

app.run(host="0.0.0.0", port=8080, threaded=True)
