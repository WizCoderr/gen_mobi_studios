"""
Thread-safe in-memory job store.

Each job record:
    id          str
    status      "queued" | "running" | "done" | "failed"
    prompt      str
    created_at  ISO-8601 str
    updated_at  ISO-8601 str
    result      dict | None   – final agent state
    logs        list[str]     – progress / log lines
"""
import threading
import uuid
from datetime import datetime, timezone


_lock = threading.Lock()
_jobs: dict[str, dict] = {}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


# ────────────────────────────────────────────
# Public API
# ────────────────────────────────────────────

def create_job(prompt: str) -> dict:
    """Create a new job and return its record."""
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
    """Update arbitrary fields on a job record."""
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
