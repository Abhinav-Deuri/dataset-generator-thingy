---
phase: 02-engagement-data-pipeline
plan: 02
subsystem: plugin
tags: [moodle, php, event-observers, scheduled-tasks, curl, http-client]

# Dependency graph
requires:
  - phase: 02-01
    provides: Flask API engagement ingestion endpoints with deduplication
provides:
  - engagement_client.php HTTP helper for Flask API communication
  - Real-time event observers forwarding login, completion, and view events to Flask
  - Scheduled task (15-minute) for batch sync fallback from logstore
  - Fire-and-forget pattern (5-sec timeout) for non-blocking event forwarding
affects: [02-03-analytics, future-dashboard-integration]

# Tech tracking
tech-stack:
  added: []
  patterns: [fire-and-forget HTTP pattern, scheduled task fallback, logstore batch query]

key-files:
  created: [local/adaptivelearning/classes/api/engagement_client.php, local/adaptivelearning/classes/task/sync_engagement_events.php, local/adaptivelearning/db/tasks.php]
  modified: [local/adaptivelearning/classes/event/observer.php, local/adaptivelearning/version.php, local/adaptivelearning/lang/en/local_adaptivelearning.php]

key-decisions:
  - "Fire-and-forget pattern: observers use 5-second timeout, failures logged but don't block Moodle"
  - "Scheduled task as safety net: queries logstore every 15 minutes for missed events"
  - "Batch sync uses 30-second timeout for bulk POST"
  - "Login events sent with null course_id and module_id (no course context)"
  - "Completion events include completion_state in context JSON"

patterns-established:
  - "HTTP client pattern: engagement_client wraps Moodle curl class with Bearer token auth"
  - "Observer pattern: debugging() call before send_event() for traceability"
  - "Batch query pattern: SQL query against logstore_standard_log for event replay"
  - "Event type mapping: Moodle event class names mapped to Flask event_type strings"

# Metrics
duration: 2min
completed: 2026-02-09
---

# Phase 2 Plan 2: Moodle Event Observers and Batch Sync Summary

**Moodle plugin forwards login, completion, and view events to Flask API in real-time with fire-and-forget pattern, backed by 15-minute scheduled task for batch sync fallback from logstore**

## Performance

- **Duration:** 2 min
- **Started:** 2026-02-09T07:37:53Z
- **Completed:** 2026-02-09T07:40:00Z
- **Tasks:** 2
- **Files modified:** 6

## Accomplishments
- HTTP client helper (engagement_client.php) wraps Moodle curl class for Bearer token authentication
- Three event observers (login, completion, view) forward events to Flask API in real-time
- Scheduled task queries logstore_standard every 15 minutes and batch-syncs missed events
- Fire-and-forget pattern ensures observers never block Moodle (5-sec timeout, debug logging only)

## Task Commits

Each task was committed atomically:

1. **Task 1: Create engagement_client.php HTTP helper and update observer.php** - `e31500e` (feat)
2. **Task 2: Create scheduled task for batch sync and register it** - `c298b10` (feat)

## Files Created/Modified
- `local/adaptivelearning/classes/api/engagement_client.php` - HTTP helper with send_event() and send_batch() methods, wraps Moodle curl class with Bearer auth
- `local/adaptivelearning/classes/event/observer.php` - Updated three observer methods to POST events to Flask API with proper event data structure
- `local/adaptivelearning/classes/task/sync_engagement_events.php` - Scheduled task that queries logstore and batch-syncs events every 15 minutes
- `local/adaptivelearning/db/tasks.php` - Task registration with */15 cron schedule
- `local/adaptivelearning/version.php` - Version bumped to 2026020900 to trigger upgrade
- `local/adaptivelearning/lang/en/local_adaptivelearning.php` - Added task_sync_engagement language string

## Decisions Made
- Fire-and-forget pattern: Real-time observers use 5-second timeout and log failures with debugging() but never throw exceptions
- Scheduled task as safety net: Every 15 minutes, query logstore_standard for any events since last sync
- Different timeouts: 5 seconds for single events, 30 seconds for batch POST
- Login events have null course_id/module_id (no course context for login events)
- Completion events extract completion_state from event->other field and include in context JSON
- Task updates last_engagement_sync config on successful batch POST
- Event type mapping: Moodle event class names (e.g., \core\event\user_loggedin) mapped to Flask event_type strings (e.g., 'login')

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None

## User Setup Required

None - no external service configuration required. API URL and token already configured in settings.php from Phase 1.

## Next Phase Readiness
- Engagement events flowing from Moodle to Flask API (real-time + batch fallback)
- Observer pattern established for three critical event types
- Data pipeline complete: Moodle captures events → Flask stores in database
- Ready for analytics and aggregation layer (02-03)
- After admin runs Moodle upgrade (to register scheduled task), batch sync will run every 15 minutes

---
*Phase: 02-engagement-data-pipeline*
*Completed: 2026-02-09*

## Self-Check: PASSED
