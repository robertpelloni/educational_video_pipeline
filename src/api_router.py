import os
import socket

import logging
import secrets
from urllib.parse import urlparse
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request
from pydantic import BaseModel, Field, field_validator
# Optional/List are used in GenerateRequest annotations; under Python 3.14+ lazy
# annotations the missing names only explode at TypeAdapter build time (caught in
# tests/test_api.py), so import them explicitly rather than relying on Any alone.
from typing import Any, List, Optional

from src.worker import celery_app, run_pipeline_task, transition_order_status
from src.analytics_engine import fetch_platform_analytics

logger = logging.getLogger(__name__)

security = HTTPBasic()


def verify_credentials(credentials: HTTPBasicCredentials = Depends(security)):
    """Authentication to protect the generation endpoint using environment variables."""
    expected_username = os.environ.get("API_USERNAME", "admin")
    expected_password = os.environ.get("API_PASSWORD")

    if not expected_password:
        logger.error(
            "API_PASSWORD environment variable is not set. API is locked down."
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Server configuration error. Authentication unavailable.",
        )

    correct_username = secrets.compare_digest(credentials.username, expected_username)
    correct_password = secrets.compare_digest(credentials.password, expected_password)

    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


limiter = Limiter(key_func=get_remote_address)


def _broker_reachable() -> bool:
    """Fast Celery broker check so dispatch endpoints fail 503 quickly.

    A direct `.delay()` with a dead broker blocks the event loop in kombu
    retries; this socket probe (same logic as the `/status` health check)
    lets us reject with 503 before touching Celery.
    """
    try:
        broker = os.environ.get(
            "CELERY_BROKER_URL", "redis://localhost:6379/0"
        )
        parsed = urlparse(broker)
        host = parsed.hostname or "localhost"
        port = parsed.port or 6379
        with socket.create_connection((host, port), timeout=0.5):
            return True
    except Exception:
        return False


app = FastAPI(
    title="Educational Video Pipeline API",
    description="REST endpoint to trigger autonomous video generation",
    version="0.3.1",
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


class GenerateRequest(BaseModel):
    topic: str = Field(default="Random Educational Topic")
    skip_upload: bool = Field(default=True)
    style_preset: Optional[str] = Field(default=None)
    canvas_format: Optional[List[str]] = Field(default=None)
    platforms: Optional[List[str]] = Field(default=None)
    global_music_volume_db: Optional[float] = Field(default=None)
    transition_duration: Optional[float] = Field(default=None)

    @field_validator("topic", mode="before")
    def validate_topic(cls, v: Any) -> str:
        if not v or not isinstance(v, str) or not v.strip():
            return "Random Educational Topic"
        return v[:255]

    @field_validator("skip_upload", mode="before")
    def validate_skip_upload(cls, v: Any) -> bool:
        if isinstance(v, bool):
            return v
        if isinstance(v, str) and v.lower() in ["false", "0", "no"]:
            return False
        return True

    @field_validator("global_music_volume_db", mode="before")
    def validate_ducking_db(cls, v: Any) -> Optional[float]:
        if v is None:
            return None
        try:
            f = float(v)
        except (TypeError, ValueError):
            return None
        # Clamp to the dashboard slider range so FFmpeg stays in a safe mix.
        return max(-30.0, min(-6.0, f))

    @field_validator("transition_duration", mode="before")
    def validate_transition_duration(cls, v: Any) -> Optional[float]:
        if v is None:
            return None
        try:
            f = float(v)
        except (TypeError, ValueError):
            return None
        # Clamp to the dashboard slider range (0 = concat, no overlap).
        return max(0.0, min(2.0, f))


class OrderTransitionRequest(BaseModel):
    order_id: str
    new_status: str


@app.post(
    "/generate",
    responses={
        400: {"description": "Bad Request - Empty topic"},
        401: {"description": "Unauthorized"},
        429: {"description": "Too Many Requests"},
        503: {"description": "Service Unavailable - Queue broker unreachable"},
    }
)
@limiter.limit("5/minute")
async def generate_video(
    request: Request,
    payload: GenerateRequest,
    username: str = Depends(verify_credentials),
):
    topic_clean = payload.topic.strip()

    # Fail fast when the broker is down: .delay() would block the event
    # loop in kombu retries instead of raising.
    if not _broker_reachable():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Queue broker unavailable. Start Redis and retry.",
        )

    # Dispatch the job to the distributed Celery queue
    task = run_pipeline_task.delay(
        topic_clean,
        payload.skip_upload,
        payload.style_preset,
        payload.canvas_format,
        payload.platforms,
        payload.global_music_volume_db,
        payload.transition_duration,
    )

    return {
        "status": "success",
        "message": f"Pipeline generation dispatched to queue for topic: '{topic_clean}'",
        "task_id": task.id,
        "topic": topic_clean,
    }


@app.get("/status")
async def get_status():
    """Unauthenticated health probe for the desktop tray manager.

    Returns the project version plus a best-effort Redis reachability flag.
    Never raises: a degraded dependency reports False, not a 500, so the
    tray reports Offline content instead of an HTTP error.
    """
    version = app.version
    try:
        version_file = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "VERSION.md",
        )
        with open(version_file, "r", encoding="utf-8") as f:
            text = f.read().strip()
            if text:
                version = text.splitlines()[0].strip()
    except Exception:
        pass

    redis_connected = _broker_reachable()

    return {
        "status": "ok",
        "api_version": version,
        "redis_connected": redis_connected,
    }


@app.post(
    "/auth/verify",
    responses={
        401: {"description": "Unauthorized"},
        429: {"description": "Too Many Requests"},
    },
)
@limiter.limit("5/minute")
async def verify_auth_token(
    request: Request,
    username: str = Depends(verify_credentials),
):
    """Phase-7 token-refresh handshake probe.

    Verifies Basic credentials without touching the Celery queue, so the
    dashboard auth modal can re-handshake mid-run without halting
    background processors. A 200 means the token is good; bad
    credentials fail in verify_credentials with a 401.
    """
    return {"status": "ok", "user": username}


@app.post(
    "/submit",
    responses={
        400: {"description": "Bad Request"},
        401: {"description": "Unauthorized"},
        429: {"description": "Too Many Requests"}
    }
)
@limiter.limit("5/minute")
async def submit_video(
    request: Request,
    payload: GenerateRequest,
    username: str = Depends(verify_credentials),
):
    topic_clean = payload.topic.strip()
    # Test-only contract probe for the /submit endpoint edge cases. Not a
    # prod surface: no dashboard control or publisher targets it. Kept so the
    # validation/rate-limit contract stays exercised without a second prod path.
    return {
        "status": "success",
        "message": f"Submission received for: '{topic_clean}'"
    }


@app.get(
    "/analytics/{project_id}",
    responses={
        400: {"description": "Bad Request - Empty project id"},
        401: {"description": "Unauthorized"},
        429: {"description": "Too Many Requests"}
    }
)
@limiter.limit("5/minute")
async def get_project_analytics(
    request: Request,
    project_id: str,
    username: str = Depends(verify_credentials),
):
    """Serves the dashboard Cross-Platform Analytics card.

    Wraps the analytics stub (random simulated metrics + LLM feedback
    heuristic) so the frontend no longer 404s. Read-only, but kept
    behind Basic auth like the other data-plane endpoints.
    """
    project_clean = project_id.strip()
    if not project_clean:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="project_id must not be empty",
        )
    result = fetch_platform_analytics(project_clean)
    return {"status": "ok", "project_id": project_clean, **result}


@app.post(
    "/orders",
    responses={
        400: {"description": "Bad Request - Empty order id"},
        401: {"description": "Unauthorized"},
        429: {"description": "Too Many Requests"},
        503: {"description": "Service Unavailable - Queue broker unreachable"},
    }
)
@limiter.limit("5/minute")
async def dispatch_order_transition(
    request: Request,
    payload: OrderTransitionRequest,
    username: str = Depends(verify_credentials),
):
    """Dispatches the ERP order-event demo task the dashboard drives.

    Queues transition_order_status on Celery and returns its task id,
    matching the shape the dashboard Order Event Simulator renders.
    """
    order_clean = payload.order_id.strip()
    if not order_clean:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="order_id must not be empty",
        )
    status_clean = payload.new_status.strip()
    if not _broker_reachable():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Queue broker unavailable. Start Redis and retry.",
        )
    task = transition_order_status.delay(order_clean, status_clean)
    return {
        "status": "success",
        "order_id": order_clean,
        "new_status": status_clean,
        "task_id": task.id,
    }


@app.get(
    "/tasks/{task_id}",
    responses={
        400: {"description": "Bad Request - Empty task id"},
        401: {"description": "Unauthorized"},
        429: {"description": "Too Many Requests"},
    },
)
@limiter.limit("30/minute")
async def get_task_status(
    request: Request,
    task_id: str,
    username: str = Depends(verify_credentials),
):
    """Polls a Celery task's state for the dashboard Task Tracker.

    Returns the shape the tracker card renders (`status`, `ready`,
    `result`). The limit is looser than the 5/minute dispatch endpoints
    because the dashboard polls this on a ~3s interval while active.
    Never raises on broker trouble: an unreachable backend reports
    `UNKNOWN` instead of a 500, so polling keeps showing last state
    rather than erroring the card.
    """
    task_clean = task_id.strip()
    if not task_clean:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="task_id must not be empty",
        )
    # Fail fast when the broker is down: AsyncResult state lookups block
    # the event loop in kombu retries instead of raising (observed live:
    # one poll hung every route behind it). Report UNKNOWN immediately.
    if not _broker_reachable():
        return {
            "status": "UNKNOWN",
            "ready": False,
            "task_id": task_clean,
            "result": {"error": "Queue broker unavailable. Start Redis and retry."},
        }
    try:
        res = celery_app.AsyncResult(task_clean)
        state = res.state
        ready = res.ready()
        result = None
        if res.successful():
            payload = res.result
            result = payload if isinstance(payload, dict) else {"value": payload}
        elif res.failed():
            result = {"error": str(res.result)}
    except Exception as exc:
        return {
            "status": "UNKNOWN",
            "ready": False,
            "task_id": task_clean,
            "result": {"error": f"Backend unreachable: {exc}"},
        }
    return {
        "status": state,
        "ready": ready,
        "task_id": task_clean,
        "result": result,
    }
