# Project Research Summary

**Project:** Moodle Adaptive Learning Plugin with Engagement Tracking
**Domain:** Learning Management System (LMS) Plugin + Learning Analytics + External ML Backend
**Researched:** 2026-02-08
**Confidence:** MEDIUM-HIGH

## Executive Summary

This project extends an existing Flask-based CLO extraction system with a Moodle local plugin for engagement tracking, faculty analytics dashboards, and automated assessment generation. The recommended architecture keeps Python ML/NLP capabilities in Flask while adding a PHP local plugin for Moodle-side event capture and UI rendering. The system bridges two ecosystems: Moodle's PHP-based LMS architecture and Python's ML/NLP tooling, using web service APIs and event observers for real-time data synchronization.

The recommended approach establishes a bidirectional integration pattern: Moodle event observers push engagement data (completions, logins, resource views) to Flask API endpoints, while Moodle UI components pull analytics and auto-generated assessments from Flask for faculty display. This architecture maintains separation of concerns—Moodle owns LMS functionality and user authentication, Flask owns analytics processing and ML workflows. The existing Flask codebase (spaCy, BART-large-mnli, SQLAlchemy) requires minimal changes; primary development effort focuses on the Moodle local plugin and engagement data pipeline.

Key risks center on production readiness gaps in the existing Flask backend: missing authentication (FERPA violation risk), SQLite write concurrency bottlenecks under load, and large NLP model startup delays. Secondary risks include Moodle plugin version compatibility (Moodle 5.0+ breaking changes), event observer misuse (cannot modify event flow), and auto-generated assessment quality validation. Mitigation requires early investment in API security hardening, PostgreSQL migration before pilot, faculty review workflows for generated questions, and explicit Moodle 5.1 LTS compatibility testing.

## Key Findings

### Recommended Stack

The architecture extends the existing Flask + spaCy + HuggingFace system with Moodle integration components. Flask handles all ML/NLP processing (CLO extraction, question generation, engagement analytics) while a new Moodle local plugin provides event capture, web service exposure, and faculty dashboard UI.

**Core technologies:**
- **Moodle local plugin (PHP 8.2+)**: Site-wide engagement tracking and faculty dashboard pages; local plugins provide admin functionality without sidebar UI constraints of block plugins
- **Moodle Events API**: Observer pattern via `db/events.php` captures course_module_completed, user_loggedin, resource_viewed events without modifying Moodle core
- **Flask REST API (existing)**: Extends current API with engagement event ingestion (`POST /api/engagement/events`), dashboard data (`GET /api/dashboard/faculty/{course_id}`), and assessment generation endpoints
- **SQLAlchemy + SQLite (short-term)**: Add EngagementEvent, GeneratedAssessment, FacultyDashboardMetrics tables to existing schema; migrate to PostgreSQL before pilot deployment due to write concurrency limits
- **Moodle Web Services API**: Core functions (`core_completion_get_activities_completion_status`, `core_enrol_get_enrolled_users`, `gradereport_user_get_grade_items`) for bidirectional data access
- **Mustache + Chart.js 3.8.0**: Moodle's native templating and charting (bundled in core) for faculty dashboard visualization
- **HuggingFace Transformers (existing)**: Extend existing NLP pipeline with question generation models (e.g., `valhalla/t5-base-qg-hl`)

**Critical version requirements:**
- Moodle 5.0/5.1 requires PHP 8.2+ (8.3 recommended, 64-bit only)
- Test against Moodle 5.1 LTS (releasing October 2026) for production stability
- Existing Flask dependencies remain unchanged (no new Python packages needed)

### Expected Features

**Must have (table stakes):**
- **Login tracking**: Core engagement metric universally tracked by all Moodle analytics plugins; available via Moodle logstore `user_loggedin` events
- **Course completion tracking**: Fundamental progress indicator; native Moodle `course_module_completion_updated` events
- **Activity participation reports**: Faculty expect visibility into which students engaged with which resources
- **Gradebook integration**: Assessment results accessible via Moodle web service API (already in scope)
- **Role-based dashboards**: Teachers see course-level data, managers see program-level, admins see institution-wide
- **Course-level aggregation**: View metrics aggregated by course (standard SQL aggregation pattern)
- **Student-level drill-down**: Identify individual student patterns for at-risk identification
- **Exportable reports**: Faculty expect CSV/Excel exports for external analysis

**Should have (competitive differentiators):**
- **CLO mapping for engagement data**: Every tracked event linked to a CLO, enabling outcome-level analytics instead of just activity-level—this is the core differentiator
- **CLO coverage tracking**: Faculty see which CLOs are being engaged with and which are neglected; visual heatmap of CLO coverage over time
- **Bloom's taxonomy-aware analytics**: Analytics segmented by cognitive level (Remember, Understand, Apply, Analyze, Evaluate, Create)
- **Assessment auto-generation from CLOs**: Generate quizzes aligned to specific CLOs using module content + NLP question generation
- **CLO-based at-risk identification**: Identify students struggling with specific CLOs (combined engagement + grade data), not just overall course performance
- **Faculty CLO performance dashboard**: Visualize class-wide CLO mastery trends (engagement + assessment scores by CLO)

**Defer (v2+):**
- **Student-facing personalized recommendations**: Requires Azure ML prediction layer; defer until ML integration complete
- **Predictive analytics** (dropout risk, grade prediction): Requires trained ML models; premature without clean data pipeline
- **Real-time alerts and notifications**: Complex infrastructure (event streaming, push notifications); build batch reporting first
- **Advanced visualizations** (network graphs, complex heatmaps): Faculty need simple, actionable metrics first
- **Mobile app**: Web dashboard sufficient for faculty use; mobile adds deployment complexity

### Architecture Approach

The architecture uses a **decoupled external service pattern** where Flask acts as an external analytics backend, not embedded in Moodle. Moodle and Flask communicate bidirectionally via HTTP/REST APIs, with Moodle owning LMS functionality and Flask owning analytics/ML processing.

**Major components:**

1. **Moodle Local Plugin** (`local/adaptivelearning/`)
   - **Event Observers** (`classes/observer.php`): Listen to Moodle events, immediately POST engagement data to Flask API via curl
   - **Scheduled Tasks** (`classes/task/sync_engagement.php`): Fallback batch sync querying Moodle log APIs every 15 minutes for reliability
   - **Web Service Definitions** (`classes/external/`, `db/services.php`): Expose question bank and module content to Flask backend
   - **UI Components** (block/report): Faculty dashboard rendering, fetches analytics from Flask via AJAX or server-side curl

2. **Flask REST API** (extends existing `app.py`)
   - **Engagement Ingestion**: `POST /api/engagement/events` receives real-time events from Moodle observers; batch endpoint for scheduled task sync
   - **Dashboard Data**: `GET /api/dashboard/faculty/{course_id}` aggregates engagement metrics by student/CLO/time period
   - **Assessment Generation**: `POST /api/assessments/generate` uses NLP models to create CLO-aligned questions; returns Moodle XML or JSON
   - **CLO Processing** (existing): `/api/courses/{id}/extract-clos`, `/api/courses/{id}/map-activities` remain unchanged

3. **Database Layer** (SQLAlchemy + SQLite → PostgreSQL)
   - **EngagementEvent** (new): Granular timestamped events (event_type, user_id, course_id, module_id, timestamp, context JSON)
   - **GeneratedAssessment** (new): Auto-generated questions with CLO mappings, Bloom's levels
   - **FacultyDashboardMetrics** (new/view): Aggregated metrics queryable by course, student, CLO, time period
   - **Existing models** (Course, CLO, Activity): Unchanged from current CLO extraction workflow

**Data flow patterns:**
- **Real-time**: Student completes module → Moodle event fires → Observer POSTs to Flask → Flask stores in EngagementEvent table
- **Batch**: Scheduled task queries Moodle log API → Transforms to event format → POSTs batch to Flask (recovers from network failures)
- **Dashboard**: Faculty opens dashboard → Moodle UI requests Flask API → Flask aggregates engagement data → Returns JSON → Moodle renders charts/tables
- **Assessment**: Faculty triggers generation → Moodle plugin calls Flask → Flask generates questions via NLP → Returns Moodle XML → Plugin displays for review

**Key architectural constraint:** Moodle plugin must use web service APIs only—no direct database access. This future-proofs against Moodle upgrades and respects Moodle's security model.

### Critical Pitfalls

1. **No Authentication on Flask API Exposes Student Data**
   - **Risk**: FERPA violation; student engagement data accessible to anyone on university network
   - **Mitigation**: Implement token-based authentication (Flask-JWT-Extended) BEFORE pilot deployment; use HTTPS with proper TLS certificates; remove `verify=False` from existing code
   - **Phase**: Must address in Phase 1 (API security hardening) before any real student data

2. **SQLite Write Concurrency Bottleneck Under Engagement Event Load**
   - **Risk**: Database lock timeouts when 30+ students complete modules simultaneously; lost engagement events during peak load
   - **Mitigation**: Migrate to PostgreSQL before pilot deployment; if SQLite required temporarily, use WAL mode (`PRAGMA journal_mode=WAL`) and implement write queue with retry
   - **Phase**: Plan migration path in Phase 2 (engagement pipeline); execute before pilot with classes >20 students

3. **Event Observers Cannot Modify Data or Interrupt Event Flow**
   - **Risk**: Developer assumes observer can modify completion event data or prevent event propagation—Moodle observers are one-way communication channels
   - **Mitigation**: Treat observers as background processes (listen and react only); use callbacks for control flow if needed; document clearly that observers are for side effects (logging, API calls), not control flow
   - **Phase**: Critical to understand in Phase 2 (engagement pipeline) when designing completion event hooks

4. **Auto-Generated Assessment Questions Lack Validation for Accuracy**
   - **Risk**: NLP-generated questions are factually incorrect, ambiguous, or culturally biased; faculty credibility damaged
   - **Mitigation**: NEVER deploy auto-generated questions directly to students; require faculty review workflow; show confidence scores; implement feedback loop for quality improvement
   - **Phase**: Phase 3 (assessment generation) must design validation workflow from start—faculty review is required control, not optional feature

5. **Moodle Plugin Version Incompatibility After Core Upgrades**
   - **Risk**: Plugin breaks during Moodle core upgrades; event observers stop firing, API calls fail silently
   - **Mitigation**: Declare explicit version constraints in `version.php` (`$plugin->requires = 2024042200`); test against Moodle 5.1 LTS NOW; avoid deprecated APIs
   - **Phase**: Phase 1 (PHP plugin scaffolding) must establish version compatibility strategy early

## Implications for Roadmap

Based on research, suggested phase structure prioritizes data pipeline foundation before feature building, with security hardening as a prerequisite for pilot deployment.

### Phase 1: API Security Hardening + Plugin Scaffolding
**Rationale:** Existing Flask backend has critical security gaps (no authentication, `verify=False`, no file upload validation) that block pilot deployment with real student data. Must address FERPA compliance before collecting engagement events. Moodle plugin scaffolding establishes integration patterns early.

**Delivers:**
- Token-based authentication on Flask API (Flask-JWT-Extended)
- HTTPS with proper TLS certificates (remove `verify=False`)
- File upload size limits and validation
- Temporary file cleanup improvements
- Moodle local plugin structure (`local/adaptivelearning/`)
- Plugin version compatibility declared (Moodle 5.0+, test on 5.1 LTS)

**Addresses features:**
- Foundation for all role-based dashboard features
- Prerequisites for FERPA-compliant engagement tracking

**Avoids pitfalls:**
- Pitfall #3: No authentication exposing student data
- Pitfall #5: Version incompatibility
- Pitfall #18: File upload DOS attacks

**Research flags:** Standard patterns, no additional research needed.

---

### Phase 2: Engagement Data Pipeline Foundation
**Rationale:** Data pipeline must be operational before building features that consume engagement data. Establishes real-time event capture and batch sync fallback for reliability. Allows parallel work on dashboard while accumulating real engagement data.

**Delivers:**
- Moodle event observers (`db/events.php`, `classes/observer.php`) for `course_module_completed`, `user_loggedin`, `resource_viewed`
- Flask API engagement ingestion endpoints (`POST /api/engagement/events`, `POST /api/engagement/events/batch`)
- Database schema: EngagementEvent table (event_type, timestamp, user_id, course_id, module_id, context JSON)
- Scheduled task for batch sync fallback (queries Moodle log API, recovers from network failures)
- Client-side rate limiting for Moodle API calls (10 req/sec max, exponential backoff)

**Addresses features:**
- Login tracking (table stakes)
- Course completion tracking (table stakes)
- Activity participation reports (table stakes)
- Foundation for CLO mapping to engagement data (differentiator)

**Avoids pitfalls:**
- Pitfall #2: Event observer cannot modify data (design observers correctly from start)
- Pitfall #5: Moodle API rate limiting (implement client-side controls)
- Pitfall #11: Forgetting to register observers in `db/events.php`

**Research flags:** May need deeper research on Moodle Events API patterns and best practices for observer error handling.

---

### Phase 3: PostgreSQL Migration + Enhanced Engagement Metrics
**Rationale:** SQLite write concurrency becomes bottleneck under pilot load (20+ students). Migrate before accumulating production data. Enhanced metrics (time-on-task, PDF engagement) provide richer analytics for CLO coverage tracking.

**Delivers:**
- PostgreSQL database migration (Alembic schema migration preserves data)
- Indexed queries on (course_id, timestamp), (user_id, course_id)
- Time-on-task estimation (session duration algorithm: time between page views, 30-min idle timeout)
- PDF engagement tracking (distinguish view vs download, track resource_viewed events)
- Grade data integration (extend existing Moodle grades API integration)

**Addresses features:**
- Time spent on activities (table stakes)
- Enhanced data for CLO coverage tracking (differentiator)
- Foundation for at-risk identification (combined engagement + grades)

**Avoids pitfalls:**
- Pitfall #4: SQLite write concurrency bottleneck
- Pitfall #12: Large model loading blocks startup (configure PostgreSQL connection pooling)

**Research flags:** Standard PostgreSQL migration patterns; may need research on Moodle-specific performance optimization if query times exceed 500ms.

---

### Phase 4: CLO-Driven Analytics + Faculty Dashboard
**Rationale:** CLO mapping is the core differentiator—extending activity-level analytics to outcome-level. Faculty dashboard provides immediate value, validates data quality, establishes UI framework for future ML predictions.

**Delivers:**
- CLO coverage tracking: Join engagement events with activity-to-CLO mappings (reuse existing zero-shot classifier)
- CLO-based at-risk identification: Flag students with low engagement + low grades on specific CLOs
- Flask API dashboard endpoint (`GET /api/dashboard/faculty/{course_id}`) with aggregated metrics
- Moodle dashboard UI (Mustache templates, Chart.js visualizations)
- Bloom's taxonomy segmentation (engagement by cognitive level)
- CSV export functionality

**Addresses features:**
- Role-based dashboards (table stakes)
- Course-level aggregation (table stakes)
- Student-level drill-down (table stakes)
- Exportable reports (table stakes)
- CLO coverage tracking (differentiator)
- CLO-based at-risk identification (differentiator)
- Faculty CLO performance dashboard (differentiator)

**Avoids pitfalls:**
- Pitfall #7: Engagement metrics misrepresent learning (provide interpretation guidance, combine with performance data)
- Dashboard shows context: "Above/below average," flags suspicious patterns

**Research flags:** May need research on effective dashboard UX patterns for faculty users; standard visualization libraries well-documented.

---

### Phase 5: Assessment Auto-Generation (Content-Based)
**Rationale:** Builds on existing NLP foundation (spaCy, BART-large-mnli already loaded). Doesn't depend on engagement data. Requires careful validation workflow design to prevent quality issues.

**Delivers:**
- Content extraction from module PDFs (reuse `extract_matching_content_from_doc`)
- Question generation using HuggingFace models (`valhalla/t5-base-qg-hl` or similar)
- Auto-tag generated questions with CLOs based on source content
- Moodle XML generation for question import
- Faculty review workflow UI (questions flagged as "unverified" until approved)
- Confidence scoring for generated questions

**Addresses features:**
- Assessment auto-generation from CLOs (differentiator)
- Foundation for Bloom's taxonomy-aware assessment construction

**Avoids pitfalls:**
- Pitfall #6: Auto-generated questions lack validation (REQUIRE faculty review, never auto-deploy to students)
- Show confidence scores, implement feedback loop for quality improvement

**Research flags:** High priority for deeper research—NLP question generation quality is untested for Moodle context. May need research-phase on question generation models, validation approaches, and Moodle question bank integration patterns.

---

### Phase 6: Assessment Auto-Generation (Question Bank Selection)
**Rationale:** More complex than content generation—requires Moodle question bank API integration. Depends on content generation patterns. Provides alternative generation pathway for courses with existing question banks.

**Delivers:**
- Moodle web service for question bank exposure (`local_adaptivelearning_get_question_bank`)
- Flask question-to-CLO mapping (reuse existing `clo_mapper` logic)
- Filter by difficulty, Bloom's level, CLO alignment
- Weight selection by CLO coverage gaps (prioritize under-assessed CLOs)
- Programmatic quiz creation using Moodle quiz API

**Addresses features:**
- Assessment auto-generation from question bank (alternative to content-based generation)
- CLO-aligned quiz construction

**Avoids pitfalls:**
- Pitfall #13: Moodle competency framework creation requires system-level context (specify `context[contextid]=1`)

**Research flags:** High priority for research—Moodle question bank API and quiz creation patterns are complex. May need research-phase on `quiz_add_instance`, `quiz_add_quiz_question` functions and Question XML format.

---

### Phase 7: Azure ML Integration Stub (Future-Ready)
**Rationale:** Design for future Azure ML integration without building it now. Keeps architecture ML-ready. Can be implemented when Azure ML endpoints are deployed. Doesn't block core features.

**Delivers:**
- Flask ML client module (`ml_client.py`) with stub interface for Azure ML endpoints
- Database schema additions: nullable `risk_score`, `predicted_clo_performance` columns
- New table: `MLPredictions` (user_id, course_id, prediction_type, score, timestamp)
- Dashboard API includes prediction fields (if not null, gracefully degrades)
- Feature engineering functions (transform EngagementEvent data into ML features)

**Addresses features:**
- Foundation for student-facing recommendations (deferred to v2)
- Foundation for predictive analytics (deferred to v2)

**Avoids pitfalls:**
- Pitfall #2: Synchronous ML predictions in event observers (predictions run asynchronously in Flask background tasks)

**Research flags:** Low priority—Azure ML integration patterns are generic. May need research-phase when actually implementing Azure ML deployment, but stub can use standard patterns.

---

### Phase Ordering Rationale

**Why Phase 1 first:**
- Security gaps block pilot deployment; addressing early prevents rework
- Plugin scaffolding establishes Moodle integration patterns that all later phases depend on
- Version compatibility decisions affect entire codebase

**Why Phase 2 before dashboards:**
- Data pipeline must accumulate real engagement data before dashboard has value
- Allows parallel work: dashboard development while data collection runs
- Validates event capture before building features that depend on it

**Why PostgreSQL migration (Phase 3) before dashboard:**
- SQLite bottleneck appears under pilot load (20+ students)
- Migrating after dashboard launch requires re-testing all queries
- Easier to optimize queries on PostgreSQL from start than migrate later

**Why dashboard (Phase 4) before assessment generation (Phases 5-6):**
- Dashboard provides immediate faculty value, validates research assumptions
- Assessment generation is higher risk (quality concerns) and can iterate independently
- Dashboard establishes UI patterns reusable for assessment review workflows

**Why content-based generation (Phase 5) before question bank (Phase 6):**
- Content generation reuses existing NLP models (already loaded)
- Question bank integration is more complex (Moodle API depth)
- Content generation establishes validation patterns applicable to question bank selection

**Why Azure ML stub last:**
- Doesn't block any core features
- Requirements clarify during earlier phases (what features to engineer, what to predict)
- Can implement when Azure ML is actually ready

**Dependency chains identified:**
- All features depend on Phase 1 (security + plugin structure)
- Dashboard, analytics, at-risk identification depend on Phase 2 (engagement pipeline)
- Performance-sensitive features depend on Phase 3 (PostgreSQL)
- Assessment workflows depend on Phases 5/6 (generation capabilities)

### Research Flags

**Phases likely needing deeper research during planning:**

- **Phase 2 (Engagement Pipeline):** Moodle Events API best practices, error handling patterns for observer-to-API communication, log API pagination strategies
- **Phase 5 (Content-Based Assessment):** NLP question generation model selection and evaluation, validation approaches, quality scoring algorithms
- **Phase 6 (Question Bank Assessment):** Moodle question bank API deep dive, quiz creation programmatic patterns, Question XML format specification

**Phases with standard patterns (skip research-phase):**

- **Phase 1 (Security Hardening):** Flask authentication and security are well-documented; standard patterns apply
- **Phase 3 (PostgreSQL Migration):** SQLAlchemy migration patterns are standard; database performance optimization is established practice
- **Phase 4 (Dashboard):** Chart.js and Mustache are well-documented; SQL aggregation queries are standard
- **Phase 7 (Azure ML Stub):** Generic stub implementation; actual Azure ML research deferred until deployment phase

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| **Stack** | HIGH | Moodle official documentation verified; local plugin pattern standard for site-wide tools; Flask/SQLAlchemy well-established; version requirements confirmed from Moodle 5.0/5.1 release notes |
| **Features** | MEDIUM-HIGH | Table stakes features identified from ecosystem analysis (LearnerScript, Edwiser Reports, SmartKlass); CLO-driven differentiators are novel but based on research papers; feature dependencies validated |
| **Architecture** | MEDIUM-HIGH | Event observer pattern, web service APIs, local plugin structure are stable Moodle core features; Flask-as-external-service pattern is common; official Moodle developer docs blocked by 403 but patterns verified via multiple community sources |
| **Pitfalls** | MEDIUM-HIGH | Critical pitfalls (authentication, SQLite concurrency, event observer constraints) verified via multiple sources; FERPA/GDPR requirements from official compliance guides; some project-specific pitfalls extrapolated from general patterns |

**Overall confidence:** MEDIUM-HIGH

Research is well-grounded in official documentation (where accessible), community consensus, and academic literature. Key limitations are: (1) Moodle official developer docs blocked by 403 errors, requiring reliance on community resources; (2) NLP question generation quality is untested in Moodle context; (3) SIU-specific IT policies and Azure infrastructure unknown. These gaps are addressable during phase-specific research or coordination with university IT.

### Gaps to Address

**Technical gaps requiring validation during implementation:**

- **Moodle 5.x API changes**: Official migration guide for completion event APIs in Moodle 5.0+ needed; test compatibility explicitly on Moodle 5.1 LTS
- **NLP question generation quality**: Existing models (`valhalla/t5-base-qg-hl`) untested for educational content; may need fine-tuning or model selection research in Phase 5
- **Moodle question bank API depth**: Quiz creation via `quiz_add_instance` is internal PHP API (not web service exposed); requires deeper research in Phase 6

**Organizational gaps requiring coordination:**

- **SIU Moodle configuration**: What are university's specific API rate limits, authentication requirements, production deployment approval process?
- **Azure infrastructure**: What is SIU's Azure environment setup (managed identity, VNet restrictions, ML workspace configuration)?
- **IRB requirements**: What data governance documentation required for research protocol approval? What consent workflows needed?
- **FERPA compliance**: What are SIU's specific data retention policies, audit logging requirements, access control standards?

**Mitigation strategy:**

- Schedule coordination meetings with SIU IT before Phase 1 (understand API limits, auth requirements, deployment process)
- Include IRB coordination in Phase 1 planning (secure approval before pilot)
- Plan Phase 5 to include question generation model evaluation period (test multiple models, validate quality)
- Budget time in Phase 6 for Moodle question bank API exploration (official docs, code examples, prototype)

## Sources

### Primary (HIGH confidence)

**Moodle Official Documentation:**
- [Moodle Developer Resources - Local Plugins](https://docs.moodle.org/dev/Local_plugins)
- [Moodle Developer Resources - Activity Completion API](https://moodledev.io/docs/5.2/apis/core/activitycompletion)
- [Moodle Developer Resources - Events API](https://docs.moodle.org/dev/Events_API)
- [Moodle Developer Resources - Web Service API Functions](https://docs.moodle.org/dev/Web_service_API_functions)
- [Moodle Developer Resources - Templates](https://docs.moodle.org/dev/Templates)
- [Moodle Developer Resources - PHP Standards](https://moodledev.io/general/development/policies/php)
- [Moodle Developer Resources - Moodle 5.0/5.1 Releases](https://moodledev.io/general/releases/)

**Flask Official Documentation:**
- [Flask Security Best Practices 2025](https://hub.corgea.com/articles/flask-security-best-practices-2025)
- [Flask Production Deployment](https://flask.palletsprojects.com/en/stable/deploying/)

**Compliance and Privacy:**
- [FERPA Compliance for Educational APIs](https://secureprivacy.ai/blog/student-data-privacy-governance)
- [Privacy by Design in Education Analytics 2026](https://medium.com/@caseymillermarketer/privacy-by-design-navigating-ferpa-and-gdpr-in-2026-education-analytics-06f27fcded97)
- [COPPA 2026 Compliance Deadline](https://secureprivacy.ai/blog/vendor-privacy-agreement-tracker-for-schools-gdpr-ferpa-coppa)

### Secondary (MEDIUM confidence)

**Moodle Community and Plugins:**
- [7 Best Moodle Reporting Plugins for Learning Analytics](https://edwiser.org/blog/7-best-moodle-reporting-plugins-for-learning-analytics/)
- [LearnerScript Analytics Plugin](https://learnerscript.com/)
- [Moodle Plugins - Generative AI Question Bank](https://moodle.org/plugins/qbank_genai)
- [Moodle Event Listener Tutorial](https://blog.ldtalentwork.com/2021/11/08/how-to-create-a-moodle-event-listener-as-a-local-plug-in/)
- [Skipping Moodle 5.0 Upgrade Issues](https://support.openlms.net/hc/en-us/articles/21405723422876-Skipping-Moodle-5-0-and-Preparing-for-a-Direct-Upgrade-to-5-1)

**Learning Analytics Research:**
- [Framework for Learning Analytics in Moodle for CLO Assessment](https://www.researchgate.net/publication/303524640_A_Framework_for_Learning_Analytics_in_Moodle_for_Assessing_Course_Outcomes)
- [Putting Learning Back Into Learning Analytics](https://link.springer.com/article/10.1007/s11423-020-09909-8)
- [Tracking Student Engagement: Complex and Contested](https://www.timeshighereducation.com/news/tracking-student-engagement-data-complex-and-contested)

**Technical Performance:**
- [SQLite Production Scaling Limits](https://yyhh.org/blog/2026/01/sqlite-in-production-not-so-fast-for-complex-queries/)
- [SQLite vs PostgreSQL for Multi-Writer Workloads](https://www.slingacademy.com/article/sqlite-scalability-limitations-and-workarounds/)

### Tertiary (LOW confidence)

**Community Examples:**
- [GitHub - mrcinv/moodle_api.py](https://github.com/mrcinv/moodle_api.py) — Community Moodle API library (reference implementation)
- [GitHub - Ogbuchi-Ikechukwu/MoodleFlaskAPI](https://github.com/Ogbuchi-Ikechukwu/MoodleFlaskAPI) — Flask-Moodle integration example
- [Moodle Quiz Creation Blog Post](https://developerck.com/moodle-php-code-to-create-quiz-dynamically/) — Needs verification against official docs

**AI Question Generation:**
- [AI Quiz Generation Accuracy Issues](https://www.sciencedirect.com/science/article/abs/pii/S1389041721000826) — Academic research on automated question quality
- [Automatic Question Generation Challenges](https://link.springer.com/article/10.1186/s41039-021-00151-1) — Research paper on NLP question generation

---

*Research completed: 2026-02-08*
*Ready for roadmap: Yes*
*Next step: Roadmap creation using phase structure from "Implications for Roadmap" section*
