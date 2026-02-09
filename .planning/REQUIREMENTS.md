# Requirements: CLO-Driven Adaptive Learning System

**Defined:** 2026-02-08
**Core Value:** Collect and organize student engagement data mapped to CLOs so faculty have clear visibility into how students interact with course material

## v1 Requirements

### Plugin Infrastructure

- [ ] **PLUG-01**: Moodle local plugin (`local_adaptivelearning`) with valid `version.php`, capabilities, and admin settings page
- [ ] **PLUG-02**: Plugin declares Moodle 5.0+ compatibility and PHP 8.2+ requirement
- [ ] **PLUG-03**: Plugin admin settings include configurable Flask API URL and authentication token
- [ ] **PLUG-04**: Plugin registers event observers in `db/events.php` for completion, login, and resource view events

### API Security

- [ ] **SEC-01**: Flask API requires token-based authentication on all endpoints (reject unauthenticated requests)
- [ ] **SEC-02**: Flask API validates file upload size (max 16MB) and file type before processing
- [ ] **SEC-03**: Flask API returns structured JSON error responses with appropriate HTTP status codes (no HTML error pages)
- [ ] **SEC-04**: Flask API uses HTTPS with proper TLS certificate verification (no `verify=False`)

### Engagement Data Pipeline

- [ ] **ENG-01**: System captures `user_loggedin` events from Moodle with user ID, course context, and timestamp
- [ ] **ENG-02**: System captures `course_module_completion_updated` events with user ID, course ID, activity ID, completion state, and timestamp
- [ ] **ENG-03**: System captures `course_module_viewed` events for PDF/resource access with user ID, resource ID, and timestamp
- [ ] **ENG-04**: System estimates time-on-task per module from session page view analysis (time between consecutive views, 30-min idle timeout cap)
- [ ] **ENG-05**: Moodle event observers POST engagement data to Flask API in real-time (5-second timeout, non-blocking)
- [ ] **ENG-06**: Scheduled task provides batch sync fallback — queries Moodle log API and syncs missed events every 15 minutes
- [ ] **ENG-07**: Flask API stores engagement events in `EngagementEvent` table (event_type, timestamp, user_id, course_id, module_id, context JSON)
- [ ] **ENG-08**: Engagement events are queryable by student, course, CLO, and time period
- [ ] **ENG-09**: Batch endpoint deduplicates events using composite key (timestamp + user_id + module_id + event_type)

### Assessment Generation

- [ ] **ASMT-01**: System extracts content from module PDFs and generates multiple-choice questions using NLP models, tagged to relevant CLOs
- [ ] **ASMT-02**: System maps existing Moodle question bank items to CLOs using zero-shot classification (confidence threshold 0.7)
- [ ] **ASMT-03**: Generated questions are marked as "unverified" and require faculty approval before use with students
- [ ] **ASMT-04**: Faculty can review, edit, approve, or reject generated questions through a review interface
- [ ] **ASMT-05**: System creates Moodle quizzes programmatically from approved questions, selecting by CLO coverage gaps
- [ ] **ASMT-06**: Generated questions include confidence scores and Bloom's taxonomy level classification
- [ ] **ASMT-07**: Assessment generation output formatted as Moodle XML for standard question bank import

### Faculty Dashboard

- [ ] **DASH-01**: Faculty can view course-level engagement metrics: login counts, completion rates, time spent per student
- [ ] **DASH-02**: Faculty can view CLO coverage: which CLOs have high/low student engagement, aggregated from activity-to-CLO mappings
- [ ] **DASH-03**: Faculty can view Bloom's taxonomy breakdown: engagement segmented by cognitive level (Remember through Create)
- [ ] **DASH-04**: Faculty can filter dashboard by date range (week, month, semester, custom)
- [ ] **DASH-05**: Faculty can drill down from course-level to individual student engagement detail
- [ ] **DASH-06**: Faculty can export engagement data as CSV for external analysis
- [ ] **DASH-07**: Dashboard enforces role-based access — faculty see only their own courses
- [ ] **DASH-08**: Dashboard renders using Moodle Mustache templates with Chart.js visualizations (bar, line, pie charts)

### Learning Content Generation (Skeleton)

- [ ] **LGEN-01**: Flask API includes stub endpoints for learning content generation (`POST /api/courses/<id>/generate-content`) that return 501 Not Implemented
- [ ] **LGEN-02**: Database schema includes `GeneratedContent` model (course_id, clo_id, content_type, difficulty_level, content_body, status, created_at) — table created but unused
- [ ] **LGEN-03**: Moodle plugin includes placeholder Mustache template for student-facing content recommendations (renders "Coming soon" message)
- [ ] **LGEN-04**: Flask API includes stub `content_generator.py` module with interface methods (`generate_remedial_content()`, `generate_advanced_content()`) that raise NotImplementedError

## v2 Requirements

### Student-Facing Recommendations

- **SREC-01**: Student sees personalized message after module/test completion based on performance
- **SREC-02**: Struggling students receive targeted remedial learning material aligned to weak CLOs
- **SREC-03**: Strong students receive optional advanced learning material for mastered CLOs
- **SREC-04**: Recommended content includes auto-generated summaries and curated external resources aligned to syllabus/CLOs

### Predictive Analytics (Azure ML)

- **PRED-01**: System predicts student risk score (class-wise and CLO-wise) using Azure ML endpoint
- **PRED-02**: System predicts marks/scores per CLO using engagement + historical data
- **PRED-03**: Risk analysis runs on every module/test completion event
- **PRED-04**: Faculty dashboard includes prediction overlays (risk scores, predicted performance)

### Learning Content Generation (Full)

- **LGEN-05**: System generates remedial content (summaries, explanations) for CLOs where student is struggling
- **LGEN-06**: System generates advanced content for CLOs where student demonstrates mastery
- **LGEN-07**: Generated content aligns with syllabus and CLOs using existing extraction pipeline
- **LGEN-08**: Content includes mix of auto-generated summaries and curated external resources

### Enhanced Analytics

- **EANA-01**: Admin dashboard with institution-wide analytics across courses
- **EANA-02**: Real-time alerts when student risk score crosses threshold
- **EANA-03**: Semester-over-semester comparison views

## Out of Scope

| Feature | Reason |
|---------|--------|
| Synthetic data generation | Explicitly deferred — work with real Moodle data |
| Azure ML model training pipeline | Deferred until data pipeline is stable and producing clean data |
| Student-facing NL messages | Depends on prediction layer + content generation (v2) |
| Real-time push notifications | Complex infrastructure; batch reporting sufficient for v1 |
| Discussion forum sentiment analysis | Out of domain for CLO-driven analytics |
| Peer comparison / leaderboards | Student-facing gamification deferred to v2+ |
| Mobile app | Web dashboard sufficient for faculty; mobile adds deployment complexity |
| Direct Moodle database access | Violates Moodle API contract; all data via web service APIs |
| PostgreSQL migration | Not needed for development/early pilot; address when scaling |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| PLUG-01 | Phase 1 | Complete |
| PLUG-02 | Phase 1 | Complete |
| PLUG-03 | Phase 1 | Complete |
| PLUG-04 | Phase 1 | Complete |
| SEC-01 | Phase 1 | Complete |
| SEC-02 | Phase 1 | Complete |
| SEC-03 | Phase 1 | Complete |
| SEC-04 | Phase 1 | Complete |
| ENG-01 | Phase 2 | Complete |
| ENG-02 | Phase 2 | Complete |
| ENG-03 | Phase 2 | Complete |
| ENG-04 | Phase 2 | Complete |
| ENG-05 | Phase 2 | Complete |
| ENG-06 | Phase 2 | Complete |
| ENG-07 | Phase 2 | Complete |
| ENG-08 | Phase 2 | Complete |
| ENG-09 | Phase 2 | Complete |
| ASMT-01 | Phase 3 | Pending |
| ASMT-02 | Phase 3 | Pending |
| ASMT-03 | Phase 3 | Pending |
| ASMT-04 | Phase 3 | Pending |
| ASMT-05 | Phase 3 | Pending |
| ASMT-06 | Phase 3 | Pending |
| ASMT-07 | Phase 3 | Pending |
| DASH-01 | Phase 4 | Pending |
| DASH-02 | Phase 4 | Pending |
| DASH-03 | Phase 4 | Pending |
| DASH-04 | Phase 4 | Pending |
| DASH-05 | Phase 4 | Pending |
| DASH-06 | Phase 4 | Pending |
| DASH-07 | Phase 4 | Pending |
| DASH-08 | Phase 4 | Pending |
| LGEN-01 | Phase 5 | Pending |
| LGEN-02 | Phase 5 | Pending |
| LGEN-03 | Phase 5 | Pending |
| LGEN-04 | Phase 5 | Pending |

**Coverage:**
- v1 requirements: 36 total
- Mapped to phases: 36
- Unmapped: 0 ✓

---
*Requirements defined: 2026-02-08*
*Last updated: 2026-02-09 after Phase 2 completion*
