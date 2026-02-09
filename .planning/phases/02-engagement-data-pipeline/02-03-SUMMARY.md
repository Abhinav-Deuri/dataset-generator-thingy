---
phase: 02-engagement-data-pipeline
plan: 03
subsystem: api
tags: [flask, engagement-query, time-on-task, analytics, clo-filtering]

# Dependency graph
requires:
  - phase: 02-engagement-data-pipeline-01
    provides: EngagementEvent model and ingestion endpoints
  - phase: 01-foundation
    provides: Activity model with mapped_clos for CLO filtering
provides:
  - GET /api/engagement/query endpoint with multi-dimensional filtering
  - calculate_time_on_task function implementing idle timeout algorithm
  - CLO-based engagement filtering via Activity.mapped_clos lookup
  - Time-on-task calculation with 30-minute idle timeout
affects: [03-dashboard, 04-predictions]

# Tech tracking
tech-stack:
  added: []
  patterns: [idle-timeout algorithm, CLO-based filtering, time-on-task estimation]

key-files:
  created: []
  modified: [app.py]

key-decisions:
  - "30-minute idle timeout for time-on-task calculation based on learning analytics best practices"
  - "CLO filtering via Activity.mapped_clos lookup to connect engagement events to learning outcomes"
  - "1000 event limit on query results with timestamp desc ordering for performance"
  - "Optional time_on_task calculation via include_time_on_task query parameter to avoid unnecessary computation"

patterns-established:
  - "Time-on-task estimation: consecutive module_viewed events with capped deltas"
  - "CLO filtering pattern: Activity.mapped_clos list membership check"
  - "ISO 8601 date filtering with timestamp conversion"

# Metrics
duration: 1min
completed: 2026-02-09
---

# Phase 2 Plan 3: Engagement Query and Time-on-Task Summary

**Flask API extended with engagement query endpoint supporting user, course, CLO, date, and event type filtering, plus time-on-task estimation from page view patterns with 30-minute idle timeout**

## Performance

- **Duration:** 1 min
- **Started:** 2026-02-09T07:31:36Z
- **Completed:** 2026-02-09T07:32:44Z
- **Tasks:** 1
- **Files modified:** 1

## Accomplishments
- Multi-dimensional engagement query endpoint with flexible filtering (user, course, CLO, date range, event type)
- Time-on-task calculation algorithm using consecutive page views with 30-minute idle timeout
- CLO-based engagement filtering via Activity.mapped_clos lookup
- Optional time-on-task calculation to avoid unnecessary computation when not needed

## Task Commits

Each task was committed atomically:

1. **Task 1: Add engagement query endpoint and time-on-task to app.py** - `28e4548` (feat)

## Files Created/Modified
- `app.py` - Added calculate_time_on_task function (30-min idle timeout algorithm), EngagementQueryResource class with GET /api/engagement/query endpoint, registered /api/engagement/query route

## Decisions Made
- 30-minute idle timeout chosen for time-on-task calculation (standard learning analytics practice for distinguishing active engagement from idle sessions)
- CLO filtering implemented via Activity.mapped_clos lookup to enable outcome-based engagement analysis
- Results limited to 1000 events ordered by timestamp desc for performance and reasonable response sizes
- Time-on-task calculation made optional via include_time_on_task parameter (requires user_id and course_id) to avoid computation overhead when not needed
- ISO 8601 date format for start_date and end_date parameters with explicit error messages for invalid formats

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- Engagement data pipeline complete (ingestion, query, analytics)
- Time-on-task algorithm ready for dashboard visualization
- CLO-based filtering enables outcome-focused engagement reports
- Ready to proceed with Phase 3 (Raw Metrics Dashboard) to surface this data to faculty
- Phase 2 complete: All 3 plans (ingestion, plugin, query/analytics) finished

---
*Phase: 02-engagement-data-pipeline*
*Completed: 2026-02-09*

## Self-Check: PASSED
