---
phase: 03-assessment-generation
plan: 03
subsystem: ui
tags: [moodle, php, mustache, ajax, amd, question-bank, clo-mapping]

# Dependency graph
requires:
  - phase: 03-01
    provides: Flask classification API with BART-large-mnli
  - phase: 03-02
    provides: Moodle assessment infrastructure (database, assessment_client)
provides:
  - Question mapping trigger page with category selection
  - Batch review interface with confidence tiers and inline editing
  - AJAX handlers for approve/reject/edit/update CLO actions
  - Question and answer editing in Moodle question bank
affects: [03-04-quiz-assembly, future-assessment-workflows]

# Tech tracking
tech-stack:
  added: [AMD JavaScript modules, Mustache templates]
  patterns: [Inline editing with AJAX, Color-coded confidence tiers, Upsert pattern for mappings]

key-files:
  created:
    - local/adaptivelearning/classes/question/mapper.php
    - local/adaptivelearning/pages/map_questions.php
    - local/adaptivelearning/pages/review_questions.php
    - local/adaptivelearning/classes/output/question_review_renderer.php
    - local/adaptivelearning/templates/question_review_table.mustache
    - local/adaptivelearning/amd/src/review_actions.js
    - local/adaptivelearning/ajax/update_mapping.php
  modified: []

key-decisions:
  - "Upsert pattern for mappings: Check existing, update or insert to handle re-classification"
  - "Inline editing UI: Toggle between display and edit mode without page reload"
  - "Reset status to unverified when faculty changes CLO assignment"
  - "Process questions in batches to avoid memory issues"
  - "Denormalize CLO text in mapping for performance"

patterns-established:
  - "AMD modules with AJAX for Moodle UI actions"
  - "Mustache templates for data-driven tables"
  - "CSRF protection via sesskey in all AJAX calls"
  - "Confidence tier color coding: Green ≥80%, Yellow ≥60%, Red <60%"

# Metrics
duration: 4min
completed: 2026-02-09
---

# Phase 3 Plan 3: Question Mapping and Review Interface Summary

**Faculty can trigger AI classification on question bank items, review mappings in batch table with confidence tiers, and approve/reject/edit questions, answers, and CLO assignments via inline AJAX controls**

## Performance

- **Duration:** 4 min
- **Started:** 2026-02-09T17:12:49Z
- **Completed:** 2026-02-09T17:16:49Z
- **Tasks:** 2
- **Files modified:** 7

## Accomplishments

- Question mapping trigger page loads course question categories, shows unmapped counts, triggers Flask classification
- Batch review interface displays mappings with color-coded confidence badges (High/Medium/Low), CLO dropdowns, Bloom's levels, and inline edit/approve/reject controls
- Full inline editing of question text and answer choices, updates both mapping table and Moodle question bank
- AJAX handlers for all actions (approve, reject, edit, update CLO, bulk approve) with CSRF protection
- Low-confidence mappings (< 60%) auto-flagged with visual indicators for priority review

## Task Commits

Each task was committed atomically:

1. **Task 1: Create question mapping trigger page and mapper class** - `9e561ca` (feat)
   - mapper.php: Question loader, unmapped filter, CLO fetcher, classification trigger
   - map_questions.php: Category selection page with unmapped question counts

2. **Task 2: Create review interface with inline editing and AJAX handlers** - `7fe27b6` (feat)
   - review_questions.php: Batch review page with stats, filters, pagination
   - question_review_renderer.php: Data preparation with confidence tiers, CLO candidates
   - question_review_table.mustache: Table template with inline controls
   - review_actions.js: AMD module with AJAX handlers
   - update_mapping.php: AJAX endpoint with all action handlers

## Files Created/Modified

- `local/adaptivelearning/classes/question/mapper.php` - Loads questions from Moodle question bank, filters unmapped, fetches CLOs via assessment_client, triggers Flask classification, stores results in local_adaptivelearning_qclo table
- `local/adaptivelearning/pages/map_questions.php` - Faculty page to select question category and trigger classification, redirects to review after completion
- `local/adaptivelearning/pages/review_questions.php` - Batch review page with statistics, filters (status, low confidence), pagination (25/page), bulk approve button
- `local/adaptivelearning/classes/output/question_review_renderer.php` - Prepares mapping data for template: confidence tiers, CLO candidates, truncated text, answer choices
- `local/adaptivelearning/templates/question_review_table.mustache` - Responsive table with inline edit mode, CLO dropdowns, color-coded confidence badges, approve/reject/edit buttons
- `local/adaptivelearning/amd/src/review_actions.js` - AMD JavaScript module with AJAX handlers for approve, reject, edit (question + answers), update CLO, bulk approve
- `local/adaptivelearning/ajax/update_mapping.php` - AJAX endpoint with CSRF protection, handles all mapping updates, updates both mapping table and Moodle question bank

## Decisions Made

1. **Upsert pattern for re-classification:** When faculty re-runs classification on already-mapped questions, system checks for existing mapping and updates rather than failing on duplicate constraint. Preserves timecreated, updates timemodified.

2. **Inline editing UI pattern:** Questions toggle between display and edit mode without page reload. Edit mode shows textarea for question text and inputs for each answer. Cancel button reverts without saving.

3. **Reset status on CLO change:** When faculty changes CLO assignment via dropdown, status resets to "unverified" to ensure the new assignment gets reviewed before being marked approved.

4. **Batch processing:** mapper.php processes questions in batches to avoid memory issues with large question banks.

5. **Denormalize CLO text:** Store clo_text in mapping record to avoid JOINs during review display (trade storage for query performance).

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None - all components integrated cleanly with existing assessment infrastructure.

## User Setup Required

None - no external service configuration required. Uses existing Flask API and Moodle infrastructure.

## Next Phase Readiness

- Question-CLO mappings complete and reviewable
- Approved mappings ready for quiz assembly (Plan 03-04)
- CLO coverage gap detection can use approved mappings
- Ready to implement quiz assembly with CLO target selection

---
*Phase: 03-assessment-generation*
*Completed: 2026-02-09*

## Self-Check: PASSED

All files verified:
- ✓ local/adaptivelearning/classes/question/mapper.php
- ✓ local/adaptivelearning/pages/map_questions.php
- ✓ local/adaptivelearning/pages/review_questions.php
- ✓ local/adaptivelearning/classes/output/question_review_renderer.php
- ✓ local/adaptivelearning/templates/question_review_table.mustache
- ✓ local/adaptivelearning/amd/src/review_actions.js
- ✓ local/adaptivelearning/ajax/update_mapping.php

All commits verified:
- ✓ 9e561ca (Task 1)
- ✓ 7fe27b6 (Task 2)
