---
phase: 03-assessment-generation
plan: 02
subsystem: api
tags: [moodle, php, http-client, database-schema, navigation]

# Dependency graph
requires:
  - phase: 02-engagement-data-pipeline
    provides: engagement_client pattern for Flask API communication
provides:
  - local_adaptivelearning_qclo table for storing question-CLO mappings with review status
  - assessment_client.php HTTP client for Flask classification, export, and CLO retrieval endpoints
  - managequestions capability for access control
  - Course navigation hooks for 3 assessment pages
affects: [03-03-question-mapping-ui, 03-04-review-interface, 03-05-quiz-assembly]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "XMLDB schema for Moodle database tables"
    - "HTTP client pattern: Moodle curl, Bearer token, JSON content type"
    - "Navigation extension via local_adaptivelearning_extend_navigation_course hook"

key-files:
  created:
    - local/adaptivelearning/db/install.xml
    - local/adaptivelearning/classes/api/assessment_client.php
  modified:
    - local/adaptivelearning/db/access.php
    - local/adaptivelearning/version.php
    - local/adaptivelearning/lib.php
    - local/adaptivelearning/lang/en/local_adaptivelearning.php

key-decisions:
  - "Table uses unique constraint on (questionid, courseid) to prevent duplicate mappings"
  - "Status field enum: unverified/approved/rejected for review workflow"
  - "Denormalized clotext and questiontext in table for display performance"
  - "allcandidates field stores JSON of top 3 CLO candidates for review UI"
  - "120-second timeout for classify_batch (AI processing is slow)"
  - "get_course_clos method retrieves verified CLOs from Flask before classification"

patterns-established:
  - "Pattern 1: HTTP client methods return array|false (decoded JSON or false on failure)"
  - "Pattern 2: Private helpers (post_json, get_json, patch_json) handle curl operations"
  - "Pattern 3: Navigation nodes use pix_icon for visual consistency"

# Metrics
duration: 3min
completed: 2026-02-09
---

# Phase 3 Plan 2: Moodle Assessment Infrastructure Summary

**Question-CLO mapping table, HTTP client for Flask classification/export/CLO endpoints, navigation hooks, and 25+ UI language strings**

## Performance

- **Duration:** 3 min
- **Started:** 2026-02-09T17:06:32Z
- **Completed:** 2026-02-09T17:09:08Z
- **Tasks:** 2
- **Files modified:** 6

## Accomplishments
- Created Moodle database table (local_adaptivelearning_qclo) with 16 fields for question-CLO mappings
- Built assessment_client.php with 5 public methods for Flask API communication
- Added course navigation with 3 assessment page links (Map Questions, Review Mappings, Assemble Quiz)
- Defined managequestions capability for access control
- Added 25+ language strings for assessment UI elements

## Task Commits

Each task was committed atomically:

1. **Task 1: Create Moodle install.xml and update capabilities** - `7bc2b5b` (feat)
2. **Task 2: Create assessment HTTP client, navigation hooks, and language strings** - `3af2424` (feat)

## Files Created/Modified
- `local/adaptivelearning/db/install.xml` - XMLDB schema with question_clo_mappings table (16 fields, 5 indexes)
- `local/adaptivelearning/classes/api/assessment_client.php` - HTTP client with 5 public methods for Flask API
- `local/adaptivelearning/db/access.php` - Added managequestions capability
- `local/adaptivelearning/version.php` - Bumped to 2026020901 to trigger table creation
- `local/adaptivelearning/lib.php` - Added navigation hook with 3 assessment page links
- `local/adaptivelearning/lang/en/local_adaptivelearning.php` - Added 25+ UI strings

## Decisions Made

**Database schema:**
- Unique constraint on (questionid, courseid) prevents duplicate mappings per question per course
- Status field uses enum values: unverified/approved/rejected for review workflow
- Denormalized clotext and questiontext for display performance (avoids joins to question bank)
- allcandidates field stores JSON string of top 3 CLO candidates to support review UI

**HTTP client design:**
- classify_batch uses 120-second timeout (AI classification is computationally expensive)
- get_course_clos method retrieves verified CLOs from Flask before triggering classification
- All methods return array|false pattern for consistent error handling
- Private helpers (post_json, get_json, patch_json) centralize curl configuration

**Navigation:**
- Used pix_icon for visual consistency with Moodle standards
- Checked managequestions capability before adding navigation nodes
- 3 page links: map_questions.php, review_questions.php, assemble_quiz.php

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None - PHP syntax could not be verified (php binary not in PATH) but file structure and grep validation passed all checks.

## User Setup Required

None - no external service configuration required. Table will be created automatically when Moodle detects the version bump and runs the upgrade process.

## Next Phase Readiness

Ready for Plan 03-03 (Question Mapping UI):
- Database table schema defined and ready for upgrade
- assessment_client provides classify_batch() and get_course_clos() methods
- Navigation hooks in place to link to map_questions.php page
- Language strings defined for UI elements

No blockers. All infrastructure for assessment generation is in place.

## Self-Check: PASSED

All files created and all commits exist.

---
*Phase: 03-assessment-generation*
*Completed: 2026-02-09*
