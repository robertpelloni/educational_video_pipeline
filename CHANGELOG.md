# CHANGELOG

All notable changes to this project will be documented in this file.

## [0.3.1] - 2026-12-08

### Fixed
- **Tray Quit-All blast radius**: `stop_all_services` matched bare `redis-server`
  while the project launched a bare default-port redis — Quit-All killed every
  redis on the machine (including other projects'). The project's redis now owns
  port 6380 (`start_services.sh` + `CELERY_BROKER_URL`) and only that instance
  is targeted.
- **Tray silent failure on non-POSIX hosts**: `pgrep` absence was swallowed by a
  broad except, so Quit-All claimed success while stopping nothing. Now logs an
  explicit actionable error naming the platform limitation.


The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased] - steady-state maintenance (Dec 2026, execution-UNVERIFIED)

### Added
- `GET /status` unauthenticated health probe (project version + Redis
  reachability flag) for the desktop tray manager (`src/tray_icon.py`).
- `POST /auth/verify` Phase-7 token-refresh handshake probe (verifies Basic
  credentials without touching the Celery queue).
- `GET /analytics/{project_id}` serving the dashboard analytics card via the
  analytics stub; `POST /orders` dispatching the `transition_order_status`
  demo task for the ERP Order Event Simulator.
- `GET /tasks/{task_id}` task-status polling for the dashboard Celery Task
  Tracker (`30/minute` limit for the ~3s poll cadence; blank ids are 400;
  broker trouble reports `UNKNOWN` instead of a 500), plus the tracker's
  polling effect in `frontend/src/App.jsx`.
- `k8s/redis-deployment.yaml` (Deployment + ClusterIP Service) backing the
  `redis:6379` host referenced by the k8s manifests and `DEPLOY.md`.

### Fixed
- `useDataFetch` now forwards `style_preset`/`canvas_format`/`platforms` to
  `POST /generate`; `run_pipeline_task` accepts all five fields and explicit
  dashboard selections override LLM-generated config values.
- `stop_services.sh` fallback redis pkill narrowed to
  `redis-server.*--port 6380`, matching the 0.3.1 tray blast-radius fix.
- `useDataFetch` sends `Authorization: Basic btoa(metadata.customToken)`
  when the Phase-7 handshake token is present, so a refreshed token
  applies to `/generate` calls without halting background processors
  (falls back to the Vite dev-proxy credentials otherwise).
- Vite dev proxy (`frontend/vite.config.js`) only injects its env-derived
  Basic credentials when the incoming request has no `Authorization`
  header, so an explicit Phase-7 `customToken` is never overwritten.
- `start_services.sh` exports `CELERY_BROKER_URL` (project redis on port
  6380) before `uvicorn` starts, so `GET /status` probes the project
  broker instead of the default 6379.
- Dashboard 401s outside `useDataFetch` now surface the Phase-7 handshake
  modal: Celery task polling, analytics fetch, and order transition all
  open the auth modal on HTTP 401 instead of silently keeping stale state.
- Dashboard style wiring: `frontend/src/main.jsx` now imports `index.css`
  so the `:root` vars `dashboard.css` references resolve, and `--text-muted`
  is defined (light + dark) for the two `App.jsx` inline uses.
- Broker-down dispatches fail fast: `POST /generate` and `POST /orders`
  return 503 when Redis is unreachable instead of blocking the event loop
  in kombu retries (`openapi.json` regenerated with the 503 responses).
- Tier-1 contract gaps closed (UNRUN — needs shell-healthy `pytest` before
  version bump/push): `transition_duration` plumbed end-to-end (schema +
  `VideoScript`/`GenerateRequest` + worker 7th arg + dashboard slider 0–2s,
  default 0 = concat); SD image generation is canvas-aware (primary
  `canvas_format`, landscape-first); `/submit` labeled test-only contract
  probe; ingestion scope narrowed to Wikipedia-only (Open Library → `IDEAS.md`).

### Changed
- `openapi.json` and `postman_collection.json` updated to parity with
  `src/api_router.py` (new routes, `GenerateRequest` fields, 400/401/429
  responses); checked in by hand-edit, generator re-run pending a healthy
  shell. `README.md` status block and `TEST_GAPS_SUMMARY.md` item 5 updated
  to match.
- `frontend/e2e.spec.cjs` strengthened from two trivial h1 asserts to real
  card-render + Phase-6 branch-interaction coverage; `frontend/playwright.config.cjs`
  (baseURL + vite/backend webServers) is the documented runner config.
- `HANDOFF.md` render notes rewritten to `ffmpeg-python` (`moviepy` retired);
  `ROADMAP.md` Phase 7 both boxes checked (401 handshake via `POST /auth/verify`).

## [0.3.0] - Unreleased

### Added
- Phase 6: Implemented mid-stream interactive quizzes within the React web player and `llm_engine`.
- Added comprehensive test suite targeting validation layer failure modes in `src/config.py` (JSONDecodeError, Schema ValidationError, Missing Assets).

## [0.2.2] - 2026-07-11

### Added
- Phase 2: Hardware-accelerated rendering utilizing `ffmpeg-python` (replacing `moviepy`).
- Phase 2: Implemented advanced video and audio crossfade transitions via `xfade` and `acrossfade`.
- Phase 2: Implemented real-time subtitle overlays (`.srt`) in the FFmpeg render chain.
- Phase 2: Added multi-layout rendering support, allowing generation of both landscape and portrait aspect ratios sequentially.
- Phase 3: Content Ingestion Automation (`ingestion_engine`, `llm_engine`, `image_engine`).
- Phase 4: CI/CD, Containerization, and Orchestration (`Dockerfile`, FastAPI server, Celery/Redis background worker).
- Phase 4: scaffolded an interactive React application (`frontend/`) configured with Vite, providing a `useDataFetch` hook for triggering tasks via the FastAPI backend.
- Phase 4: hardened Celery worker nodes by implementing `soft_time_limit` and `time_limit` parameters to prevent zombie processes during heavy FFmpeg loads.
- Kubernetes deployment manifests (`k8s/`).
- Phase 5: Multi-Platform Syndication Initialized.
- Phase 5: Integrated real `requests` implementation for TikTok automated media uploading via the Content Posting API.
- Phase 5: Integrated real `requests` implementation for Instagram Reels automated media uploading via the Facebook Graph API.
- Phase 5: Integrated real `tweepy` implementation for X (Twitter) automated chunked media uploading.
- Phase 5: Implemented analytics polling and LLM feedback loop to dynamically adjust generated scripts based on simulated cross-platform engagement metrics.
- Added `IDEAS.md` and `MEMORY.md` to complete the core documentation governance standard.
- Upgraded the LLM Engine (`src/llm_engine.py`) to utilize the `instructor` library and `pydantic`, forcing strict adherence to the project's JSON schema when generating video scripts via OpenAI `gpt-4o`.
- Phase 6: Initialized interactive web player. Scaffolded React stub `InteractivePlayer.jsx` and introduced Pydantic `BranchChoice` arrays to allow LLM engines to map branching narratives.
- Implemented `slowapi` rate limiting on the FastAPI backend (5 requests per minute) to protect the Celery queue from DoS attacks.
- Added tests simulating HTTP 401 Unauthorized API responses from TikTok and Instagram to prevent worker crashing.
- Added Playwright testing to boot the mock Vite server and test DOM element states, fulfilling all `TEST_GAPS_SUMMARY.md` milestones.

## [0.1.0] - 2024-05-24

### Added
- Automated pipeline orchestration via `main.py`.
- `src/config.py` for parsing JSON job schemas via `jsonschema`.
- `src/audio_engine.py` wrapper for `edge-tts` text-to-speech generation.
- `src/video_engine.py` utilizing `moviepy` for visual asset mapping, background audio ducking, and MP4 compositing.
- `src/youtube_publisher.py` for resumable chunked video uploads via the YouTube Data API v3.
- Comprehensive `tests/` directory covering schema validation and compilation logic.
- Documentation mapping (`ROADMAP.md`, `TODO.md`, `VISION.md`, `DEPLOY.md`, `CHANGELOG.md`, `VERSION.md`).
- GitHub Actions CI workflow (`.github/workflows/tests.yml`) to automatically test the pipeline on push/PR to `main`.