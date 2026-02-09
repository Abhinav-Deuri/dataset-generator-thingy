# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-02-08)

**Core value:** Collect and organize student engagement data mapped to CLOs so faculty have clear visibility into how students interact with course material
**Current focus:** Phase 3 - Assessment Generation

## Current Position

Phase: 3 of 5 (Assessment Generation) - IN PROGRESS
Plan: 1 of 3 in Phase 3
Status: Phase 3 in progress
Last activity: 2026-02-09 — Completed 03-01-PLAN.md

Progress: [██████░░░░] 60%

## Performance Metrics

**Velocity:**
- Total plans completed: 6
- Average duration: ~1.5 min/plan
- Total execution time: ~9 min

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 1. Plugin Infrastructure + API Security | 2/2 | Complete | - |
| 2. Engagement Data Pipeline | 3/3 | Complete | ~2 min |
| 3. Assessment Generation | 1/3 | In Progress | 2 min |

**Recent Trend:**
- Last 5 plans: 01-02 (API security), 02-01 (engagement ingestion), 02-02 (Moodle observers), 02-03 (query/time-on-task), 03-01 (classification API)
- Trend: Consistent velocity, complex features maintaining ~2 min/plan

*Updated after each plan completion*

## Accumulated Context

### Decisions

Decisions are logged in PROJECT.md Key Decisions table.
Recent decisions affecting current work:

- PHP plugin + Flask backend (hybrid): Moodle requires PHP for native UI/hooks; Flask handles NLP/ML processing
- Data pipeline before predictions: Need clean, reliable engagement data before ML models can be trained
- Raw metrics dashboard before ML dashboard: Faculty gets immediate value; validates data quality before prediction layer
- Token auth via env var (ADAPTIVE_LEARNING_API_TOKEN): Simple Bearer token with hmac.compare_digest for timing safety
- TLS verify with env override (MOODLE_TLS_VERIFY): Defaults to true, can be disabled for local dev with self-signed certs
- Marshmallow for validation (02-01): Used ma_fields alias to avoid conflict with flask_restful fields
- Composite unique constraint for dedup (02-01): (timestamp, user_id, event_type, module_id) prevents duplicate events
- Bulk insert with fallback (02-01): Try bulk insert first, fall back to individual inserts for duplicate handling
- Event type enumeration (02-01): Restricted to login, module_completion, module_viewed (extensible)
- Fire-and-forget pattern (02-02): Observers use 5-second timeout, failures logged but don't block Moodle
- Scheduled task as safety net (02-02): Queries logstore every 15 minutes for missed events
- Login events with null course context (02-02): Login events sent with null course_id and module_id
- Completion state in context (02-02): Completion events include completion_state in context JSON
- 30-minute idle timeout for time-on-task (02-03): Standard learning analytics practice for distinguishing active engagement from idle sessions
- CLO-based filtering (02-03): Activity.mapped_clos lookup enables outcome-focused engagement analysis
- Optional time-on-task calculation (02-03): Via include_time_on_task parameter to avoid computation overhead when not needed
- BART-large-mnli for CLO and Bloom's classification (03-01): Single model for simplicity rather than separate models
- Low-confidence threshold at 0.6 (03-01): Auto-flag questions below 60% confidence for priority faculty review
- Store all_candidates JSON (03-01): Show faculty top 2-3 CLO matches ranked by confidence score
- Dynamic thresholding with top-1 fallback (03-01): Return best match if no label exceeds threshold, prevents zero-result scenarios
- Denormalize clo_text in QuestionCLOMapping (03-01): Trade storage for query performance, avoid JOINs in review UI

### Pending Todos

None yet.

### Blockers/Concerns

None yet.

## Session Continuity

Last session: 2026-02-09
Stopped at: Completed 03-01-PLAN.md (Flask classification API)
Resume file: None

---
*State initialized: 2026-02-08*
*Last updated: 2026-02-09 after completing 03-01-PLAN.md*
