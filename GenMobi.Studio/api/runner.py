"""
Background runner.

Runs the LangGraph agent pipeline in a daemon thread and writes
progress into the job store so the SSE stream and status endpoints
can serve it.
"""
import threading
import traceback

from api import job_store


def _agent_runner(job_id: str, prompt: str) -> None:
    """Target function executed in a background thread."""

    # ── lazy import to avoid import-time side-effects ──
    from core.main import build_agent

    job_store.update_job(job_id, status="running")
    job_store.append_log(job_id, f"[runner] job {job_id} started")
    job_store.append_log(job_id, f"[runner] prompt: {prompt!r}")

    try:
        agent = build_agent()

        job_store.append_log(job_id, "[runner] agent graph compiled")
        job_store.append_log(job_id, "[runner] invoking agent …")

        # Stream events from LangGraph so we can forward them as log lines
        inputs = {"user_prompt": prompt}
        config = {"recursion_limit": 150}

        final_state = None

        for event in agent.stream(inputs, config, stream_mode="updates"):
            for node, updates in event.items():
                line = f"[{node}] {_summarise(updates)}"
                job_store.append_log(job_id, line)
            final_state = event

        job_store.append_log(job_id, "[runner] pipeline finished ✓")
        job_store.update_job(
            job_id,
            status="done",
            result=_serialise(final_state),
        )

    except Exception:  # noqa: BLE001
        tb = traceback.format_exc()
        job_store.append_log(job_id, f"[runner] ERROR:\n{tb}")
        job_store.update_job(job_id, status="failed", result={"traceback": tb})


# ────────────────────────────────────────────
# Helpers
# ────────────────────────────────────────────

def _summarise(updates: dict) -> str:
    """Produce a short human-readable summary of a node update dict."""
    keys = list(updates.keys()) if isinstance(updates, dict) else []
    if not keys:
        return str(updates)[:120]
    return f"updated keys: {keys}"


def _serialise(obj):
    """Best-effort JSON-safe copy (Pydantic models → dict)."""
    if obj is None:
        return None
    if isinstance(obj, dict):
        return {k: _serialise(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_serialise(v) for v in obj]
    if hasattr(obj, "model_dump"):          # Pydantic v2
        return obj.model_dump()
    if hasattr(obj, "dict"):                # Pydantic v1
        return obj.dict()
    return str(obj)


# ────────────────────────────────────────────
# Public entry-point
# ────────────────────────────────────────────

def run_job(job_id: str, prompt: str) -> None:
    """Spin up a daemon thread for the given job."""
    t = threading.Thread(
        target=_agent_runner,
        args=(job_id, prompt),
        daemon=True,
        name=f"job-{job_id[:8]}",
    )
    t.start()
