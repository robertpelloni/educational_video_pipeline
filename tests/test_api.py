import os
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from src.api_router import app

client = TestClient(app)

# Default valid credentials for tests
auth_headers = {
    "Authorization": "Basic YWRtaW46bG9jYWxfZGV2X3Bhc3N3b3Jk"
}  # admin:local_dev_password


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_generate_video_endpoint_unauthorized():
    payload = {"topic": "Black hole"}
    response = client.post("/generate", json=payload)
    assert response.status_code == 401


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
@patch("src.api_router._broker_reachable", return_value=True)
def test_generate_video_endpoint_success(_mock_broker):
    payload = {
        "topic": "Black hole",
        "skip_upload": True,
        "style_preset": "cinematic_documentary",
    }

    with patch("src.api_router.run_pipeline_task.delay") as mock_delay:
        mock_delay.return_value.id = "test-task-id-123"
        response = client.post("/generate", json=payload, headers=auth_headers)

        assert response.status_code == 200
        assert response.json()["status"] == "success"
        assert response.json()["topic"] == "Black hole"
        assert response.json()["task_id"] == "test-task-id-123"
        mock_delay.assert_called_once_with(
            "Black hole", True, "cinematic_documentary", None, None, None, None
        )


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
@patch("src.api_router._broker_reachable", return_value=True)
def test_generate_video_endpoint_empty_topic(_mock_broker):
    payload = {"topic": "   ", "skip_upload": True}

    with patch("src.api_router.run_pipeline_task.delay") as mock_delay:
        mock_delay.return_value.id = "test-task-id-123"
        response = client.post("/generate", json=payload, headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["topic"] == "Random Educational Topic"


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
@patch("src.api_router._broker_reachable", return_value=True)
def test_generate_video_endpoint_missing_payload(_mock_broker):
    with patch("src.api_router.run_pipeline_task.delay") as mock_delay:
        mock_delay.return_value.id = "test-task-id-123"
        response = client.post("/generate", json={}, headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["topic"] == "Random Educational Topic"


@patch.dict(os.environ, clear=True)
def test_generate_video_endpoint_missing_server_config():
    """
    Tests edge case where the server itself is misconfigured and missing the API_PASSWORD.
    The system should securely lock down and return a 500 error.
    """
    payload = {"topic": "Black hole"}
    response = client.post("/generate", json=payload, headers=auth_headers)
    assert response.status_code == 500
    assert "Server configuration error" in response.json()["detail"]


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_generate_video_endpoint_invalid_credentials():
    """
    Tests edge case where basic auth headers are provided but the credentials are bad.
    """
    payload = {"topic": "Black hole"}
    bad_headers = {
        "Authorization": "Basic YWRtaW46YmFkcGFzc3dvcmQ="  # admin:badpassword
    }
    response = client.post("/generate", json=payload, headers=bad_headers)
    assert response.status_code == 401
    assert "Incorrect username or password" in response.json()["detail"]


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
@patch("src.api_router._broker_reachable", return_value=False)
def test_generate_video_endpoint_celery_broker_failure(_mock_broker):
    """
    Broker down: /generate fails fast with 503 instead of blocking the
    event loop in kombu retries. delay must never be reached.
    """
    payload = {"topic": "Black hole", "skip_upload": True}

    with patch("src.api_router.run_pipeline_task.delay") as mock_delay:
        response = client.post("/generate", json=payload, headers=auth_headers)

        assert response.status_code == 503
        assert "broker" in response.json()["detail"].lower()
        mock_delay.assert_not_called()


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
@patch("src.api_router._broker_reachable", return_value=False)
def test_orders_endpoint_broker_failure(_mock_broker):
    """Broker down: /orders fails fast with 503, never queues."""
    payload = {"order_id": "ORD-1", "new_status": "PROCESSING"}
    with patch("src.api_router.transition_order_status.delay") as mock_delay:
        response = client.post("/orders", json=payload, headers=auth_headers)

        assert response.status_code == 503
        mock_delay.assert_not_called()


@patch.dict(
    os.environ,
    {"API_PASSWORD": "local_dev_password", "CELERY_BROKER_URL": "redis://localhost:1/0"},
)
def test_broker_reachable_false_on_closed_port():
    """Helper reports False fast against a port nothing listens on."""
    from src.api_router import _broker_reachable

    assert _broker_reachable() is False


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
@patch("src.api_router._broker_reachable", return_value=True)
def test_generate_video_endpoint_rate_limiting(_mock_broker):
    from src.api_router import limiter

    limiter.reset()
    """
    Tests edge case where rate limiting is triggered (HTTP 429).
    We dispatch 6 requests to hit the 5/minute limit.
    """
    payload = {"topic": "Rate Limit Test", "skip_upload": True}

    with patch("src.api_router.run_pipeline_task.delay") as mock_delay:
        mock_delay.return_value.id = "test-task-id-123"

        # Fire 5 successful requests
        for _ in range(5):
            response = client.post("/generate", json=payload, headers=auth_headers)
            assert response.status_code == 200

        # The 6th request should be rate limited
        response = client.post("/generate", json=payload, headers=auth_headers)
        assert response.status_code == 429

@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
@patch("src.api_router._broker_reachable", return_value=True)
def test_generate_video_endpoint_topic_too_long(_mock_broker):
    from src.api_router import limiter
    limiter.reset()

    long_topic = "A" * 256
    payload = {"topic": long_topic, "skip_upload": True}

    with patch("src.api_router.run_pipeline_task.delay") as mock_delay:
        mock_delay.return_value.id = "test-task-id-123"
        response = client.post("/generate", json=payload, headers=auth_headers)

    assert response.status_code == 200
    assert len(response.json()["topic"]) == 255
    assert response.json()["topic"] == "A" * 255

@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
@patch("src.api_router._broker_reachable", return_value=True)
def test_generate_video_endpoint_wrong_type_boolean(_mock_broker):
    from src.api_router import limiter
    limiter.reset()

    payload = {"topic": "Valid Topic", "skip_upload": "not_a_bool"}

    with patch("src.api_router.run_pipeline_task.delay") as mock_delay:
        mock_delay.return_value.id = "test-task-id-123"
        response = client.post("/generate", json=payload, headers=auth_headers)

    assert response.status_code == 200
    mock_delay.assert_called_once_with("Valid Topic", True, None, None, None, None, None)


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_submit_video_endpoint_empty_topic():
    from src.api_router import limiter
    limiter.reset()
    payload = {"topic": "   ", "skip_upload": True}
    response = client.post("/submit", json=payload, headers=auth_headers)
    assert response.status_code == 200
    assert "Random Educational Topic" in response.json()["message"]

@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_submit_video_endpoint_missing_payload():
    from src.api_router import limiter
    limiter.reset()
    response = client.post("/submit", json={}, headers=auth_headers)
    assert response.status_code == 200
    assert "Random Educational Topic" in response.json()["message"]

@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_submit_video_endpoint_rate_limiting():
    from src.api_router import limiter
    limiter.reset()

    payload = {"topic": "Rate Limit Test", "skip_upload": True}
    for _ in range(5):
        response = client.post("/submit", json=payload, headers=auth_headers)
        assert response.status_code == 200

    response = client.post("/submit", json=payload, headers=auth_headers)
    assert response.status_code == 429


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_auth_verify_success():
    """Phase-7 handshake: valid Basic credentials verify without touching Celery."""
    from src.api_router import limiter
    limiter.reset()

    response = client.post("/auth/verify", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["user"] == "admin"


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_auth_verify_unauthorized():
    """Phase-7 handshake: missing or bad credentials fail with 401, not 404."""
    from src.api_router import limiter
    limiter.reset()

    response = client.post("/auth/verify")
    assert response.status_code in (401, 403)

    bad_headers = {
        "Authorization": "Basic YWRtaW46YmFkcGFzc3dvcmQ="  # admin:badpassword
    }
    response = client.post("/auth/verify", headers=bad_headers)
    assert response.status_code == 401


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_analytics_endpoint_success():
    """Analytics card: valid credentials return stub metrics + feedback summary."""
    from src.api_router import limiter
    limiter.reset()

    response = client.get("/analytics/demo-project", headers=auth_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["project_id"] == "demo-project"
    assert "metrics" in body
    assert "feedback_summary" in body


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_analytics_endpoint_unauthorized():
    """Analytics card: missing credentials fail with 401/403, not 404."""
    from src.api_router import limiter
    limiter.reset()

    response = client.get("/analytics/demo-project")
    assert response.status_code in (401, 403)


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
@patch("src.api_router._broker_reachable", return_value=True)
def test_orders_endpoint_success(_mock_broker):
    """Order simulator: valid payload dispatches the Celery task and echoes ids."""
    from src.api_router import limiter
    limiter.reset()

    payload = {"order_id": "ORD-1", "new_status": "PROCESSING"}
    with patch("src.api_router.transition_order_status.delay") as mock_delay:
        mock_delay.return_value.id = "order-task-id-1"
        response = client.post("/orders", json=payload, headers=auth_headers)

        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "success"
        assert body["order_id"] == "ORD-1"
        assert body["new_status"] == "PROCESSING"
        assert body["task_id"] == "order-task-id-1"
        mock_delay.assert_called_once_with("ORD-1", "PROCESSING")


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_orders_endpoint_unauthorized():
    """Order simulator: missing credentials fail with 401/403."""
    from src.api_router import limiter
    limiter.reset()

    payload = {"order_id": "ORD-1", "new_status": "PROCESSING"}
    response = client.post("/orders", json=payload)
    assert response.status_code in (401, 403)


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_orders_endpoint_empty_order_id():
    """Order simulator: blank order_id is a 400, never a queued task."""
    from src.api_router import limiter
    limiter.reset()

    payload = {"order_id": "   ", "new_status": "PROCESSING"}
    with patch("src.api_router.transition_order_status.delay") as mock_delay:
        response = client.post("/orders", json=payload, headers=auth_headers)

        assert response.status_code == 400
        mock_delay.assert_not_called()


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_task_status_endpoint_success():
    """Task tracker: a finished task reports SUCCESS with its result dict."""
    from src.api_router import limiter
    limiter.reset()

    fake = MagicMock()
    fake.state = "SUCCESS"
    fake.ready.return_value = True
    fake.successful.return_value = True
    fake.failed.return_value = False
    fake.result = {"status": "success", "order_id": "ORD-1"}

    with patch("src.api_router._broker_reachable", return_value=True):
        with patch("src.api_router.celery_app.AsyncResult", return_value=fake) as mock_lookup:
            response = client.get("/tasks/test-task-id-123", headers=auth_headers)

        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "SUCCESS"
        assert body["ready"] is True
        assert body["task_id"] == "test-task-id-123"
        assert body["result"] == {"status": "success", "order_id": "ORD-1"}
        mock_lookup.assert_called_once_with("test-task-id-123")


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_task_status_endpoint_pending():
    """Task tracker: an in-flight task reports its state with no result yet."""
    from src.api_router import limiter
    limiter.reset()

    fake = MagicMock()
    fake.state = "STARTED"
    fake.ready.return_value = False
    fake.successful.return_value = False
    fake.failed.return_value = False
    fake.result = None

    with patch("src.api_router._broker_reachable", return_value=True):
        with patch("src.api_router.celery_app.AsyncResult", return_value=fake):
            response = client.get("/tasks/running-task-1", headers=auth_headers)

        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "STARTED"
        assert body["ready"] is False
        assert body["result"] is None


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_task_status_endpoint_failed():
    """Task tracker: a failed task surfaces the error as a string, not a 500."""
    from src.api_router import limiter
    limiter.reset()

    fake = MagicMock()
    fake.state = "FAILURE"
    fake.ready.return_value = True
    fake.successful.return_value = False
    fake.failed.return_value = True
    fake.result = ValueError("boom")

    with patch("src.api_router._broker_reachable", return_value=True):
        with patch("src.api_router.celery_app.AsyncResult", return_value=fake):
            response = client.get("/tasks/bad-task-1", headers=auth_headers)

        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "FAILURE"
        assert body["ready"] is True
        assert body["result"] == {"error": "boom"}


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_task_status_endpoint_broker_down():
    """Task tracker: an unreachable backend reports UNKNOWN, never a 500."""
    from src.api_router import limiter
    limiter.reset()

    with patch(
        "src.api_router.celery_app.AsyncResult",
        side_effect=ConnectionError("Connection to Redis failed"),
    ):
        response = client.get("/tasks/any-task-1", headers=auth_headers)

        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "UNKNOWN"
        assert body["ready"] is False


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_task_status_broker_down_skips_lookup():
    """Task tracker: unreachable broker returns UNKNOWN without touching Celery.

    Regression: AsyncResult state lookups block the event loop in kombu
    retries instead of raising, so one poll hung every route behind it.
    """
    from src.api_router import limiter
    limiter.reset()

    with patch("src.api_router._broker_reachable", return_value=False):
        with patch("src.api_router.celery_app.AsyncResult") as mock_lookup:
            response = client.get("/tasks/any-task-1", headers=auth_headers)

            assert response.status_code == 200
            body = response.json()
            assert body["status"] == "UNKNOWN"
            assert body["ready"] is False
            mock_lookup.assert_not_called()


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_task_status_endpoint_empty_task_id():
    """Task tracker: a blank task id is a 400, never a backend lookup."""
    from src.api_router import limiter
    limiter.reset()

    with patch("src.api_router.celery_app.AsyncResult") as mock_lookup:
        response = client.get("/tasks/%20%20%20", headers=auth_headers)

        assert response.status_code == 400
        mock_lookup.assert_not_called()


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
def test_task_status_endpoint_unauthorized():
    """Task tracker: missing credentials fail with 401/403."""
    from src.api_router import limiter
    limiter.reset()

    response = client.get("/tasks/test-task-id-123")
    assert response.status_code in (401, 403)


def test_status_endpoint_success_unauthenticated():
    """Health probe: no credentials needed, reports version + redis flag."""
    response = client.get("/status")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "api_version" in body
    assert isinstance(body["redis_connected"], bool)


def test_status_endpoint_redis_down_reports_false():
    """Health probe: unreachable broker reports False, never a 500."""
    with patch("src.api_router.socket.create_connection",
               side_effect=OSError("Connection refused")):
        response = client.get("/status")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["redis_connected"] is False


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
@patch("src.api_router._broker_reachable", return_value=True)
def test_generate_ducking_db_passthrough(_mock_broker):
    """Ducking slider: dashboard dB value reaches the Celery task."""
    from src.api_router import limiter
    limiter.reset()

    payload = {"topic": "Heart", "global_music_volume_db": -12.5}
    with patch("src.api_router.run_pipeline_task.delay") as mock_delay:
        mock_delay.return_value.id = "duck-task-1"
        response = client.post("/generate", json=payload, headers=auth_headers)

        assert response.status_code == 200
        mock_delay.assert_called_once_with(
            "Heart", True, None, None, None, -12.5, None
        )


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
@patch("src.api_router._broker_reachable", return_value=True)
def test_generate_ducking_db_clamped(_mock_broker):
    """Ducking slider: out-of-range dB is clamped to [-30, -6], not queued raw."""
    from src.api_router import limiter
    limiter.reset()

    payload = {"topic": "Heart", "global_music_volume_db": 0.0}
    with patch("src.api_router.run_pipeline_task.delay") as mock_delay:
        mock_delay.return_value.id = "duck-task-2"
        response = client.post("/generate", json=payload, headers=auth_headers)

        assert response.status_code == 200
        mock_delay.assert_called_once_with(
            "Heart", True, None, None, None, -6.0, None
        )


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
@patch("src.api_router._broker_reachable", return_value=True)
def test_generate_transition_duration_passthrough(_mock_broker):
    """Transition slider: dashboard seconds reach the Celery task."""
    from src.api_router import limiter
    limiter.reset()

    payload = {"topic": "Heart", "transition_duration": 1.0}
    with patch("src.api_router.run_pipeline_task.delay") as mock_delay:
        mock_delay.return_value.id = "transition-task-1"
        response = client.post("/generate", json=payload, headers=auth_headers)

        assert response.status_code == 200
        mock_delay.assert_called_once_with(
            "Heart", True, None, None, None, None, 1.0
        )


@patch.dict(os.environ, {"API_PASSWORD": "local_dev_password"})
@patch("src.api_router._broker_reachable", return_value=True)
def test_generate_transition_duration_clamped(_mock_broker):
    """Transition slider: out-of-range seconds clamp to [0, 2], not queued raw."""
    from src.api_router import limiter
    limiter.reset()

    payload = {"topic": "Heart", "transition_duration": 9.0}
    with patch("src.api_router.run_pipeline_task.delay") as mock_delay:
        mock_delay.return_value.id = "transition-task-2"
        response = client.post("/generate", json=payload, headers=auth_headers)

        assert response.status_code == 200
        mock_delay.assert_called_once_with(
            "Heart", True, None, None, None, None, 2.0
        )
