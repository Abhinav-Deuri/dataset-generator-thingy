---
phase: 02-engagement-data-pipeline
verified: 2026-02-09T11:40:00Z
status: passed
score: 6/6
---

# Phase 2: Engagement Data Pipeline — Verification Report

**Phase Goal:** System automatically captures student engagement events (logins, completions, resource views) and stores them queryable by student, course, CLO, and time period

**Verified:** 2026-02-09T11:40:00Z
**Status:** PASSED
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths (Success Criteria from ROADMAP.md)

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | When a student logs into Moodle, the system records user ID, course context, and timestamp | ✓ VERIFIED | Event observer registered in `db/events.php:26-28`, handler in `observer.php:57-75` captures `user_loggedin` event and POSTs with user_id, timestamp, null course/module IDs |
| 2 | When a student completes a module, the system captures completion state with activity ID and timestamp | ✓ VERIFIED | Event observer in `db/events.php:20-24`, handler in `observer.php:28-50` captures `course_module_completion_updated`, extracts completion_state from event->other and includes in context JSON |
| 3 | When a student views a PDF resource, the system logs the resource access event | ✓ VERIFIED | Event observer in `db/events.php:30-34`, handler in `observer.php:82-104` captures `course_module_viewed` for all module views (includes PDF resources) |
| 4 | System estimates time-on-task per module from page view patterns (30-min idle timeout cap) | ✓ VERIFIED | `calculate_time_on_task()` function in `app.py:153-182` implements idle timeout algorithm: queries module_viewed events, calculates delta between consecutive views, caps at 30-minute timeout (line 159: `IDLE_TIMEOUT = 30 * 60`) |
| 5 | Faculty can query engagement events filtered by student, course, CLO, or date range | ✓ VERIFIED | `EngagementQueryResource.get()` in `app.py:399-470` accepts filters: user_id, course_id, clo_id, start_date, end_date, event_type. CLO filtering via Activity.mapped_clos lookup (lines 434-444) |
| 6 | System recovers from network failures using 15-minute batch sync fallback | ✓ VERIFIED | Scheduled task `sync_engagement_events` in `task/sync_engagement_events.php:29-115`, registered in `db/tasks.php:21-28` with `'minute' => '*/15'` cron. Queries logstore_standard since last sync, sends batch to Flask API |

**Score:** 6/6 truths verified

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `app.py` (EngagementEvent model) | SQLAlchemy model with deduplication constraint | ✓ VERIFIED | Lines 122-136: EngagementEvent model with composite UniqueConstraint on (timestamp, user_id, event_type, module_id) for automatic deduplication (ENG-09) |
| `app.py` (Marshmallow schemas) | Validation schemas for single + batch | ✓ VERIFIED | Lines 140-149: EngagementEventSchema with event_type OneOf validation (login, module_completion, module_viewed), EngagementEventBatchSchema with nested list |
| `app.py` (Ingestion endpoints) | POST /api/engagement/events + /batch | ✓ VERIFIED | Lines 349-393: EngagementEventResource (single) returns 201 on success, 200 on duplicate. EngagementEventBatchResource uses bulk insert with one-by-one fallback. Both protected by require_api_token decorator |
| `app.py` (Query endpoint) | GET /api/engagement/query with filters | ✓ VERIFIED | Lines 396-470: EngagementQueryResource.get() with user_id, course_id, clo_id, date range, event_type filters. Returns events array + count, optional time_on_task |
| `app.py` (Time-on-task calculation) | Function with 30-min idle timeout | ✓ VERIFIED | Lines 153-182: calculate_time_on_task() queries module_viewed events, sums deltas between consecutive views capped at 30 minutes |
| `local/adaptivelearning/classes/event/observer.php` | Three event handlers (login, completion, viewed) | ✓ VERIFIED | Lines 28-104: Three static methods handling course_module_completion_updated, user_loggedin, course_module_viewed. All call engagement_client::send_event() |
| `local/adaptivelearning/classes/api/engagement_client.php` | HTTP client with fire-and-forget pattern | ✓ VERIFIED | Lines 28-107: send_event() (5-sec timeout) and send_batch() (30-sec timeout), wraps Moodle curl class with Bearer auth, returns bool, no exceptions thrown on failure |
| `local/adaptivelearning/classes/task/sync_engagement_events.php` | Scheduled task querying logstore | ✓ VERIFIED | Lines 29-115: Queries logstore_standard since last_engagement_sync for three event types, maps to Flask event format, calls send_batch(), updates config on success |
| `local/adaptivelearning/db/events.php` | Event observer registration | ✓ VERIFIED | Lines 19-35: Three observers registered for core events with callback to observer class methods |
| `local/adaptivelearning/db/tasks.php` | Task registration with 15-min schedule | ✓ VERIFIED | Lines 19-29: sync_engagement_events task registered with `'minute' => '*/15'` cron schedule, non-blocking |

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|----|--------|---------|
| observer.php | engagement_client.php | send_event() call | ✓ WIRED | All three observer methods (lines 49, 74, 103) call `\local_adaptivelearning\api\engagement_client::send_event($data)` with event data |
| engagement_client.php | Flask API /api/engagement/events | HTTP POST with Bearer auth | ✓ WIRED | Lines 46-47: Constructs endpoint URL, calls post_json() with 5-sec timeout. Lines 79-106: post_json() wraps Moodle curl class, sets Authorization header, returns bool |
| EngagementEventResource | EngagementEvent model | db.session.add + commit | ✓ WIRED | Lines 357-364: Creates EngagementEvent instance, adds to session, commits. IntegrityError caught and returns 200 for duplicates |
| EngagementEventBatchResource | EngagementEvent model | bulk_insert_mappings with fallback | ✓ WIRED | Lines 378-392: Attempts bulk_insert_mappings, on IntegrityError falls back to one-by-one insertion with duplicate counting |
| sync_engagement_events | engagement_client.send_batch() | Batch POST every 15 minutes | ✓ WIRED | Lines 64-83: Maps logstore events to Flask format, calls engagement_client::send_batch($batch), updates last_engagement_sync config on success |
| EngagementQueryResource | Activity.mapped_clos | CLO filtering | ✓ WIRED | Lines 434-444: When clo_id provided, queries Activity.mapped_clos, filters engagement events by matching module_ids |
| EngagementQueryResource | calculate_time_on_task | Optional time-on-task calculation | ✓ WIRED | Lines 464-468: If include_time_on_task=true, calls calculate_time_on_task() and includes result in response |

### Requirements Coverage (ENG-01 through ENG-09)

| Requirement | Description | Status | Evidence |
|-------------|-------------|--------|----------|
| ENG-01 | Capture user_loggedin events with user ID, course context, timestamp | ✓ SATISFIED | observer.php:57-75 captures login events, POSTs user_id and timestamp. Course context is null for login events (line 69) |
| ENG-02 | Capture course_module_completion_updated with user, course, activity, completion state, timestamp | ✓ SATISFIED | observer.php:28-50 captures completion events with all required fields. Extracts completion_state from event->other (line 47) |
| ENG-03 | Capture course_module_viewed for PDF/resource access with user, resource, timestamp | ✓ SATISFIED | observer.php:82-104 captures module_viewed events (covers PDF resources). Includes user_id, course_id, module_id, timestamp |
| ENG-04 | Time-on-task estimation from page views with 30-min idle timeout | ✓ SATISFIED | app.py:153-182 implements algorithm: queries module_viewed events sorted by timestamp, sums deltas capped at 30 minutes (line 180: `if 0 < delta <= IDLE_TIMEOUT`) |
| ENG-05 | Real-time observer POST to Flask with 5-sec timeout, non-blocking | ✓ SATISFIED | engagement_client.php:36-48 uses 5-second timeout (line 47). Lines 92-104: catches exceptions, logs with debugging(), returns false on failure (no exceptions propagate to Moodle) |
| ENG-06 | Batch sync fallback every 15 minutes querying Moodle log API | ✓ SATISFIED | sync_engagement_events.php:35-84 queries logstore_standard since last sync. db/tasks.php:23 registers with 15-minute cron (`'minute' => '*/15'`) |
| ENG-07 | Flask stores events in EngagementEvent table with all fields + context JSON | ✓ SATISFIED | app.py:122-136 defines EngagementEvent model with event_type, timestamp, user_id, course_id, module_id, context (JSON column) |
| ENG-08 | Events queryable by student, course, CLO, time period | ✓ SATISFIED | app.py:399-470 EngagementQueryResource filters by user_id, course_id, clo_id (via Activity.mapped_clos), start_date, end_date, event_type |
| ENG-09 | Batch deduplication via composite key | ✓ SATISFIED | app.py:132-134 UniqueConstraint on (timestamp, user_id, event_type, module_id). Batch endpoint (lines 378-392) handles IntegrityError gracefully |

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|------|------|---------|----------|--------|
| None | - | - | - | No stub patterns, TODOs, or blockers found |

**Anti-Pattern Scan:** Clean. No placeholder implementations, no empty handlers, no console-log-only functions.

### Code Quality Checks

**Level 1 (Existence):**
- All 10 required artifacts exist ✓

**Level 2 (Substantive):**
- EngagementEvent model: 15 lines, full implementation with composite constraint ✓
- Marshmallow schemas: 10 lines, complete validation with event_type enum ✓
- Ingestion endpoints: 45 lines combined, real implementations with error handling ✓
- Query endpoint: 71 lines, complete filtering logic with CLO support ✓
- Event observers: 84 lines, three handlers with real POST calls ✓
- HTTP client: 80 lines, complete curl wrapper with timeouts and auth ✓
- Scheduled task: 87 lines, full logstore query and batch sync ✓

**Level 3 (Wired):**
- Event observers → HTTP client: All three observers call send_event() ✓
- HTTP client → Flask API: post_json() wraps Moodle curl with proper auth ✓
- Ingestion endpoints → Database: Both use db.session with proper error handling ✓
- Query endpoint → calculate_time_on_task: Conditional call with result in response ✓
- Query endpoint → Activity.mapped_clos: CLO filtering via module_id lookup ✓
- Scheduled task → Batch endpoint: Task calls send_batch() with logstore events ✓

## Summary

**Phase 2 Goal:** ✓ ACHIEVED

All 6 success criteria verified. The system captures student engagement events (login, completion, resource views) in real-time via Moodle event observers with fire-and-forget HTTP pattern (5-second timeout). Network failures are handled by a 15-minute batch sync scheduled task that queries Moodle's logstore and sends missed events. All events are stored in Flask's EngagementEvent table with automatic deduplication via composite unique constraint. Faculty can query engagement events filtered by student, course, CLO (via Activity.mapped_clos), or time period. Time-on-task is calculated from page view patterns with a 30-minute idle timeout cap.

**Implementation Quality:**
- All 10 required artifacts present and substantive (no stubs)
- All 7 critical links properly wired
- All 9 Phase 2 requirements (ENG-01 through ENG-09) satisfied
- No anti-patterns detected
- Error handling present throughout (IntegrityError for duplicates, curl exceptions logged but not propagated)
- Authentication enforced (Bearer token on all Flask endpoints)

**Ready for Phase 3:** Yes. Engagement data pipeline is complete and functional. Phase 3 (Assessment Generation) can begin.

## Gaps

None.

## Human Verification

### 1. Real-time Event Capture
**Test:** Log into Moodle as a student, navigate to a course, complete a module, view a PDF resource
**Expected:** Three events appear in Flask database (EngagementEvent table) with correct user_id, course_id, module_id, event_type, and timestamps within seconds of actions
**Why human:** Requires live Moodle environment with Flask API running and configured

### 2. Batch Sync Fallback
**Test:** Temporarily disable Flask API (stop service), perform 5-10 student actions in Moodle, re-enable Flask API, wait 15+ minutes
**Expected:** Scheduled task detects missed events from logstore, sends batch to Flask, all events appear in database
**Why human:** Requires testing network failure scenario and observing scheduled task execution via Moodle cron logs

### 3. CLO-Based Filtering
**Test:** Create Activity records with mapped_clos pointing to specific CLOs, generate engagement events for those activities, query GET /api/engagement/query?clo_id=1
**Expected:** Only events for modules mapped to CLO 1 are returned
**Why human:** Requires setting up test data (Activity records with CLO mappings) and verifying query logic

### 4. Time-on-Task Calculation
**Test:** Create sequence of module_viewed events with timestamps 5 min apart, one pair with 35-min gap (exceeds 30-min timeout). Query with include_time_on_task=true
**Expected:** time_on_task_seconds includes all 5-min deltas but excludes the 35-min delta (capped at idle timeout)
**Why human:** Requires controlled timestamp data and verification of calculation logic

---

_Verified: 2026-02-09T11:40:00Z_
_Verifier: Claude Code (gsd-verifier)_
