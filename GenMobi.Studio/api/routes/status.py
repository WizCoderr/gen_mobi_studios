"""
GET /api/status/<job_id>, GET /api/stream/<job_id>, GET /api/jobs
"""
import time
from flask import Blueprint, jsonify, Response, abort
from api import engine

status_bp = Blueprint("status", __name__)

@status_bp.route("/api/status/<job_id>", methods=["GET"])
def get_status(job_id: str):
    job = engine.get_job(job_id)
    if not job:
        abort(404)
    return jsonify(job), 200

@status_bp.route("/api/stream/<job_id>", methods=["GET"])
def stream(job_id: str):
    if not engine.get_job(job_id):
        abort(404)

    def generate():
        cursor = 0
        while True:
            logs = engine.get_logs(job_id)
            for line in logs[cursor:]:
                yield f"data: {line}\n\n"
            cursor = len(logs)

            job = engine.get_job(job_id)
            if not job or job["status"] in {"done", "failed"}:
                yield "event: done\ndata: finished\n\n"
                break
            time.sleep(0.5)

    return Response(generate(), mimetype="text/event-stream")

@status_bp.route("/api/jobs", methods=["GET"])
def list_jobs():
    return jsonify(engine.list_jobs()), 200

@status_bp.route("/api/jobs/<job_id>", methods=["DELETE"])
def delete_job(job_id: str):
    if engine.delete_job(job_id):
        return jsonify({"message": "deleted"}), 200
    abort(404)
