# HANDOFF

> Supersession note (2026-12-13): the render stack has moved to `ffmpeg-python` (`src/ffmpeg_engine.py`); `moviepy` is retired per `MEMORY.md` and `CHANGELOG.md` 0.2.2. References to `moviepy` / `src/video_engine.py` below are historical session notes, not the current architecture.

## Session Summary & Context
This document serves as the primary context restoration point for the next AI agent session.
We have successfully built the foundation for an **Automated Educational Video Composition and YouTube Publishing Pipeline** built entirely in Python (3.12+). The project's goal is to aggregate public domain data into JSON schemas and automatically compile them into YouTube Shorts or standard videos.

### What Was Accomplished During This Session
- **Core Architecture Built:** `src/config.py`, `src/audio_engine.py`, `src/ffmpeg_engine.py`, `src/youtube_publisher.py`, and `main.py` entrypoint.
- **Phase 3 (Content Ingestion) Complete:**
  - `src/ingestion_engine.py`: Scrapes public domain text from the Wikipedia REST API using native `urllib`.
  - `src/llm_engine.py`: Structurally parses text into the rigid `script.json` schema.
  - `src/image_engine.py`: Generates PNG visual assets via HTTP POST requests to a local Stable Diffusion / AUTOMATIC1111 endpoint.
- **End-to-End Orchestration:** `main.py` now supports `--topic <string>` which sequentially links ingestion, LLM structuring, image generation, TTS, and video rendering autonomously without human intervention.
- **Audio Engineering:** Integrated `edge-tts` for programmatic text-to-speech generation. It simultaneously extracts `WordBoundary` byte streams to output exact-match `.srt` subtitle files natively.
- **Video Compositing (ffmpeg-python, `src/ffmpeg_engine.py`; `moviepy` retired):**
  - Dynamic aspect ratio resizing via the FFmpeg scale filter (1080x1920 portrait / 1920x1080 landscape), multi-layout fan-out from `canvas_format`.
  - Scene joins via `xfade` (video) / `acrossfade` (audio); subtitles burned in with the `subtitles` filter from native `edge-tts` WordBoundary `.srt` files.
  - Ducking background music tracks mathematically (`global_music_volume_db`) via `multiplier = 10 ^ (dB / 20.0)` on the music input volume.
- **YouTube Headless Upload:** Implementation of chunked resumable file transfers to the YouTube Data API v3 (`resumable=True`).
- **QA & Testing:** Complete unit and integration testing via `pytest` (including heavy `--topic` logic mocks). CI/CD implemented via GitHub Actions. Asset boundary checking implemented. Added comprehensive test suite targeting validation layer failure modes in `src/config.py` (JSONDecodeError, Schema ValidationError, Missing Assets).
- **Containerization:** Built a lightweight `python:3.12-slim` Docker image loaded with system `ffmpeg` binaries to standardize deployments.
- **Frontend UI & API Routing:** Initialized a React application in `/frontend` providing an interactive UI to manually trigger topic queries. Constructed a lightweight `FastAPI` server (`src/api_router.py`) providing a REST `POST /generate` endpoint.
- **Queue Architecture:** Implemented a distributed task queue utilizing `celery` and `redis` (`src/worker.py`), removing localized background tasks to enable heavy video processing across multiple scaled worker nodes.
- **Documentation Complete:** Established `ROADMAP.md`, `TODO.md`, `VISION.md`, `DEPLOY.md`, `CHANGELOG.md`, `VERSION.md`, `IDEAS.md`, `TEST_GAPS_SUMMARY.md`, and `MEMORY.md`. Linter (`flake8`) initialized.
- **Phase 6 (Interactive Web Player):** Initialized interactive web player. Scaffolded React stub `InteractivePlayer.jsx` and introduced Pydantic `BranchChoice` arrays to allow LLM engines to map branching narratives. Connected branching video segments dynamically by tracking sequence offsets. Implemented mid-stream interactive quizzes within the React web player and `llm_engine`.
- **Security:** Implemented `slowapi` rate limiting on the FastAPI backend (5 requests per minute) to protect the Celery queue from DoS attacks.
- **Frontend Verification:** Implemented `Playwright` testing to boot the mock Vite server and test DOM element states, fulfilling all `TEST_GAPS_SUMMARY.md` milestones.
- **Phase 5 (Multi-Platform Syndication):** Implemented real publishing logic for X (Twitter) via `tweepy` using `v1.1` chunked media upload endpoints combined with `v2` tweet creation. Implemented real publishing logic for TikTok via the Content Posting API using `requests`. Implemented real publishing logic for Instagram Reels via the Facebook Graph API using `requests`. Updated `main.py` and `config.py` to allow multi-platform targeting via the `"platforms"` array in the JSON schema.
- **Multi-Layout Rendering:** The orchestrator and FFmpeg pipeline now support array-based `canvas_format` configuration, outputting multiple aspect ratios (e.g., portrait and landscape) dynamically and routing them to the correct target publishers.
- **Analytics Feedback Loop:** Built `src/analytics_engine.py` to poll cross-platform metrics (simulated). The orchestrator (`main.py` / `src/worker.py`) now fetches these heuristics and explicitly injects them back into the LLM engine (`generate_script_from_text(analytics_feedback=...)`) to autonomously adjust hook structures or sentiment per the pipeline spec.

## Architectural Notes & "Gotchas" (System Memories)
1. **ffmpeg-python rendering (moviepy retired):** The repository renders via `src/ffmpeg_engine.py` (FFmpeg filter graph). Do **not** reintroduce `moviepy` / `src/video_engine.py` or v1-style `moviepy.editor` APIs. Aspect handling is scale-filter based; joins are `xfade`/`acrossfade`; subtitles are burned in with the `subtitles` filter.
2. **Audio Ducking Math:** The configuration uses `global_music_volume_db` instead of raw multipliers to calculate attenuation. The math used inside `src/ffmpeg_engine.py` is `multiplier = 10 ^ (dB / 20.0)`.
3. **Asset Safety:** `config.py` explicitly throws an `os.path.exists` validation check early on all required image files to prevent the underlying FFmpeg wrapper from returning vague `AttributeError` exceptions mid-render.

## Next Steps for Successor Model
1. Parse the `ROADMAP.md`. Phases 1, 2, 3, 4, 5, and 6 are now fully functionally stubbed and architected.
2. Review `IDEAS.md` for potential architectural pivots (like a Rust rewrite of the FFmpeg engine) or frontend expansions.
3. The core framework is completely built. The final logical steps would involve replacing the analytics API stub with a production implementation and verifying credentials across all newly integrated publisher modules (TikTok, Instagram, Twitter).

## 2026-12-21 Loop Delta (VERIFIED: 124 passed, pushed 101acf4)
- Ducking passthrough: `GenerateRequest.global_music_volume_db` (clamped [-30,-6]) -> `run_pipeline_task` 6th arg -> `config["global_music_volume_db"]` override; `useDataFetch` + `App.jsx` send `duckingDb`; `openapi.json` regenerated from live app (keys include `global_music_volume_db`); `tests/test_api.py` gains passthrough + clamp tests plus 5-arg -> 6-arg assertion fixes (2 sites).
- Single surface: removed duplicate top quick-form/result banners from `App.jsx`; studio card is the one UI.
- Verified: `pytest tests/test_api.py` 30 passed; full suite 124 passed; `GET /status` 200 (`api_version 0.3.1`, `redis_connected False` — no broker running); route matrix via TestClient: `POST /generate` no-creds 401, `GET /tasks/blank` 400, `POST /orders` blank 400. Committed + pushed as `101acf4` on top of `origin/main` after rebase (remote doc commits preserved; other dirty files left unstaged).
- Edge CDP `:9222/json/list`: no Muse.ai tab and no project tab — only Borg (`127.0.0.1:3200` dashboard + ui-parity) and HyperNexus (`127.0.0.1:7779`) pages plus extension workers. No Muse.ai sweep posted; no tabs touched. Live `127.0.0.1:8000` not running (connection refused), so crawl used TestClient, not a live browser pass.

## Dual-agent QA pass (2026-12-21, live where possible)
- API live on `127.0.0.1:8000` (holder: pre-existing/another-session python, left untouched): `GET /status` 200 (`0.3.1`, `redis_connected False` — no Redis on this Windows box), `GET /docs` 200, `GET /openapi.json` 200, `POST /generate` without creds 401. Live contract includes `global_music_volume_db` and matches checked-in `openapi.json` — parity **verified** live.
- Dashboard live on `127.0.0.1:5173` (after `npm install`; 1 critical npm vuln noted): `GET /` 200. Server stopped afterward by PID (mine); its logs removed. No Redis anywhere, so Celery dispatch and queue-worker legs stay **unknown**; no destructive or billing paths exercised.
- Muse.ai internal-browser sweep + Gemini/ChatGPT critique: **blocked** — no Muse.ai tab in three `:9222` snapshots, and a fresh tab listing was refused by policy, so nothing was posted and no tabs were touched. Consensus leg remains **unknown**; steering stays with Robert per the ladder.

## Dashboard styling pass (2026-12-21, VERIFIED: 128 passed)
- Defect found by static audit: `App.jsx` used 16 dashboard classes with zero CSS rules anywhere (`main.jsx` loads no stylesheet at all) — the unified surface rendered unstyled. Fixed with `frontend/src/dashboard.css` (grid 3fr/2fr collapsing at 1024px, cards, forms, buttons, alerts, modal, dark-mode via shared vars), imported from `App.jsx`.
- Maintained test `tests/test_dashboard_css.py` (4 tests: file exists, import wired, every used class has a rule, breakpoint present) — green. Full suite: **128 passed**. `npm run build` clean (`built in 3.83s`). No white-label tenant mechanism exists (no `data-theme`/tenant selectors anywhere) — **reported** gap, not built unasked.
- Live dashboard re-probe (dev server, then stopped by PID): `/` 200 (second attempt; first hit optimizer bundling), `/src/dashboard.css` 200 — stylesheet serves live. Fresh `:9222` listing unavailable (headless approval + prior policy refusal), so the sweep still rests on three earlier snapshots: no Muse.ai tab, nothing posted, no tabs touched. Broker-down dispatch (`/orders`, `/generate` with creds, no Redis) hangs to client timeout with zero side effects — **verified** degraded path; read-only probes (`/auth/verify`, `/analytics`) unaffected.

## Affordance + E2E pass (2026-12-21 ~21:10 UTC, VERIFIED)
- Route manifest complete: SPA is single-route `/` (no router, sitemap, nav, sidebar, or footer anywhere); API has 7 routes + `/docs` + `/openapi.json`, all previously probed live.
- Control audit (static, full `App.jsx`): every button/select/input is wired — except two silent no-ops, now fixed: analytics Fetch and task Poll buttons disable with an explanatory tooltip when their id field is blank instead of doing nothing. `--bg-card` light default added (result panels were transparent in light mode).
- Playwright E2E headless vs live servers (vite auto-started, existing 8000 reused): **2 passed** — shell/cards render + branch click advances Scene 1→2. CSS coverage re-run: **4 passed**. No Muse.ai tab appears in any snapshot and listing stays unavailable, so the internal-browser sweep and Gemini/ChatGPT critique remain **blocked/unknown**; steering stays with Robert.

## Loop cycle (2026-12-21 late-UTC, STATIC-ONLY — shell blocked, nothing pushed)
- Shell refused setup (`windows_elevated setup_required`; time API also needed approval), so no git/test/build/server/CDP-write commands ran and no retry was attempted. All findings below are static (**reported**), not live-**verified**.
- Edge `:9222/json/list` via fetch: Muse.ai tab IS present (`(2) Chat — Bobbi`, `https://muse.ai/`). Posting a side-chat debate was still **blocked**: `agent-browser` needs Bash (blocked), and plain fetch of `https://muse.ai/` returns only the logged-out landing page — no thread context, nothing posted, no tabs touched. External web search (layering pattern: simple default surface, depth available but not promoted; unify around tasks) supports the current one-UI stance, but it is NOT a Muse.ai/Gemini/ChatGPT consensus. Steering stays with Robert.
- Gap extraction (static): `frontend/src/main.jsx` imports no stylesheet, so the `:root` vars in `frontend/src/index.css` never load while `dashboard.css` references them (`--border`, `--accent`, `--bg`, `--text-h`, `--shadow`, `--code-bg`, `--mono`); `tests/test_dashboard_css.py` only checks class-name coverage, not var resolution. `--text-muted` (2 uses in `App.jsx`) is defined nowhere. `frontend/src/App.css` (Vite template leftover) is imported nowhere — dead code. Analytics stays stub-flagged (`STUB_NOT_SIGNAL`, random metrics), publishers return stub IDs without creds, LLM falls back to mock without `OPENAI_API_KEY` — all must keep stub labels. Proposed P1: wire `index.css` import in `main.jsx` + define `--text-muted`; P2: remove or wire `App.css`. No source edits made this pass — left for a shell-healthy cycle with tests green first.
- Clock reading for the 29m budget is **unknown** (no working clock tool); no commit/push leg was attempted, so no budget gate was consumed. Working tree has only this `HANDOFF.md` entry uncommitted.

## P1 style-wiring fix (static, UNRUN — shell still blocked, nothing pushed)
- `frontend/src/main.jsx` now imports `./index.css`, so the `:root` vars (`--border`, `--accent`, `--bg`, `--text-h`, `--shadow`, `--code-bg`, `--mono`) resolve wherever `dashboard.css` references them.
- `--text-muted` defined in `frontend/src/index.css` light + dark `:root` (palette-consistent with `--text`); covers both `App.jsx` uses.
- `frontend/src/App.css` left unwired (dead Vite-template code, no class used by `App.jsx`); physical removal needs a shell-healthy pass (`git rm` + build check).
- `tests/test_dashboard_css.py` gains `test_main_imports_index_css` + `test_text_muted_defined` (6 tests total). Full suite after shell restore: **130 passed** (83.95s; only pre-existing slowapi deprecation warnings).

## Dual-agent E2E QA (2026-12-21, VERIFIED live where stated)
- Staged on unconflicting ports and torn down afterward: backend `127.0.0.1:8021` (dev creds per repo test convention), frontend `127.0.0.1:5190` (vite proxy temporarily retargeted 8000->8021, reverted after — diff confirms clean). Port 8000's holder is a foreign project (openapi 1.0.40, not ours) — untouched. My tab (t18) closed; all user tabs (t1-t11) intact; servers stopped by PID.
- Backend matrix **verified** live: `GET /status` 200 (`0.3.1`, `redis_connected False`), `/docs` 200, `/openapi.json` 200; `POST /generate` no-creds 401, bad-creds 401; `POST /auth/verify` no-creds 401, with-creds 200; `GET /tasks/blank` 400, `GET /tasks/<uuid>` 200 `UNKNOWN`; `POST /orders` blank 400. One valid-cred dispatch probe hung the single worker (kombu broker retry blocks the loop; `/status` went unresponsive until I killed my PID) — zero side effects, corroborates the known broker-down hang. UI submit deliberately not clicked (same proven pattern).
- Frontend crawl **verified** live (agent-browser, own tab): full surface renders; console clean (vite HMR chatter only), page errors empty; `eval` proves the P1 fix — `--text-muted` resolves `#6b6375`, card `#fff`, primary button accent. Branch click advances Scene 1->2; analytics fetch renders stub metrics; task poll renders `UNKNOWN` + backend-unreachable note; Poll/Fetch buttons stay disabled on blank ids.
- Muse.ai sweep **declined/blocked**: tab `(2) Chat — Bobbi` (t11) observed but thread context for this repo is unverifiable read-only, and posting into the live account is an external send without the required multi-model pass — left to Robert. No tabs touched.
- Triage: P0 none. P1 (pre-existing, corroborated): broker-down dispatch blocks the event loop — needs async dispatch or fail-fast broker check. P2 (open): dead `App.css` removal needs `git rm` + build check.

## P1 broker-hang fix (2026-12-21, VERIFIED: 132 passed, pushed)
- Root cause: with Redis down, `run_pipeline_task.delay()` / `transition_order_status.delay()` block the single event loop in kombu connection retries instead of raising — every route hangs, not just the dispatch call.
- Fix in `src/api_router.py`: new `_broker_reachable()` socket probe (0.5s timeout, same logic the `/status` check used — now refactored to share it); `POST /generate` and `POST /orders` return **503** before touching Celery. `openapi.json` regenerated from the live app (only the two 503 additions).
- Tests in `tests/test_api.py`: 9 dispatch tests now patch the helper True; the old broker-failure test (which asserted the bubble-up exception) rewritten to assert 503 + `delay` never called; new orders-503 test and helper-false-on-closed-port test. Full suite: **132 passed**.
- Muse.ai leg re-attempted read-only: tab `(2) Chat — Bobbi` (t11) confirmed present via fresh `:9222/json/list`, but repo thread context is unverifiable from tab metadata and the no-touch constraint rules out activation — no post made (external-send gate + unverifiable context), steering stays with Robert.
- Dependabot triage (reported): 1 critical on default branch (ID 11); deps are unpinned (`requirements.txt`, `frontend/package.json`), so the exact package needs the Dependabot console to identify — no blind bumps made.

## 503-live verification + dashboard crawl (2026-12-21, VERIFIED live)
- Re-staged backend `:8021` + frontend `:5190` (temp proxy retarget, reverted after — diff confirms only the pre-existing Phase-7 hunk). Both stopped by PID afterward; ports closed; QA browser closed; user tabs t1-t11 never touched.
- New 503 behavior **verified** live: `POST /generate` -> 503 (~1.1s), `POST /orders` -> 503 (~1.1s), `GET /status` -> 200 immediately after — loop stays responsive (previously all three hung). Server log confirms `503 Service Unavailable` on both dispatches, zero side effects.
- Dashboard crawl in an isolated local browser: surface renders; `eval` re-confirms the P1 CSS fix (`--text-muted #6b6375`, accent button). Page-error feed is clean for our origin; the single reported error (minified React #418 hydration, `muse.ai` chunks) and the `[muse]` userscript chatter belong to the user's live Muse.ai tab, not this repo — not caused by, and not actionable from, this project.
- Muse.ai debate: tab present (`(13) Chat — Bobbi`, unread count rising — user actively chatting there), but repo thread context remains unverifiable without activating the tab, which the no-touch constraint forbids; no post made (external-send gate). Draft prompt approach stays available: paste-ready text can be prepared for Robert on request.
- Triage: P0 none. P1 broker-hang now fixed and verified (this pass). P2: dead `App.css` removal; Dependabot critical still needs console identification.

Resume executing recommendations sequentially and autonomously based on the `ROADMAP.md`!