"""
POST /api/generate
"""
from flask import Blueprint, request, jsonify
from api import engine

generate_bp = Blueprint("generate", __name__)

@generate_bp.route("/api/generate", methods=["POST"])
def generate():
    body = request.get_json(silent=True) or {}
    prompt = (body.get("prompt") or "").strip()
    
    if not prompt:
        return jsonify({"error": "Prompt is required"}), 400

    job = engine.create_job(prompt)
    engine.run_job(job["id"], prompt)

    return jsonify({"job_id": job["id"], "status": job["status"]}), 202
