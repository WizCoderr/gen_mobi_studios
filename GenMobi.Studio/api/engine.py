"""
Consolidated Engine for GenMobi.Studio API.
Handles in-memory job storage and background agent execution.
"""
import threading
import uuid
import traceback
from datetime import datetime, timezone

# ────────────────────────────────────────────────────────
# Job Store (Thread-Safe)
# ────────────────────────────────────────────────────────

_lock = threading.Lock()
_jobs: dict[str, dict] = {}

def _now() -> str:
    return datetime.now(timezone.utc).isoformat()

def create_job(prompt: str) -> dict:
    job_id = str(uuid.uuid4())
    job = {
        "id": job_id,
        "status": "queued",
        "prompt": prompt,
        "created_at": _now(),
        "updated_at": _now(),
        "result": None,
        "logs": [],
    }
    with _lock:
        _jobs[job_id] = job
    return dict(job)

def get_job(job_id: str) -> dict | None:
    with _lock:
        job = _jobs.get(job_id)
        return dict(job) if job else None

def list_jobs() -> list[dict]:
    with _lock:
        return [
            {k: v for k, v in j.items() if k != "logs"}
            for j in _jobs.values()
        ]

def update_job(job_id: str, **kwargs) -> None:
    with _lock:
        if job_id not in _jobs:
            return
        _jobs[job_id].update(kwargs)
        _jobs[job_id]["updated_at"] = _now()

def append_log(job_id: str, line: str) -> None:
    with _lock:
        if job_id in _jobs:
            _jobs[job_id]["logs"].append(line)
            _jobs[job_id]["updated_at"] = _now()

def get_logs(job_id: str) -> list[str]:
    with _lock:
        job = _jobs.get(job_id)
        return list(job["logs"]) if job else []

def delete_job(job_id: str) -> bool:
    with _lock:
        if job_id in _jobs:
            del _jobs[job_id]
            return True
        return False

# ────────────────────────────────────────────────────────
# Background Runner
# ────────────────────────────────────────────────────────

def _agent_runner(job_id: str, prompt: str) -> None:
    """Target function for background thread."""
    from core.main import build_agent

    update_job(job_id, status="running")
    append_log(job_id, f"[engine] Job {job_id} started")

    try:
        agent = build_agent()
        append_log(job_id, "[engine] Agent compiled. Running graph...")

        inputs = {"user_prompt": prompt}
        config = {"recursion_limit": 150}

        final_state = None
        for event in agent.stream(inputs, config, stream_mode="updates"):
            for node, updates in event.items():
                append_log(job_id, f"[{node}] progress update")
            final_state = event

        append_log(job_id, "[engine] Pipeline finished successfully.")
        update_job(job_id, status="done", result=_serialise(final_state))

    except Exception:
        tb = traceback.format_exc()
        append_log(job_id, f"[engine] ERROR:\n{tb}")
        update_job(job_id, status="failed", result={"traceback": tb})

def _serialise(obj):
    if obj is None: return None
    if isinstance(obj, dict): return {k: _serialise(v) for k, v in obj.items()}
    if isinstance(obj, list): return [_serialise(v) for v in obj]
    if hasattr(obj, "model_dump"): return obj.model_dump()
    if hasattr(obj, "dict"): return obj.dict()
    return str(obj)

def run_job(job_id: str, prompt: str) -> None:
    t = threading.Thread(
        target=_agent_runner,
        args=(job_id, prompt),
        daemon=True,
        name=f"job-{job_id[:8]}",
    )
    t.start()
