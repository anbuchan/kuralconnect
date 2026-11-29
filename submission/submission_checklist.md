# KuralConnect — Hackathon Submission Checklist

| Requirement | Status | Notes |
|---|---|---|
| Core application built with FastAPI + SQLite + Web Speech API | **COMPLETE** | Verified locally across all endpoints and UI workflows. |
| Deterministic fallback mode (zero API keys / `.env` optional) | **COMPLETE** | Verified in `app/nlp_parser.py` and `app/sales_assistant.py`. |
| 8 original transparent SVG character assets + market hero scene | **COMPLETE** | Verified HTTP `200` and browser rendering across all 9 SVGs. |
| Responsive UI & Visual QA (`1920px`, `1440px`, `390px`) | **COMPLETE** | Verified zero console errors and zero horizontal overflow. |
| Automated pytest test suite (`tests/test_kuralconnect.py`) | **COMPLETE** | 13/13 tests passing. |
| `submission/pitch_deck.pdf` (6 slides) | **COMPLETE** | Generated via `submission/generate_pitch_deck.py`. |
| `submission/demo_script.md` (3-minute demo guide) | **COMPLETE** | Timestamps, live actions, and narration included. |
| `submission/architecture.md` | **COMPLETE** | Accurate documentation of implemented stack & workflows. |
| `submission/final_test_report.md` | **COMPLETE** | Exact commands, counts, and honest limitations recorded. |
| `submission/submission_checklist.md` | **COMPLETE** | This tracking checklist. |
| Public GitHub repository (`https://github.com/anbuchan/kuralconnect`) | **PENDING / MANUAL ACTION REQUIRED** | Verified `gh` CLI is not installed and no GitHub credentials are cached on this machine; requires user authentication to create/push repo. |
| Docker container run (`docker compose up --build`) | **MANUAL ACTION REQUIRED** | `Dockerfile` and `docker-compose.yml` are ready, but Docker is not installed on this Windows host to run the build locally. |
| Recorded YouTube demonstration video URL | **MANUAL ACTION REQUIRED** | Record <= 3-minute walkthrough using `submission/demo_script.md` and submit link on the portal. |
| Optional live cloud deployment URL | **MANUAL ACTION REQUIRED** | Optional; deploy container if desired and verify `GET /health`. |
