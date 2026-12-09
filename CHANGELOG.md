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