---
phase: 03-assessment-generation
plan: 01
subsystem: api
tags: [flask, transformers, bart-mnli, zero-shot-classification, lxml, moodle-xml, sqlalchemy, marshmallow]

# Dependency graph
requires:
  - phase: 02-engagement-data-pipeline
    provides: "Flask backend, Marshmallow validation patterns, require_api_token decorator, CLASSIFIER_PIPELINE loaded at startup"
provides:
  - "QuestionCLOMapping model for storing question-to-CLO mappings with approval workflow"
  - "Classification API endpoints for CLO and Bloom's taxonomy inference"
  - "Batch classification endpoint for processing multiple questions"
  - "Moodle XML export with CLO and Bloom's tags embedded"
  - "Course CLOs retrieval endpoint for Moodle PHP plugin integration"
affects: [03-02-php-plugin, 04-prediction-models]

# Tech tracking
tech-stack:
  added: [torch, lxml]
  patterns:
    - "Zero-shot classification with multi_label=True for CLO mapping"
    - "torch.no_grad() context for efficient inference in production"
    - "Dynamic thresholding: fallback to top 1 if no label exceeds threshold"
    - "Batch processing within torch.no_grad() for multiple questions"
    - "lxml.etree with CDATA sections for Moodle XML generation"
    - "Status workflow: unverified → approved/rejected with reviewer tracking"

key-files:
  created: []
  modified: ["app.py"]

key-decisions:
  - "Use BART-large-mnli for both CLO and Bloom's classification (user decision: single model for simplicity)"
  - "Low-confidence threshold set at 0.6 (60%) for auto-flagging"
  - "Store all_candidates JSON to show faculty top 2-3 options ranked by score"
  - "Default confidence_threshold 0.5 with fallback to top 1 candidate"
  - "QuestionCLOMapping stores denormalized clo_text for display performance"
  - "Composite unique constraint on (question_id, course_id) prevents duplicate mappings"

patterns-established:
  - "Multi-label classification pattern: sort by score descending, filter by threshold, return top N"
  - "IntegrityError handling for duplicate mappings: rollback and update existing record"
  - "Marshmallow nested schemas with load_default for optional fields"
  - "XML generation with lxml.etree: proper CDATA escaping and hierarchical structure"

# Metrics
duration: 2min
completed: 2026-02-09
---

# Phase 03 Plan 01: Flask Classification API Summary

**Zero-shot CLO and Bloom's classification API with batch processing, Moodle XML export, and faculty approval workflow using BART-large-mnli**

## Performance

- **Duration:** 2 minutes
- **Started:** 2026-02-09T17:05:18Z
- **Completed:** 2026-02-09T17:08:03Z
- **Tasks:** 2
- **Files modified:** 1

## Accomplishments
- QuestionCLOMapping model with approval workflow (unverified/approved/rejected status)
- Classification endpoints return top 3 CLO candidates with confidence scores
- Batch classification processes multiple questions efficiently with torch.no_grad()
- Moodle XML export with CLO and Bloom's tags embedded in question metadata
- Course CLOs endpoint for Moodle PHP plugin to fetch verified CLOs

## Task Commits

Each task was committed atomically:

1. **Task 1: Add QuestionCLOMapping model and classification schemas** - `a18fb6a` (feat)
2. **Task 2: Add classification, export, and CLO retrieval endpoints** - `e5fbfaf` (feat)

## Files Created/Modified
- `app.py` - Added QuestionCLOMapping model, 5 new resource classes (QuestionClassifyCLOResource, QuestionClassifyBatchResource, MoodleXMLExportResource, QuestionMappingResource, CourseCLOResource), 8 marshmallow schemas, registered 5 new API endpoint groups

## Decisions Made

**1. Use BART-large-mnli for both CLO and Bloom's classification**
- Rationale: User decision to use single model for simplicity rather than separate models
- Impact: Unified inference pipeline, consistent scoring semantics

**2. Low-confidence threshold at 0.6 (60%)**
- Rationale: Discretion choice for auto-flagging priority review items
- Impact: Questions below 60% confidence automatically filtered via low_confidence parameter

**3. Store all_candidates JSON**
- Rationale: Faculty need to see ranking of top 2-3 candidates, not just primary match
- Impact: Review UI can display alternatives, enables override with confidence context

**4. Dynamic thresholding with top-1 fallback**
- Rationale: If no label exceeds threshold, still return best match rather than empty result
- Impact: Prevents zero-result scenarios, always provides starting point for faculty review

**5. Denormalize clo_text in QuestionCLOMapping**
- Rationale: Avoid JOIN for display, trade storage for query performance
- Impact: Faster rendering in review UI, slight data duplication acceptable

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None - all tasks completed as specified.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

**Ready for next phase:**
- Classification API endpoints fully functional
- QuestionCLOMapping model ready for Moodle PHP plugin integration
- Moodle XML export capability available
- Course CLOs endpoint provides verified CLOs for mapping workflow

**No blockers or concerns.**

## Self-Check: PASSED

---
*Phase: 03-assessment-generation*
*Completed: 2026-02-09*
