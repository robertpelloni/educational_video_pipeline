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
