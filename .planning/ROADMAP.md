# Roadmap: CLO-Driven Adaptive Learning System

## Overview

This roadmap delivers a Moodle-integrated adaptive learning system that captures student engagement data, generates CLO-aligned assessments, and provides faculty with analytics dashboards showing how students interact with course material. The journey begins with secure plugin infrastructure, establishes a reliable engagement data pipeline, enables automated assessment generation, surfaces raw metrics through faculty dashboards, and concludes with a skeleton framework for future ML-powered content generation.

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: Plugin Infrastructure + API Security** - Moodle plugin scaffolding with secure Flask API
- [x] **Phase 2: Engagement Data Pipeline** - Real-time event capture with batch fallback
- [ ] **Phase 3: Assessment Generation** - Map question bank items to CLOs, review/approve, assemble quizzes with CLO gap detection, export as Moodle XML
- [ ] **Phase 4: Faculty Dashboard** - Raw engagement metrics with CLO visualization
- [ ] **Phase 5: Learning Content Generation Skeleton** - Future-ready stubs for ML integration

## Phase Details

### Phase 1: Plugin Infrastructure + API Security
**Goal**: Faculty can install Moodle plugin and Flask API accepts authenticated requests only
**Depends on**: Nothing (first phase)
**Requirements**: PLUG-01, PLUG-02, PLUG-03, PLUG-04, SEC-01, SEC-02, SEC-03, SEC-04
**Success Criteria** (what must be TRUE):
  1. Faculty can install `local_adaptivelearning` plugin via Moodle admin UI without errors
  2. Plugin admin settings page allows configuration of Flask API URL and authentication token
  3. Flask API rejects unauthenticated requests with 401 status
  4. Flask API validates file uploads (16MB max) and returns structured JSON error responses
  5. System communicates over HTTPS with valid TLS certificate verification
**Plans**: 2 plans

Plans:
- [x] 01-01-PLAN.md — Moodle plugin scaffolding (version, settings, capabilities, event observers)
- [x] 01-02-PLAN.md — Flask API security hardening (auth, error handlers, file validation, TLS fix)

### Phase 2: Engagement Data Pipeline
**Goal**: System automatically captures student engagement events (logins, completions, resource views) and stores them queryable by student, course, CLO, and time period
**Depends on**: Phase 1
**Requirements**: ENG-01, ENG-02, ENG-03, ENG-04, ENG-05, ENG-06, ENG-07, ENG-08, ENG-09
**Success Criteria** (what must be TRUE):
  1. When a student logs into Moodle, the system records user ID, course context, and timestamp
  2. When a student completes a module, the system captures completion state with activity ID and timestamp
  3. When a student views a PDF resource, the system logs the resource access event
  4. System estimates time-on-task per module from page view patterns (30-min idle timeout cap)
  5. Faculty can query engagement events filtered by student, course, CLO, or date range
  6. System recovers from network failures using 15-minute batch sync fallback
**Plans**: 3 plans

Plans:
- [x] 02-01-PLAN.md — Flask engagement ingestion layer (EngagementEvent model, marshmallow schemas, single + batch POST endpoints)
- [x] 02-02-PLAN.md — Moodle event observers and scheduled task (fire-and-forget HTTP, 15-min batch sync fallback)
- [x] 02-03-PLAN.md — Engagement query endpoint and time-on-task calculation (GET with filters, 30-min idle timeout)

### Phase 3: Assessment Generation
**Goal**: Faculty can map existing question bank items to CLOs using zero-shot classification, review and approve mappings through a batch review interface, assemble quizzes with CLO coverage gap detection, and export as Moodle XML
**Depends on**: Phase 2
**Requirements**: ASMT-02, ASMT-03, ASMT-04, ASMT-05, ASMT-06, ASMT-07 (ASMT-01 deferred)
**Success Criteria** (what must be TRUE):
  1. Faculty can map existing question bank items to CLOs using zero-shot classification
  2. All mapped questions display as "unverified" until faculty approval
  3. Faculty can review, edit, approve, or reject mapped questions through a batch review interface
  4. System creates Moodle quizzes from approved questions, selecting by CLO coverage gaps
  5. Mapped questions include confidence scores and Bloom's taxonomy classifications
  6. Faculty can export assessment output as Moodle XML for question bank import
**Plans**: 5 plans

Plans:
- [ ] 03-01-PLAN.md — Flask classification API + data models (QuestionCLOMapping, classify-clo, classify-batch, Moodle XML export endpoints)
- [ ] 03-02-PLAN.md — Moodle DB schema + PHP assessment client + navigation hooks + capabilities
- [ ] 03-03-PLAN.md — Question mapping trigger page + batch review interface (PHP pages, mustache template, AJAX handlers)
- [ ] 03-04-PLAN.md — Quiz assembly page with CLO gap detection, auto-assembly, direct quiz creation, and XML export
- [ ] 03-05-PLAN.md — End-to-end verification checkpoint (automated tests + human verification)

### Phase 4: Faculty Dashboard
**Goal**: Faculty can view course-level and student-level engagement metrics with CLO coverage analysis, filtered by time period, and exported for external analysis
**Depends on**: Phase 3
**Requirements**: DASH-01, DASH-02, DASH-03, DASH-04, DASH-05, DASH-06, DASH-07, DASH-08
**Success Criteria** (what must be TRUE):
  1. Faculty can view login counts, completion rates, and time spent per student for their courses
  2. Faculty can see which CLOs have high or low student engagement aggregated across activities
  3. Faculty can view engagement breakdown by Bloom's taxonomy level (Remember through Create)
  4. Faculty can filter all dashboard views by date range (week, month, semester, custom)
  5. Faculty can drill down from course-level summary to individual student engagement detail
  6. Faculty can export engagement data as CSV for external analysis tools
  7. Faculty see only courses they teach (role-based access enforced)
  8. Dashboard renders using Moodle templates with interactive charts (bar, line, pie)
**Plans**: TBD

Plans:
- [ ] 04-01: TBD
- [ ] 04-02: TBD
- [ ] 04-03: TBD

### Phase 5: Learning Content Generation Skeleton
**Goal**: System includes placeholder structures for future ML-powered learning content generation, returning "Not Implemented" for all generation requests
**Depends on**: Phase 4
**Requirements**: LGEN-01, LGEN-02, LGEN-03, LGEN-04
**Success Criteria** (what must be TRUE):
  1. Flask API includes stub endpoint `/api/courses/<id>/generate-content` returning 501 Not Implemented
  2. Database includes `GeneratedContent` table with full schema but no production usage
  3. Moodle plugin includes student-facing template rendering "Coming soon" for content recommendations
  4. Flask API includes `content_generator.py` module with interface methods raising NotImplementedError
**Plans**: TBD

Plans:
- [ ] 05-01: TBD

## Progress

**Execution Order:**
Phases execute in numeric order: 1 -> 2 -> 3 -> 4 -> 5

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. Plugin Infrastructure + API Security | 2/2 | Complete | 2026-02-09 |
| 2. Engagement Data Pipeline | 3/3 | Complete | 2026-02-09 |
| 3. Assessment Generation | 0/5 | Not started | - |
| 4. Faculty Dashboard | 0/TBD | Not started | - |
| 5. Learning Content Generation Skeleton | 0/TBD | Not started | - |

---
*Roadmap created: 2026-02-08*
*Last updated: 2026-02-09 after Phase 3 planning*
