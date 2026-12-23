# TODO

## Immediate Action Items

### Code Refactoring & Logic Expansion
- [x] **Caption Generation**: Generate text subtitles (`.srt` files) natively alongside the TTS output to pass to YouTube, or bake them visually into the video feed.
- [x] **Canvas Layout Fix**: Update `video_engine.py` to enforce crop/resize metrics depending on `canvas_format` (portrait vs landscape) instead of relying on the source image size directly.
- [x] **Audio Mix Customization**: Abstract the hard-coded `0.15` and `0.12` ducking volumes into a mathematically sound decibel attenuation curve to prevent peaking.

### Testing & Quality Assurance
- [x] **Integration Tests**: Expand `tests/` with a full mock run of the `main.py` entrypoint.
- [x] **Asset Validation Check**: Ensure image bounds/aspect ratios are verified during the `config.py` schema checks.
- [x] **Linting & Formatting**: Integrate `flake8` or `black` for standardized codebase formatting and PEP8 adherence.

### CI/CD & Orchestration (Near-Term)
- [x] **GitHub Actions Setup**: Create `.github/workflows/tests.yml` to automatically run `pytest` upon PRs.
- [x] **Logging Hooks**: Replace standard `print()` statements throughout the engines with the Python `logging` module. Configure different log levels (INFO, DEBUG, ERROR) to pipe logs to file storage or DataDog.
- [x] **Containerization**: Create an initial `Dockerfile` setting up Python 3.12, system dependencies (like FFmpeg headers), and copying `src/` to ensure isolated execution runs.

### Documentation Governance
- [x] Initialize `VISION.md` to break down the user-satisfaction design per the autonomy directive.
- [x] Initialize `DEPLOY.md` outlining API key procurement for local environments.
- [x] Initialize `CHANGELOG.md` to track global version string increments.

### Tier-1 Parity Fixes (2026-12-21 loop)
- [x] **Ducking passthrough**: dashboard slider now reaches `POST /generate` (`global_music_volume_db`), validated/clamped `[-30, -6]`, forwarded through Celery override into FFmpeg mix.
- [x] **Single unified surface**: removed duplicate top quick-form; dashboard studio card is the one UI (result/error states live in-card).
- [x] Initialize `IDEAS.md` for aggressive pivots and feature expansion tracking.
- [x] Initialize `MEMORY.md` for ongoing internal architectural observations.

### Loop 2026-12-22 (STATIC-ONLY — reported, not live-verified; shell blocked)
- [x] Static audit (reported): `src/config.py` schema requires `global_music_volume_db`; `src/worker.py` 6-arg task preserves ducking clamp; `src/ffmpeg_engine.py` applies `volume {db}dB` + `amix duration=first`; `openapi.json` carries ducking field; Vite proxy preserves Phase-7 token; `InteractivePlayer.jsx` branch-click path intact.
- [x] Tier-1 static sweep (reported): `src/audio_engine.py` SRT helpers intact; `src/ingestion_engine.py` Wikipedia extract + 404 handling; `src/youtube_publisher.py` private-by-default resumable upload; `src/image_engine.py` canvas-size fan-out; `src/llm_engine.py` labeled mock fallback; `src/tray_icon.py` POSIX-only Quit-All with explicit error; publishers return labeled stub IDs; `tests/test_api.py` 503 fail-fast asserts `delay` never called; `frontend/e2e.spec.cjs` shell + branch-click coverage.
- [x] P2 dead code: removed unwired `frontend/src/App.css` via `git rm` (verified: zero imports; `tests/test_dashboard_css.py` 6 passed; `vite build` green in 32.2s; full suite 132 passed; pushed `6c91cf2`).
- [ ] Dependabot critical ID 11: identify exact package in console; deps unpinned so no blind bumps (reported).
- [ ] Keep stub labels: analytics `STUB_NOT_SIGNAL` random metrics, publisher stub IDs without creds, LLM mock fallback without `OPENAI_API_KEY` (reported static).
- [ ] White-label tenants: no `data-theme`/tenant mechanism exists — reported gap, not built unasked.

### Loop Tier-1 gap extraction (implemented UNRUN — needs shell-healthy pytest before push)
- [x] `transition_duration` plumbed end-to-end: `SCHEMA` nullable key + `VideoScript` 0.0 default + mock fallback 0.0 + `GenerateRequest` clamp `[0,2]` + `run_pipeline_task` 7th arg + `useDataFetch` forward + dashboard slider 0–2s + `openapi.json` hand-edit + 2 new API tests + 4 delay asserts updated to 7 args. Default 0 = concat (behavior preserved when unset).
- [x] Canvas-aware SD images wired: `worker.py` + `main.py` pass primary `canvas_format` (landscape-first) into prompt composer + SD call; FFmpeg per-format scale/crop unchanged.
- [x] `/submit` dummy route: kept, labeled test-only contract probe in router comment; `openapi.json` + `tests/test_api.py` coverage unchanged.
- [x] Ingestion scope: `ROADMAP.md` Phase 3 narrowed to Wikipedia-only; Open Library fallback moved to `IDEAS.md` future work.
- [ ] Real-service legs stay stub-labeled (needs creds/keys, not built unasked): analytics `STUB_NOT_SIGNAL` random metrics, TikTok/Instagram/X stub IDs without creds, LLM mock fallback without `OPENAI_API_KEY`, SD endpoint `127.0.0.1:7860` unreachable here.

### Loop 2026-12-21 parity re-verify (file-tools only — verified static; live legs reported/unknown, shell blocked)
- [x] Verified static: single unified dashboard surface; ducking slider `[-30,-6]` + transition slider `0-2s` wired `App.jsx` -> `useDataFetch` -> `POST /generate`; task Poll + analytics Fetch disable with tooltips on blank ids; auth Verify + Close wired; tray guide is a code command; `--bg-card` light default + dark override; `dashboard-grid` collapses at 1024px; no dead links/silent no-ops found.
- [x] Verified static: `_broker_reachable` 503 fail-fast on `/generate` + `/orders`; ducking/transition clamps in `api_router.py` + `worker.py`; `STUB_NOT_SIGNAL` + stub IDs + mock fallback labels intact; secrets placeholders only.
- [ ] Reported/unknown (shell blocked, no retry): full pytest/build, live route crawl with telemetry, Muse.ai sweep + multi-model consensus, push outcome. No commit/push (ladder: checks could not run).

### Loop 2026-12-21 cont. — route manifest + Muse read-only (file-tools; shell blocked, nothing pushed)
- [x] Verified static: API 7 routes + `/docs` + `/openapi.json`; SPA single `/`; all controls wired; ducking/transition chain intact; secrets placeholders only.
- [x] Verified read-only: Edge `:9222/json/list` 200, `Muse` tab present, no activation/post (external-send gate).
- [ ] Unknown/blocked: clock elapsed (no shell clock), pytest/build, live crawl, Muse.ai debate + consensus, push. Queued until host recovers.
- [x] Live QA read-only this pass: Edge 200 (Muse present, no post); `:8000`/`:5173` refused, servers not started; shell + clock blockers recorded in `HANDOFF.md`.

### Loop 2026-12-22 (/loop 29m — shell recovered via escalation, 135 passed)
- [x] Context restore: `VISION/MEMORY/ROADMAP/TODO/DEPLOY/HANDOFF/CHANGELOG/IDEAS/README/TEST_GAPS` read; secrets sweep placeholders only (`local_dev_password`, `your_secure_password`, `API_PASSWORD` refs, `client_secrets.json`/`token.json` notes) — nothing copied, no rotation.
- [x] Git sanitization: `main` in sync with `origin/main` (0/0); no submodules (no `.gitmodules`); two feat branches 78/106 behind (stale ancestors of merged Protocol #281, nothing to merge); only `HANDOFF.md` modified + untracked relay/report scratch files.
- [x] Full suite: **135 passed** (slowapi Python 3.16 deprecation warnings only) — Tier-1 `transition_duration` 7-arg chain + canvas-aware SD + ducking clamp now **verified run**, not UNRUN.
- [x] Edge `:9222/json/list` read-only: 34 targets; `Chat — Bobbi` (`https://muse.ai/`) present; no activation/post (external-send gate + unverifiable thread context); multi-model consensus **unknown**, steering stays with Robert.
- [x] Live route matrix on `:8021` (staged uvicorn, then terminated; TimeWait only, no listener/jobs): `GET /status` 200 (`0.3.1`, `redis_connected False`); `POST /generate` no-creds 401, with-creds 503 fail-fast; `GET /tasks/%20` 400; `POST /orders` blank 400. `npm run build` green (9.93s). Commit/push `HANDOFF.md` + `TODO.md` only; untracked scratch files left in place.

### Loop 2026-12-22 cont. — exhaustive CDP E2E (owned tab, dual-pass) + h1 fix (verified, push pending)
- [x] Dual-pass CDP crawl via `websocket-client` against staged `:8021` + vite `:5191` (isolated ports; user `:5190` tab untouched): own tab opened/navigated/closed, Runtime+Log+Network+Page listeners, both servers terminated after. Pass 1: full inventory (20 controls), analytics fetch + task poll executed, Poll/Fetch verified disabled on blank ids; console/page/network errors all empty; zero 4xx/5xx on own origin. Pass 2: branch button (`Left Ventricle`) clicked, `[QA-AUDIT-TEST]` topic submitted through the real Generate path (503, zero side effects), zero console/page errors.
- [x] Visual defect found + fixed (P1→done): h1 `56px` wrapped lines overlapped — `:root` percentage line-height computes to px and is inherited fixed. Fix: `line-height: 112%` on `h1` (`index.css`); verified pixel-clean in post-fix screenshot. Regression test `test_h1_has_own_line_height` added (`test_dashboard_css.py` 7 passed).
- [x] Gates: full suite **136 passed**; `vite build` green (2.42s). `vite.config.js` proxy retarget reverted (`:8021`→`:8000`, diff clean); QA scratch scripts deleted from repo (evidence kept under `$env:TEMP`).
- [ ] Muse.ai internal-browser sweep + Gemini/ChatGPT consensus: still blocked — posting into the live account tab is an external send without the required 2+ model unanimous pass, and repo thread context is unverifiable read-only. Steering stays with Robert.

### Loop 2026-12-22 cont. — file-tools gap audit + QA manifest (shell blocked, nothing pushed)
- [x] QA route manifest (reported static from `src/api_router.py` 7 `@app` decorators): `POST /generate` (401/503 fail-fast), `GET /status` (unauth version + `redis_connected`), `POST /auth/verify`, `POST /submit` (test-only probe), `GET /analytics/{project_id}`, `POST /orders` (503 fail-fast), `GET /tasks/{task_id}` (`UNKNOWN` on broker trouble) + `/docs` + `/openapi.json`; SPA single `/` with studio / branching player / task tracker / analytics / orders / tray / auth modal (all controls wired by `App.jsx` read).
- [x] VISION gap audit (reported static): autonomy chain intact (`worker.py` 7-arg ingest→LLM→images→TTS→FFmpeg→upload); Wikipedia-only accuracy holds (`ingestion_engine.py` REST + 404); engagement holds (ducking `[-30,-6]`, `xfade`/`acrossfade`, Ken Burns `zoompan` + SRT burn-in); accessibility partial (SRT helpers present, `lang="en"` default only — multi-language TTS remains future work); real-service legs stay stub-labeled (analytics `STUB_NOT_SIGNAL`, publisher stub IDs, LLM mock fallback).
- [x] Secrets sweep (reported static): placeholders/location notes only; nothing copied, no rotation. No commit/push (ladder: checks could not run).

### Loop terminal blocker — shell + fetch refused, live legs queued (file-tools only, nothing pushed)
- [x] Terminal blocker recorded in `HANDOFF.md`: shell never started, fetch denied, no retry; static QA manifest + VISION audit preserved; no commit/push, deploy, send, billing, or credential moves.
- [ ] Recovery (Robert, shell-healthy repo root): `python -m pytest tests/ -q`; `npm --prefix frontend run build`; stage `:8021`/`:5191`, read-only `:9222/json/list`, Muse.ai only within ladder; push only on green.

### Loop 2026-12-22 /loop 29m — escalated shell, 136 passed + vite green (this pass)
- [x] Full suite verified: `pytest tests/ -q` **136 passed** (73.61s, slowapi warnings only); `vite build` green (8.20s); Tier-1 ducking/transition chains verified via search; no source edits (docs-only delta).
- [x] Edge `:9222/json/list` 200 read-only: `Chat — Bobbi` thread `841f6c0d` present; no activation/post (external-send gate); consensus unknown, steering stays with Robert; secrets placeholders only.
- [x] Triage: P0 none; P1 none open; P2 Dependabot ID 11, white-label gap. Commit/push `HANDOFF.md` + `TODO.md` only; untracked relay/report scratch files left in place.

### Loop 2026-12-22 /loop 29m — full pass verified (136 + build + 10/10 matrix)
- [x] `pytest tests/ -q` **136 passed**; `vite build` green (20.11s); TestClient matrix 10/10 (401/503/400 fail-fast paths, zero side effects); docs-only delta.
- [x] P2 dead `App.css`: confirmed removed from `frontend/src` — closed. Remaining P2s: Dependabot ID 11, white-label gap.
- [ ] Muse.ai internal-browser sweep + multi-model consensus: still blocked (no post without 2-model pass + Robert go-ahead). Steering stays with Robert.

### Loop 2026-12-22 /loop 29m — Edge CDP E2E leg closed (isolated ports, verified)
- [x] Backend matrix 16/16 live on staged `:8021` (dev creds, dead broker by design; stopped after; log corroborates): status/docs/openapi 200, generate 401/503/401/503 (QA payload + clamp probe), auth 401/200, submit 200, analytics 200/400, orders 400/503, tasks 400/200 UNKNOWN. Zero side effects.
- [x] Dashboard 6/6 live on staged `:5191` (proxy retarget reverted; stopped after): `/` + both stylesheets + proxied `/api/status|analytics|tasks` 200. Branch-click reported (rests on prior verified 2/2). Edge list read-only (no Muse tab this snapshot; no activation/post). CDP listeners unavailable — telemetry via server log + HTTP probes.
- [x] Triage: P0 none; P1 none open; P2 Dependabot ID 11, white-label gap. Docs-only delta; commit/push `HANDOFF.md` + `TODO.md` only.

### Loop 2026-12-22 /loop 29m — shell-blocked static + Edge read-only (nothing pushed)
- [x] Verified static: 7 API routes; ducking/transition chains hold; `VERSION.md` 0.3.1; zero `App.css` hits (P2 holds); no `data-theme` in `frontend/src` (white-label gap); secrets placeholders only.
- [x] Verified read-only: Edge `:9222/json/list` 200; `Chat — Bobbi` present; no activation/post (external-send gate).
- [ ] Blocked: pytest/build/live crawl, Muse.ai sweep + consensus, push — pending shell recovery. P0 none; P1 none open; P2 Dependabot ID 11, white-label gap.

### Loop /loop 29m docs-sync close-out (file-tools only)
- [x] Verified static: `_broker_reachable` + ducking in `api_router.py`; `transition_duration` end-to-end; zero `App.css`/`data-theme` hits in `frontend/src`.
- [x] Docs synced: `HANDOFF.md` close-out with verified-vs-reported labels; `ROADMAP.md`/`CHANGELOG.md` unchanged (no behavior change, no version bump).
- [ ] Recovery (shell-healthy): `python -m pytest tests/ -q`; `npm --prefix frontend run build`; staged `:8021`/vite probes; read-only `:9222/json/list`; `git add HANDOFF.md TODO.md` + versioned commit + push. Muse.ai sweep gated (2-model pass + Robert go-ahead).

### Loop 2026-12-22 /loop 29m — escalated shell, 136 + build verified (this pass)
- [x] `pytest tests/ -q` **136 passed** (59.52s, exit 0); `vite build` green (6.83s); chains hold via search; zero `App.css` hits; no `data-theme` (white-label gap); secrets placeholders only.
- [x] Edge read-only: 120 targets, no Muse tab this snapshot; no activation/post. Consensus unknown; steering stays with Robert.
- [ ] Push `HANDOFF.md` + `TODO.md` only (docs-only delta). P0 none; P1 none open; P2 Dependabot ID 11, white-label gap.

### Loop 2026-12-22 /loop 29m — shell blocked, static + Edge read-only (nothing pushed)
- [x] Verified static: `_broker_reachable` 5 hits + 7 routes in `src/api_router.py`; ducking/transition chains hold; zero `App.css` hits; zero `data-theme` in `frontend/src`; `STUB_NOT_SIGNAL` in `analytics_engine.py`; secrets placeholders only.
- [x] Verified read-only: Edge `:9222/json/list` 200 (~164KB); no `muse.ai` in sampled slices; no activation/post (external-send gate). Consensus unknown.
- [ ] Blocked: pytest/build/live crawl/push pending shell recovery. P0 none; P1 none open; P2 Dependabot ID 11, white-label gap.

### Loop Tier-1 close-out — extended file-tools audit (shell-gated legs pending)
- [x] Verified static: ingestion Wikipedia-only (`fetch_wikipedia_summary` + 404 `ValueError`); LLM mock fallback labeled (`OPENAI_API_KEY` missing path); image canvas fan-out (`landscape 1920x1080` else portrait); audio SRT helpers intact; tray POSIX-only loud error (`pgrep` missing path); YouTube private-by-default resumable upload; TikTok/IG/X stub IDs without creds; analytics `STUB_NOT_SIGNAL` random metrics.
- [x] Verified static: API 7 routes + `/docs` + `/openapi.json`; `/generate` + `/orders` 503 fail-fast; `/status` unauth + `redis_connected`; `/submit` test-only probe; `/analytics` stub-backed; `/tasks` `UNKNOWN` on broker trouble. Ducking clamp `[-30,-6]` + transition clamp in `api_router.py`/`worker.py`; `useDataFetch` forwards both fields.
- [ ] Shell-gated: pytest, vite build, staged `:8021`/vite probes, Edge read-only re-snapshot, versioned commit + push. Muse.ai posts stay gated (no external send).

### Loop 2026-12-22 /loop 29m — escalated shell, 136 + build + Edge read-only (this pass)
- [x] `pytest tests/ -q` **136 passed** (86.87s, slowapi-py3.15 warnings only); `vite build` green (4.46s); `main` in sync with `origin/main` (0/0); no submodules; stale feat branches named, nothing merged/dropped.
- [x] Edge `:9222/json/list` read-only: 129 targets; `Muse` (`https://muse.ai/`) present; no activation/post (external-send gate). Consensus unknown; steering stays with Robert.
- [x] Gaps hold: zero `App.css` hits (P2 closed); no `data-theme` (white-label P2); `STUB_NOT_SIGNAL` intact; secrets placeholders only. Staged `:8021` Start-Job probe refused (no listener); live matrix stays queued, no false-green — behavior rests on 136-passed suite. Docs-only delta.
- [ ] Push `HANDOFF.md` + `TODO.md` only. P0 none; P1 none open; P2 Dependabot ID 11, white-label gap.

### Loop E2E follow-up — :8021 diagnosis + in-process matrix (this pass)
- [x] Diagnosis: socket bind `:8021` ok (sandbox allows listeners); `src.api_router` imports clean; uvicorn never listens under `Start-Job` (60s, empty log) or `Start-Process` (44s, empty logs); own PID killed, `PORT-FREE` confirmed, no orphans.
- [x] In-process matrix (TestClient, real app, zero side effects): `/status` 200, `/docs` 200, `/openapi.json` 200, `/generate` 401/503, `/auth/verify` 200, `/tasks/%20` 401 no-creds, `/orders` blank 422, `/analytics` 200 stub, `/submit` 401 no-creds. Socket-level HTTP stays blocked — not claimed green.
- [x] Muse.ai read-only (129 targets, `Muse` present, no post — external-send gate); consensus unknown, steering with Robert.
- [ ] Push `HANDOFF.md` + `TODO.md` only. P0 none; P1 none open; P2 Dependabot ID 11, white-label gap.

### Loop 2026-12-22 /loop 29m — static re-verify + live refused (this pass)
- [x] Verified static: `src/config.py` SCHEMA keys; `ffmpeg_engine` `xfade`/`acrossfade` + `volume {dB}dB`; `audio_engine` WordBoundary→SRT; `ingestion_engine` 404 `ValueError`; `youtube_publisher` private-by-default; `image_engine` canvas fan-out; `worker.py` 7-arg + clamps; `api_router` 7 routes + `_broker_reachable` + `/submit` test-only label; `App.jsx` blank-id tooltips; `VERSION.md` 0.3.1 single-source.
- [x] Live refused: `muse.powershell` still `windows_elevated setup_required` (no retry per tool guidance); `web_fetch http://127.0.0.1:9222/json/list` refused 10061 — no Edge crawl, no Muse.ai post (external-send gate). No pytest/build/commit/push (ladder: checks could not run).
- [ ] Recovery (Robert, shell-healthy): `pytest`, `vite build`, staged `:8021` probes, read-only `:9222`, versioned push. P0 none; P1 none open; P2 Dependabot ID 11, white-label gap.

### Loop 2026-12-22 /loop 29m — Edge route-manifest crawl live (this pass)
- [x] Clock: now 21:05 UTC, last push 21:03 UTC — ~2m elapsed, ~27m remaining in 29m box.
- [x] Live verified: `pytest` 136 passed (49.82s); staged `:8021` socket matrix 9/9 (`/status` `/docs` `/openapi.json` `/analytics` `/tasks` 200, `/auth/verify` `/submit` 200, `/generate` 503 fail-fast, `/orders` blank 400); Edge `:9222` 200 read-only (6 targets, no Muse tab, no post); `App.jsx` 20+ controls all wired (forms/inputs/selects/buttons + tooltips).
- [ ] Muse.ai sweep stays gated (no thread context + external-send gate). P0 none; P1 none open; P2 Dependabot ID 11, white-label gap.

### Loop 2026-12-22 /loop 29m — extended E2E (this pass)
- [x] Clock 21:14 UTC (~11m elapsed, ~18m left). API restaged `:8021` 4/4 live: `/status` 200, `/generate` clamp-probe 503 fail-fast, empty-topic 503 (broker check first), `/tasks/blank-id` 200 UNKNOWN. Prior 9/9 + 136-passed preserved (no source touched).
- [x] Edge `:9222` 200 read-only (6 targets, no Muse tab, no post). Dist on disk verified (`index.html` + css/js); staged `:5191` serve failed twice (npm-preview PID gone + `http.server` probe fail, ports free after, no orphans) — recorded blocked, not green.
- [ ] Muse.ai sweep gated. P0 none; P1 none open; P2 Dependabot ID 11, white-label gap.

### Loop 2026-12-22 /loop 29m — shell-blocked static close-out, Edge refused (this pass)
- [x] Verified static: 7 `@app` routes; ducking `[-30,-6]` + transition `[0,2]` + `_broker_reachable` 503; `worker.py` 7-arg + clamps + canvas-aware SD; `useDataFetch` forwards both fields; zero `App.css` hits (P2 holds); zero `data-theme` (white-label gap, not built unasked); `STUB_NOT_SIGNAL` intact; Poll/Fetch disabled + tooltips on blank ids; secrets placeholders only.
- [x] Verified via `web_fetch`: Edge `:9222/json/list` refused (os 10061) — no crawl, no Muse.ai attach, no tabs touched. No shell, so no pytest/build/staged servers/push; prior 136-passed stays reported.
- [ ] Blocked: pytest/build/live crawl, Muse.ai sweep + consensus, push — pending shell recovery. P0 none; P1 none open; P2 Dependabot ID 11, white-label gap. Portfolio: Tier 1 core intact, Tier 2 dashboard/API intact, Tier 3 warm.

### Loop 2026-12-22 /loop 29m — shell terminal-failed, Edge read-only 3-target (this pass, file-tools only)
- [x] Verified static via search: 7 `@app` routes in `src/api_router.py`; `GenerateRequest` ducking + transition fields + clamps; `_broker_reachable` 503; `worker.py` 7-arg (`topic,skip_upload,style_preset,canvas_format,platforms,ducking,transition`) + clamps + canvas-aware SD; `config.py` SCHEMA keys; `useDataFetch` forwards both fields + token; `App.jsx` sliders wired; zero `App.css` hits in `frontend/src` (P2 holds); zero `data-theme` (white-label gap, not built unasked); secrets placeholders only — nothing copied.
- [x] Verified read-only via `web_fetch`: Edge `:9222/json/list` 200 (1461 bytes, 3 targets: `frontend http://127.0.0.1:4173/`, `edge://sync-confirmation-dialog/`, `about:blank`) — no `muse.ai` tab this snapshot; no activation/post (external-send gate); consensus unknown, steering stays with Robert. Shell `muse.powershell` terminal-failed before start (`sandbox enforcement unavailable`), no retry — no pytest/build/git/server/push ran; prior 136-passed stays reported.
- [ ] Blocked: pytest/build/live crawl, Muse.ai sweep + consensus, push — pending shell recovery. P0 none; P1 none open; P2 Dependabot ID 11, white-label gap. No commit/push (ladder: checks could not run). No deploys/sends, no billing/credential moves.

### Loop retry — shell still terminal-failed, Edge 3-target unchanged (file-tools only)
- [x] Shell re-probe terminal-failed before start (`sandbox enforcement unavailable`), no retry; no pytest/build/push ran. Static re-check: 7 `@app` routes + ducking/transition/`_broker_reachable` chains hold; prior 136-passed stays reported.
- [x] Edge `:9222/json/list` 200 cache hit (same 3 targets, no `muse.ai` tab); no activation/post; consensus unknown, steering stays with Robert.
- [ ] Still blocked: shell recovery, live pytest/build/crawl, commit + push of this docs delta. P0 none; P1 none open; P2 Dependabot ID 11, white-label gap.

### Loop 2026-12-22 — shell recovered via escalation, full green (this pass)
- [x] Verified run: `pytest tests/ -q` **136 passed** (118s, slowapi warnings only); `npm --prefix frontend run build` green (19 modules, 6.5s). Git: `main` in sync with `origin/main`; no submodules; both feat branches 0 ahead (nothing stranded); diff is docs-only (`HANDOFF.md` + `TODO.md`).
- [x] Verified live on staged `:8021` (dev creds, dead broker, stopped by PID, zero side effects): `status`/`docs`/`openapi.json` 200, `tasks/%20` 400, `generate` QA payload 503 fail-fast, `analytics/QA-AUDIT-TEST` 200 stub, `submit` 200, `orders` minimal-body 422 (validation before Celery; blank-id 400 covered by suite). `frontend/dist` present (`index.html` + css/js).
- [x] Verified read-only: Edge `:9222/json/list` 200 (5 targets: Copilot, `about:blank`, sync dialog, 2 service workers); no `muse.ai` tab this snapshot; no activation/post (external-send gate); consensus unknown, steering stays with Robert.
- [ ] Commit + push `HANDOFF.md` + `TODO.md` only (checks green per ladder). P0 none; P1 none open; P2 Dependabot ID 11, white-label gap. No deploys/sends, no billing/credential moves.

### Loop 2026-12-22 /loop 29m — shell terminal-failed, Edge refused (this pass, file-tools only)
- [x] Verified static: 7 `@app` routes; ducking `[-30,-6]` + transition `[0,2]` + `_broker_reachable` 503; `worker.py` 7-arg + clamps; `useDataFetch` forwards both fields; `main.jsx` imports `index.css`; zero `App.css` hits (P2 removal holds); zero `data-theme` (white-label gap); `STUB_NOT_SIGNAL` intact; secrets placeholders only.
- [x] Edge `:9222/json/list` refused (os 10061) — no CDP crawl, no Muse.ai attach, no tabs touched. Shell `muse.powershell` terminal-failed before start — no pytest/build/push ran.
- [ ] Blocked: shell recovery, live pytest/build/crawl, commit + push of this docs delta. P0 none; P1 none open; P2 Dependabot ID 11, white-label gap.

### Loop 2026-12-22 /loop 29m — shell blocked, Edge refused (this pass, file-tools only)
- [x] Verified static: 7 `@app` routes (`/generate` 503 fail-fast, `/status` unauth, `/auth/verify`, `/submit` test-only probe, `/analytics/{id}`, `/orders` 503 fail-fast, `/tasks/{id}` UNKNOWN-safe) + `/docs` + `/openapi.json`; `GenerateRequest` ducking `[-30,-6]` + transition `[0,2]` + `_broker_reachable` (def + 4 call sites); `worker.py` 7-arg + clamps + canvas-aware SD; `config.py` SCHEMA keys; `ffmpeg_engine.py` `xfade`/`acrossfade`; `main.jsx` imports `index.css`; `App.jsx`/`useDataFetch` forward both fields; zero `App.css` file hits (P2 holds); zero `data-theme` (white-label gap, not built unasked); `STUB_NOT_SIGNAL` intact; secrets placeholders only — nothing copied.
- [x] Edge `:9222/json/list` refused (os 10061 via `web_fetch`) — no CDP crawl, no Muse.ai attach/post (external-send gate), no tabs touched; consensus unknown, steering stays with Robert. Shell `muse.powershell` terminal-failed before start (`sandbox enforcement unavailable`), no retry — no pytest/build/push ran; prior 136-passed stays reported.
- [ ] Blocked: shell recovery, live pytest/build/crawl, commit + push of this docs delta. P0 none; P1 none open; P2 Dependabot ID 11, white-label gap.

### Loop 2026-12-23 /loop 29m — shell + Edge blocked (file-tools only, nothing pushed)
- [x] Verified static: 7 `@app` routes; `_broker_reachable` def + 4 call sites; ducking `[-30,-6]` + transition `[0,2]`; `worker.py` 7-arg + clamps + canvas-aware SD; zero `App.css` hits (P2 removal holds); zero `data-theme` (white-label gap, not built unasked); `STUB_NOT_SIGNAL` intact; secrets placeholders only — nothing copied.
- [x] Verified blocked: shell never started (`sandbox enforcement unavailable`), Edge `:9222` refused (os 10061) — no pytest/build/crawl/push ran; prior 136-passed stays reported. No tabs touched, no post (external-send gate); consensus unknown, steering stays with Robert.
- [ ] Blocked: shell recovery, live pytest/build/crawl, commit + push of this docs delta. P0 none; P1 none open; P2 Dependabot ID 11, white-label gap.

### Loop 2026-12-23 /loop 29m — file-tools re-verify (this pass, nothing pushed)
- [x] Shell blocked + Edge refused; static holds (7 routes, ducking/transition, 7-arg worker, zero App.css, zero data-theme, STUB intact). Prior 136-passed reported.
- [ ] Blocked: shell recovery, live pytest/build/crawl, versioned push. P0 none; P1 none open; P2 Dependabot ID 11, white-label gap.

### Loop 2026-12-23 /loop 29m — docs-governance close-out (file-tools only, nothing pushed)
- [x] Verified static this pass: 7 `@app` routes in `src/api_router.py`; `GenerateRequest` ducking + transition fields + clamps; `_broker_reachable` 503; `worker.py` 7-arg + clamps + canvas-aware SD; `STUB_NOT_SIGNAL` in `src/analytics_engine.py`; zero `data-theme` in `frontend/src`; zero `App.css` hits; secrets env-reads/location-notes only (`API_PASSWORD`, `OPENAI_API_KEY`, `TWITTER_API_KEY`, `client_secrets.json`/`token.json`) — nothing copied.
- [x] Verified blocked: `muse.powershell` never started (`sandbox enforcement unavailable`); `web_fetch` Edge `:9222/json/list` refused (os 10061) — no pytest/build/crawl/push ran; prior 136-passed stays reported. No tabs touched, no post; consensus unknown, steering stays with Robert.
- [ ] Blocked: shell recovery, live pytest/build/crawl, versioned push of `HANDOFF.md` + `TODO.md`. P0 none; P1 none open; P2 Dependabot ID 11, white-label gap.

### Loop 2026-12-23 file-tools docs sync (nothing pushed)
- [x] Verified static: 7 app routes; ducking [-30,-6] + transition [0,2] + broker 503; worker 7-arg + clamps + canvas-aware SD; dashboard sliders + useDataFetch forward both fields; zero App.css hits; zero data-theme; STUB intact; secrets placeholders only.
- [x] Verified blocked: shell never started; Edge :9222 refused (os 10061). No pytest/build/crawl/push; prior 136-passed reported. No tabs touched, no post; consensus unknown.
- [ ] Blocked: shell recovery, live pytest/build/crawl, versioned push. P0 none; P1 none open; P2 Dependabot ID 11, white-label gap.

### Loop 2026-12-23 /loop 29m — escalated shell, 136 passed + build green (this pass)
- [x] Verified run: `pytest tests/ -q` **136 passed** (102.83s, slowapi warnings only); `vite build` green (1.79s, 19 modules); in-process matrix `/status` 200 (`0.3.1`, `redis_connected False`), `/docs` 200, `/openapi.json` 200, `/generate` no-creds 401, zero side effects.
- [x] Verified static: ducking `[-30,-6]` + transition `[0,2]` + `_broker_reachable` 503; `worker.py` 7-arg + clamps + canvas-aware SD; `App.jsx` sliders + `useDataFetch` forward both fields; zero `App.css` hits; zero `data-theme` (white-label gap, not built unasked); `STUB_NOT_SIGNAL` intact; secrets placeholders only — nothing copied.
- [x] Edge `:9222/json/list` refused (empty curl + `web_fetch` os 10061) — no CDP crawl, no Muse.ai attach/post (external-send gate); consensus unknown, steering stays with Robert. Git: `main` in sync with `origin/main`; no submodules; untracked relay/report scratch files left in place.
- [ ] Commit + push `HANDOFF.md` + `TODO.md` only (checks green per ladder). P0 none; P1 none open; P2 Dependabot ID 11, white-label gap. No deploys/sends, no billing/credential moves.
