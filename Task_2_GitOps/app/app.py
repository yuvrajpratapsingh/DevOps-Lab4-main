import os
from flask import Flask, jsonify

app = Flask(__name__)

@app.get("/")
def index():
    return jsonify(application="library-management", version=os.getenv("APP_VERSION", "unknown"))

@app.get("/health")
def health():
    return jsonify(status="healthy"), 200

app.run(host="0.0.0.0", port=8080)
