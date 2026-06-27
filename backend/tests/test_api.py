import sys
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))


def _purge_app_modules() -> None:
    for module_name in list(sys.modules):
        if module_name == "app" or module_name.startswith("app."):
            del sys.modules[module_name]


@pytest.fixture
def api_client(tmp_path, monkeypatch):
    recordings_dir = tmp_path / "recordings"
    episodes_dir = tmp_path / "episodes"
    reports_dir = tmp_path / "reports"
    data_dir = tmp_path / "data"

    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("RECORDINGS_DIR", str(recordings_dir))
    monkeypatch.setenv("EPISODES_DIR", str(episodes_dir))
    monkeypatch.setenv("REPORTS_DIR", str(reports_dir))
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{data_dir / 'app.db'}")
    monkeypatch.setenv("PROCESSING_BACKEND", "placeholder")

    _purge_app_modules()
    from app.main import app

    with TestClient(app) as client:
        yield client, {
            "recordings_dir": recordings_dir,
            "episodes_dir": episodes_dir,
            "reports_dir": reports_dir,
            "data_dir": data_dir,
        }

    _purge_app_modules()


def _write_recording(paths: dict, name: str = "session_a.mcap") -> Path:
    recording_path = paths["recordings_dir"] / name
    recording_path.parent.mkdir(parents=True, exist_ok=True)
    recording_path.write_text("placeholder recording", encoding="utf-8")
    return recording_path


def _discover_recording(client: TestClient, paths: dict) -> dict:
    recording_path = _write_recording(paths)
    response = client.get("/api/recordings")
    assert response.status_code == 200
    recordings = response.json()
    return next(item for item in recordings if item["filename"] == recording_path.name)


def _wait_for_terminal_job(client: TestClient, job_key: str, timeout_seconds: float = 5.0) -> dict:
    deadline = time.time() + timeout_seconds
    last_response = None
    while time.time() < deadline:
        response = client.get(f"/api/jobs/{job_key}")
        assert response.status_code == 200
        last_response = response.json()
        if last_response["status"] in {"completed", "failed"}:
            return last_response
        time.sleep(0.1)
    raise AssertionError(f"Job {job_key} did not reach a terminal state: {last_response}")


def test_health(api_client):
    client, _ = api_client

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "app_name": "Stera Episode Studio",
        "environment": "test",
    }


def test_recordings_empty_directory(api_client):
    client, _ = api_client

    response = client.get("/api/recordings")

    assert response.status_code == 200
    assert response.json() == []


def test_recordings_discovers_mcap_file(api_client):
    client, paths = api_client

    recording_path = _write_recording(paths, "demo.mcap")
    response = client.get("/api/recordings")

    assert response.status_code == 200
    recordings = response.json()
    assert len(recordings) == 1
    assert recordings[0]["filename"] == "demo.mcap"
    assert recordings[0]["recording_key"] == "demo.mcap"
    assert recordings[0]["filepath"] == str(recording_path)
    assert recordings[0]["status"] == "ready"


def test_job_lifecycle_completes_and_result_contains_blocked_sdk_metadata(api_client):
    client, paths = api_client
    recording = _discover_recording(client, paths)

    create_response = client.post("/api/jobs", json={"recording_id": recording["id"]})
    assert create_response.status_code == 201
    job_key = create_response.json()["job_id"]

    job = _wait_for_terminal_job(client, job_key)
    assert job["status"] == "completed"
    assert job["progress_percent"] == 100

    result_response = client.get(f"/api/results/{job_key}")
    assert result_response.status_code == 200
    result = result_response.json()
    summary = result["report"]["summary"]
    assert result["episode"]["format"] == "mp4"
    assert summary["frames_processed"] == 0
    assert summary["faces_blurred"] == 0
    assert summary["sdk_integration"]["status"] == "blocked"
    assert summary["recording"]["metadata_source"] == "filesystem"
    assert summary["recording"]["sdk_metadata_available"] is False
    assert summary["sdk_integration"]["missing_information"]


def test_duplicate_active_job_returns_409(api_client):
    client, paths = api_client
    recording = _discover_recording(client, paths)

    first_response = client.post("/api/jobs", json={"recording_id": recording["id"]})
    assert first_response.status_code == 201
    duplicate_response = client.post("/api/jobs", json={"recording_id": recording["id"]})

    assert duplicate_response.status_code == 409
    detail = duplicate_response.json()["detail"]
    assert detail["code"] == "DUPLICATE_ACTIVE_JOB"
    assert detail["job_id"] == first_response.json()["job_id"]
    _wait_for_terminal_job(client, first_response.json()["job_id"])


def test_result_returns_409_before_completion_then_200_after_completion(api_client):
    client, paths = api_client
    recording = _discover_recording(client, paths)

    create_response = client.post("/api/jobs", json={"recording_id": recording["id"]})
    assert create_response.status_code == 201
    job_key = create_response.json()["job_id"]

    early_result = client.get(f"/api/results/{job_key}")
    assert early_result.status_code == 409

    job = _wait_for_terminal_job(client, job_key)
    assert job["status"] == "completed"
    completed_result = client.get(f"/api/results/{job_key}")
    assert completed_result.status_code == 200


def test_retry_on_non_failed_job_returns_409(api_client):
    client, paths = api_client
    recording = _discover_recording(client, paths)

    create_response = client.post("/api/jobs", json={"recording_id": recording["id"]})
    assert create_response.status_code == 201
    job_key = create_response.json()["job_id"]
    job = _wait_for_terminal_job(client, job_key)
    assert job["status"] == "completed"

    retry_response = client.post(f"/api/jobs/{job_key}/retry")

    assert retry_response.status_code == 409
    assert retry_response.json()["detail"] == "Only failed jobs can be retried."


def test_retry_failed_job_creates_new_completed_job(api_client):
    client, paths = api_client
    recording = _discover_recording(client, paths)
    recording_path = Path(recording["filepath"])
    recording_path.unlink()

    create_response = client.post("/api/jobs", json={"recording_id": recording["id"]})
    assert create_response.status_code == 201
    failed_job_key = create_response.json()["job_id"]
    failed_job = _wait_for_terminal_job(client, failed_job_key)
    assert failed_job["status"] == "failed"
    assert failed_job["error_code"] == "FILE_NOT_FOUND"

    recording_path.write_text("restored recording", encoding="utf-8")
    retry_response = client.post(f"/api/jobs/{failed_job_key}/retry")
    assert retry_response.status_code == 200
    retry_job_key = retry_response.json()["job_id"]
    assert retry_job_key != failed_job_key

    completed_retry = _wait_for_terminal_job(client, retry_job_key)
    assert completed_retry["status"] == "completed"
