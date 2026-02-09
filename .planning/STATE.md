# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-02-08)

**Core value:** Collect and organize student engagement data mapped to CLOs so faculty have clear visibility into how students interact with course material
**Current focus:** Phase 3 - Assessment Generation

## Current Position

Phase: 3 of 5 (Assessment Generation) - IN PROGRESS
Plan: 3 of 3 in Phase 3
Status: Phase 3 complete
Last activity: 2026-02-09 — Completed 03-03-PLAN.md

Progress: [████████░░] 80%

## Performance Metrics

**Velocity:**
- Total plans completed: 8
- Average duration: ~2 min/plan
- Total execution time: ~16 min

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 1. Plugin Infrastructure + API Security | 2/2 | Complete | - |
| 2. Engagement Data Pipeline | 3/3 | Complete | ~2 min |
| 3. Assessment Generation | 3/3 | Complete | 2.7 min |

**Recent Trend:**
- Last 5 plans: 02-02 (Moodle observers), 02-03 (query/time-on-task), 03-01 (classification API), 03-02 (Moodle assessment infra), 03-03 (question mapping UI)
- Trend: Excellent velocity, UI and infrastructure plans completing quickly (~3-4 min)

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
- Unique constraint on (questionid, courseid) (03-02): Prevents duplicate mappings per question per course in Moodle table
- Status enum: unverified/approved/rejected (03-02): Three-state workflow for faculty review of AI classifications
- 120-second timeout for classify_batch (03-02): AI classification is computationally expensive, needs longer timeout
- get_course_clos method (03-02): Retrieves verified CLOs from Flask before triggering classification
- Upsert pattern for mappings (03-03): Check existing, update or insert to handle re-classification without duplicate errors
- Inline editing UI (03-03): Toggle between display and edit mode without page reload, save via AJAX
- Reset status to unverified on CLO change (03-03): Ensures new assignments get reviewed before marked approved
- Confidence tier color coding (03-03): Green ≥80%, Yellow ≥60%, Red <60% for visual priority indication

### Pending Todos

None yet.

### Blockers/Concerns

None yet.

## Session Continuity

Last session: 2026-02-09
Stopped at: Completed 03-03-PLAN.md (Question mapping and review interface)
Resume file: None

---
*State initialized: 2026-02-08*
*Last updated: 2026-02-09 after completing 03-03-PLAN.md*
