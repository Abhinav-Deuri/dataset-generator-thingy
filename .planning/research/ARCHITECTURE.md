# Architecture Patterns: Moodle Adaptive Learning Plugin with External Flask Backend

**Domain:** Moodle LMS Plugin + External Analytics Backend
**Researched:** 2026-02-08
**Confidence:** MEDIUM-HIGH

## Recommended Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Moodle LMS Instance                      │
│  ┌────────────────────────────────────────────────────────┐    │
│  │  Local Plugin (local_adaptivelearning)                 │    │
│  │                                                         │    │
│  │  ├── db/events.php (Event subscriptions)               │    │
│  │  ├── classes/observer.php (Event handlers)             │    │
│  │  ├── classes/task/sync_engagement.php (Scheduled task) │    │
│  │  ├── classes/external/ (Web service definitions)       │    │
│  │  ├── db/services.php (API endpoint definitions)        │    │
│  │  └── UI Components (blocks, reports, dashboards)       │    │
│  │                                                         │    │
│  │  Component Boundaries:                                  │    │
│  │  • Event Observer → Real-time event capture            │    │
│  │  • Scheduled Task → Batch data sync (fallback)         │    │
│  │  • External API → Expose data to Python backend        │    │
│  │  • curl Class → HTTP client for outbound calls         │    │
│  │  • UI Layer → Display analytics from Flask API         │    │
│  └────────────────────────────────────────────────────────┘    │
│                              ↕                                  │
│              Moodle Web Service API (existing)                  │
│                (core_* functions for courses/users/logs)        │
└─────────────────────────────────────────────────────────────────┘
                               ↕
                    HTTP/REST (JSON payloads)
                               ↕
┌─────────────────────────────────────────────────────────────────┐
│               Flask REST API (Port 8000)                        │
│  ┌────────────────────────────────────────────────────────┐    │
│  │  API Layer (app.py)                                     │    │
│  │  ├── POST /api/engagement/events (receive events)      │    │
│  │  ├── POST /api/assessments/generate (auto-generate)    │    │
│  │  ├── GET  /api/dashboard/faculty/{course_id}           │    │
│  │  ├── POST /api/courses/{id}/extract-clos (existing)    │    │
│  │  └── POST /api/courses/{id}/map-activities (existing)  │    │
│  └────────────────────────────────────────────────────────┘    │
│                              ↕                                  │
│  ┌────────────────────────────────────────────────────────┐    │
│  │  Processing Layer                                       │    │
│  │  ├── Engagement aggregation                            │    │
│  │  ├── CLO mapping (existing)                            │    │
│  │  ├── Assessment generation (NLP-based)                 │    │
│  │  └── Feature engineering (for future ML)               │    │
│  └────────────────────────────────────────────────────────┘    │
│                              ↕                                  │
│  ┌────────────────────────────────────────────────────────┐    │
│  │  Database Layer (SQLAlchemy + SQLite)                   │    │
│  │  ├── Course, CLO, Activity (existing)                  │    │
│  │  ├── EngagementEvent (new)                             │    │
│  │  ├── GeneratedAssessment (new)                         │    │
│  │  └── FacultyDashboardMetrics (aggregated view)         │    │
│  └────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                               ↕
                    (Future: Azure ML Endpoint)
                               ↕
┌─────────────────────────────────────────────────────────────────┐
│              Azure Machine Learning (Future)                    │
│  ├── Risk prediction model endpoint                            │
│  ├── CLO-wise performance prediction                           │
│  └── Recommendation generation                                 │
│                                                                 │
│  Integration Point: Flask backend queries via HTTP              │
│  Data Flow: Engineered features → ML endpoint → predictions    │
└─────────────────────────────────────────────────────────────────┘
```

## Component Boundaries

### Moodle Local Plugin

| Responsibility | Implementation | Communicates With |
|----------------|----------------|-------------------|
| **Event Capture** | Event observers in `classes/observer.php` listen to Moodle events (`\core\event\course_module_completion_updated`, `\core\event\user_loggedin`, `\mod_resource\event\course_module_viewed`) | Flask API via Moodle curl class (POST to `/api/engagement/events`) |
| **UI Rendering** | Block plugin or report plugin displays faculty dashboard, embeds data from Flask API | Flask API via AJAX or server-side curl (GET from `/api/dashboard/faculty/{course_id}`) |
| **Scheduled Sync** | Adhoc/scheduled task queries Moodle logs API, sends batch data to Flask | Moodle core APIs (`core_course_get_contents`, `report_log_get_log_records`) + Flask API |
| **Web Service Exposure** | External functions in `classes/external/` expose plugin data to Python backend | Called by Flask backend's existing `MoodleUserManager`, `MoodleCourseManager` classes |
| **Assessment Display** | UI component fetches auto-generated assessments from Flask API | Flask API (`GET /api/assessments/{course_id}`) |

**Key Constraint:** Moodle plugin MUST use web service APIs only — no direct database access. All course data, user data, and logs retrieved via `core_*` web service functions.

### Flask REST API

| Responsibility | Implementation | Communicates With |
|----------------|----------------|-------------------|
| **Engagement Ingestion** | `POST /api/engagement/events` receives event payloads from Moodle plugin | Moodle plugin (receives POST requests) |
| **Data Aggregation** | Processing layer aggregates engagement events by student, course, CLO, time period | Internal: Database layer |
| **Assessment Generation** | Uses existing NLP models (spaCy, BART-large-mnli) + question bank to auto-generate assessments | Moodle web service API to fetch question bank data |
| **Faculty Dashboard API** | `GET /api/dashboard/faculty/{course_id}` returns raw metrics (login counts, time spent, completion rates, CLO coverage) | Moodle plugin UI (serves GET requests) |
| **CLO Extraction/Mapping** | Existing endpoints (`/api/courses/{id}/extract-clos`, `/api/courses/{id}/map-activities`) | Moodle plugin (receives POST requests with PDFs) |
| **Feature Engineering** | Pre-processes engagement data into ML-ready features for future Azure ML integration | Internal: Prepares but doesn't consume |

**Key Constraint:** Flask API acts as external service, not embedded in Moodle. Runs as standalone process on port 8000.

### Database (SQLite/SQLAlchemy)

| Table/Model | Responsibility | Related Components |
|-------------|---------------|-------------------|
| **Course, CLO, Activity** | Existing models for CLO extraction/mapping workflow | Flask API (existing functionality) |
| **EngagementEvent** (new) | Stores granular, timestamped engagement events from Moodle | Flask API ingestion + aggregation |
| **GeneratedAssessment** (new) | Stores auto-generated assessments with CLO mappings | Flask API generation + Moodle plugin display |
| **FacultyDashboardMetrics** (new or view) | Aggregated metrics queryable by course, student, CLO, time period | Flask API dashboard endpoint |

**Schema Requirements for ML Readiness:**
- Timestamped events (UTC datetime, indexed)
- Event type taxonomy (login, view, completion, download, time_on_page)
- Granular metadata (course_id, user_id, module_id, clo_id, session_id)
- Nullable prediction fields for future ML outputs (risk_score, predicted_clo_performance)

### Azure ML Integration (Future)

| Responsibility | Integration Point | Data Flow |
|----------------|------------------|-----------|
| **Risk Prediction** | Flask backend calls Azure ML REST endpoint with engineered features | Flask → Azure ML → Flask (store predictions in DB) |
| **CLO Performance Prediction** | Flask backend queries ML endpoint for CLO-wise student performance forecasts | Same pattern as risk prediction |
| **Recommendation Generation** | Flask backend sends student context, receives personalized recommendations | Same pattern; recommendations stored in new table |

**Design for Future:**
- Flask API includes `ml_client.py` module (stubbed now, implemented later) with interface for Azure ML calls
- Database includes nullable columns for prediction outputs (`risk_score`, `predicted_grade`, `recommendations_json`)
- Dashboard API can return predictions when available (gracefully degrades if null)

## Data Flow

### Engagement Event Flow (Real-time)

```
1. Student completes module in Moodle
   ↓
2. Moodle core triggers \core\event\course_module_completion_updated
   ↓
3. Plugin event observer captures event in classes/observer.php
   ↓
4. Observer method constructs JSON payload:
   {
     "event_type": "course_module_completion",
     "timestamp": "2026-02-08T14:32:00Z",
     "user_id": 123,
     "course_id": 456,
     "module_id": 789,
     "context": {"module_type": "assign", "grade": 95}
   }
   ↓
5. Observer uses curl class to POST to Flask API:
   $curl = new \curl();
   $response = $curl->post('http://localhost:8000/api/engagement/events', $payload);
   ↓
6. Flask API receives POST, validates payload
   ↓
7. Flask creates EngagementEvent record in database
   ↓
8. Flask responds 201 Created (observer logs success/failure)
```

**Why Event Observers:**
- Real-time capture: Events sent immediately when they occur
- One-way communication: Observers don't block Moodle operations
- Non-transactional: Called after DB commit, safe for external HTTP calls
- Appropriate use: Genuine Moodle events (not plugin-to-plugin communication)

**Fallback: Scheduled Task**
- Runs every 15 minutes (configurable)
- Queries Moodle log API for events since last sync
- Sends batch payload to Flask API
- Use case: Catch events missed due to network failures, historical backfill

### Engagement Data Retrieval Flow (Batch)

```
1. Scheduled task in Moodle plugin executes (cron trigger)
   ↓
2. Task calls Moodle web service API:
   - report_log_get_log_records (engagement logs)
   - core_completion_get_activities_completion_status (completions)
   - core_course_get_contents (module metadata)
   ↓
3. Task transforms Moodle log format to engagement event format
   ↓
4. Task batches events (e.g., 100 events per request)
   ↓
5. Task POSTs batch to Flask API /api/engagement/events/batch
   ↓
6. Flask API deduplicates (checks event_id or timestamp+user+module)
   ↓
7. Flask API stores new events, returns count of inserted records
   ↓
8. Task logs sync status, updates last_sync_time in plugin config
```

**Why Scheduled Tasks:**
- Batch efficiency: Reduces HTTP overhead for high-volume sync
- Historical data: Can query arbitrary time ranges
- Reliability: Recovers from transient failures
- Complementary to event observers: Serves different use case

### Assessment Generation Flow

```
1. Faculty triggers assessment generation in Moodle UI
   ↓
2. Moodle plugin calls Flask API:
   POST /api/assessments/generate
   {
     "course_id": 456,
     "clo_ids": [1, 2, 3],
     "difficulty_level": "medium",
     "question_count": 10,
     "source": "auto_generated"  // or "question_bank"
   }
   ↓
3. Flask API retrieves verified CLOs for course
   ↓
4. If source="auto_generated":
   - Flask fetches module content from Moodle (via web service API)
   - Uses existing NLP models (spaCy, BART) to extract key concepts
   - Generates questions aligned to CLO Bloom's levels
   - Stores in GeneratedAssessment table
   ↓
5. If source="question_bank":
   - Flask calls Moodle web service to fetch question bank
   - Uses existing clo_mapper logic to match questions to CLOs
   - Filters by difficulty and Bloom's level
   - Stores selected questions in GeneratedAssessment table
   ↓
6. Flask responds with assessment JSON:
   {
     "assessment_id": 999,
     "questions": [
       {"text": "...", "clo_id": 1, "blooms_level": "apply", "type": "multiple_choice"},
       ...
     ]
   }
   ↓
7. Moodle plugin displays assessment in UI for faculty review/editing
```

**Why Flask for Generation:**
- Reuses existing NLP models (spaCy, BART-large-mnli already loaded)
- Separates heavy computation from Moodle web server
- NLP libraries (Python) more mature than PHP alternatives

### Faculty Dashboard Flow

```
1. Faculty opens dashboard in Moodle (block or report plugin)
   ↓
2. Moodle plugin UI makes AJAX request:
   GET /api/dashboard/faculty/456?period=last_7_days
   ↓
3. Flask API queries database:
   - EngagementEvent table (filtered by course_id, timestamp range)
   - Aggregates by event_type, user_id, clo_id
   - Calculates metrics:
     * Login count per student
     * Time spent per module (sum of time_on_page events)
     * Completion rate per CLO (completed events / total activities)
     * CLO coverage (% of CLOs with at least one activity completion)
   ↓
4. Flask responds with JSON:
   {
     "course_id": 456,
     "period": "last_7_days",
     "metrics": {
       "overall": {"login_count": 245, "avg_time_spent_mins": 120, ...},
       "by_student": [ {"user_id": 123, "login_count": 12, ...}, ... ],
       "by_clo": [ {"clo_id": 1, "completion_rate": 0.85, ...}, ... ]
     }
   }
   ↓
5. Moodle plugin UI renders data (charts, tables, filters)
```

**Why Raw Metrics (No ML Yet):**
- Immediate value: Faculty gets actionable insights now
- Data quality validation: Reveals issues in event capture before ML
- Establishes baseline: ML predictions later compared to raw metrics

## Patterns to Follow

### Pattern 1: Event Observer with curl for Real-time Sync

**What:** Capture Moodle events and immediately POST to Flask API.

**When:** For high-value, real-time events (completions, logins, resource views).

**Example:**

```php
// local/adaptivelearning/classes/observer.php
namespace local_adaptivelearning;

class observer {
    public static function module_completion(\core\event\course_module_completion_updated $event) {
        global $CFG;

        // Construct payload
        $payload = json_encode([
            'event_type' => 'course_module_completion',
            'timestamp' => date('c', $event->timecreated),
            'user_id' => $event->relateduserid,
            'course_id' => $event->courseid,
            'module_id' => $event->contextinstanceid,
            'context' => [
                'completionstate' => $event->other['completionstate']
            ]
        ]);

        // Send to Flask API
        $curl = new \curl();
        $options = [
            'CURLOPT_HTTPHEADER' => ['Content-Type: application/json'],
            'CURLOPT_TIMEOUT' => 5  // Don't block Moodle operations
        ];

        try {
            $response = $curl->post(
                $CFG->local_adaptivelearning_api_url . '/api/engagement/events',
                $payload,
                $options
            );

            // Log errors but don't throw (non-critical)
            if ($curl->get_errno()) {
                error_log("Engagement event sync failed: " . $curl->error);
            }
        } catch (\Exception $e) {
            error_log("Engagement event exception: " . $e->getMessage());
        }
    }
}
```

**Critical:** Set short timeout (5s) to prevent Moodle slowdowns. Log failures for scheduled task recovery.

### Pattern 2: Scheduled Task for Batch Sync

**What:** Periodic task queries Moodle logs and syncs batch data.

**When:** Fallback for missed events, historical backfill, low-priority events.

**Example:**

```php
// local/adaptivelearning/classes/task/sync_engagement.php
namespace local_adaptivelearning\task;

class sync_engagement extends \core\task\scheduled_task {
    public function get_name() {
        return get_string('sync_engagement_task', 'local_adaptivelearning');
    }

    public function execute() {
        global $CFG, $DB;

        // Get last sync time from config
        $last_sync = get_config('local_adaptivelearning', 'last_sync_time') ?: time() - 3600;

        // Query Moodle logs (via web service API pattern)
        $logs = $this->get_engagement_logs($last_sync, time());

        if (empty($logs)) {
            return;  // No new data
        }

        // Batch events (100 per request)
        $batches = array_chunk($logs, 100);

        $curl = new \curl();
        foreach ($batches as $batch) {
            $payload = json_encode(['events' => $batch]);
            $response = $curl->post(
                $CFG->local_adaptivelearning_api_url . '/api/engagement/events/batch',
                $payload,
                ['CURLOPT_HTTPHEADER' => ['Content-Type: application/json']]
            );

            // Log response
            mtrace("Synced " . count($batch) . " events");
        }

        // Update last sync time
        set_config('last_sync_time', time(), 'local_adaptivelearning');
    }

    private function get_engagement_logs($from, $to) {
        // Use Moodle web service APIs here
        // Example: report_log_get_log_records, core_completion_get_activities_completion_status
        // Transform to standardized engagement event format
        return [];  // Stub
    }
}
```

### Pattern 3: Web Service Exposure for Flask Backend

**What:** Expose plugin data via Moodle web service API so Flask backend can query.

**When:** Flask needs Moodle data (question bank, module content, user lists).

**Example:**

```php
// local/adaptivelearning/classes/external/get_question_bank.php
namespace local_adaptivelearning\external;

use external_api;
use external_function_parameters;
use external_value;
use external_multiple_structure;

class get_question_bank extends external_api {
    public static function execute_parameters() {
        return new external_function_parameters([
            'course_id' => new external_value(PARAM_INT, 'Course ID'),
            'clo_id' => new external_value(PARAM_INT, 'CLO ID', VALUE_OPTIONAL)
        ]);
    }

    public static function execute($course_id, $clo_id = null) {
        global $DB;

        // Validate parameters
        $params = self::validate_parameters(self::execute_parameters(), [
            'course_id' => $course_id,
            'clo_id' => $clo_id
        ]);

        // Query question bank (via Moodle APIs)
        // Filter by CLO if provided
        $questions = [];  // Fetch logic here

        return $questions;
    }

    public static function execute_returns() {
        return new external_multiple_structure(
            new external_single_structure([
                'id' => new external_value(PARAM_INT, 'Question ID'),
                'text' => new external_value(PARAM_TEXT, 'Question text'),
                'type' => new external_value(PARAM_TEXT, 'Question type'),
                'difficulty' => new external_value(PARAM_TEXT, 'Difficulty level')
            ])
        );
    }
}
```

```php
// local/adaptivelearning/db/services.php
$functions = [
    'local_adaptivelearning_get_question_bank' => [
        'classname' => 'local_adaptivelearning\external\get_question_bank',
        'methodname' => 'execute',
        'description' => 'Get question bank filtered by course and CLO',
        'type' => 'read',
        'ajax' => true,
        'services' => [MOODLE_OFFICIAL_MOBILE_SERVICE]
    ]
];
```

**Why:** Flask backend can now call this via existing `MoodleCourseManager` pattern.

### Pattern 4: Flask API Endpoint for Engagement Ingestion

**What:** Flask endpoint receives and validates engagement events from Moodle.

**When:** All engagement data ingestion (real-time observer calls, batch sync).

**Example:**

```python
# app.py (Flask API)
from flask import request, abort
from datetime import datetime

@app.route('/api/engagement/events', methods=['POST'])
def receive_engagement_event():
    data = request.get_json()

    # Validate payload
    required_fields = ['event_type', 'timestamp', 'user_id', 'course_id']
    if not all(field in data for field in required_fields):
        abort(400, description="Missing required fields")

    # Parse timestamp
    try:
        timestamp = datetime.fromisoformat(data['timestamp'].replace('Z', '+00:00'))
    except ValueError:
        abort(400, description="Invalid timestamp format")

    # Create EngagementEvent record
    event = EngagementEvent(
        event_type=data['event_type'],
        timestamp=timestamp,
        user_id=data['user_id'],
        course_id=data['course_id'],
        module_id=data.get('module_id'),
        context=data.get('context', {})
    )

    db.session.add(event)
    db.session.commit()

    return {"status": "success", "event_id": event.id}, 201

@app.route('/api/engagement/events/batch', methods=['POST'])
def receive_engagement_events_batch():
    data = request.get_json()
    events = data.get('events', [])

    if not events:
        abort(400, description="No events provided")

    # Validate and deduplicate
    created_count = 0
    for event_data in events:
        # Check for duplicate (by timestamp + user + module)
        existing = EngagementEvent.query.filter_by(
            timestamp=event_data['timestamp'],
            user_id=event_data['user_id'],
            module_id=event_data.get('module_id')
        ).first()

        if existing:
            continue  # Skip duplicate

        event = EngagementEvent(**event_data)
        db.session.add(event)
        created_count += 1

    db.session.commit()

    return {"status": "success", "created": created_count}, 201
```

## Anti-Patterns to Avoid

### Anti-Pattern 1: Direct Moodle Database Access from Plugin

**What:** Plugin queries Moodle database tables directly (e.g., `SELECT * FROM mdl_log`).

**Why bad:**
- Violates Moodle's API-first architecture
- Breaks in Moodle version upgrades (table schema changes)
- Bypasses Moodle's permission and capability system
- Can't leverage Moodle's caching layer

**Instead:** Always use Moodle web service APIs (`core_*` functions) or DML API (`$DB->get_records()` within Moodle context).

### Anti-Pattern 2: Synchronous ML Predictions in Event Observers

**What:** Event observer calls Azure ML endpoint and waits for response before returning.

**Why bad:**
- Blocks Moodle operations (observers run in request lifecycle)
- Adds latency to student-facing actions (module completion takes 500ms+)
- ML endpoint failures crash student workflows
- Violates observer best practice (quick, non-blocking)

**Instead:** Store engagement event in observer, run ML predictions in Flask API asynchronously (background task or scheduled task), surface predictions in dashboard later.

### Anti-Pattern 3: Storing Engagement Data in Moodle Database

**What:** Plugin creates custom Moodle database tables for engagement events.

**Why bad:**
- Bloats Moodle database (high-volume event stream)
- Complicates Moodle backups/migrations
- Harder to query for analytics (Moodle DB optimized for LMS operations, not analytics)
- Prevents future migration to analytics-specific DB (e.g., PostgreSQL, BigQuery)

**Instead:** Stream events to Flask API, store in dedicated database designed for time-series analytics.

### Anti-Pattern 4: Tight Coupling Between Moodle Plugin and Flask API

**What:** Plugin hardcodes Flask API URL, depends on specific Flask response format, breaks if Flask changes.

**Why bad:**
- Requires Moodle plugin update every time Flask API evolves
- Can't version Flask API independently
- Makes testing harder (can't mock Flask responses)

**Instead:**
- Use config setting for Flask API URL (`$CFG->local_adaptivelearning_api_url`)
- Define contract (JSON schema) for API requests/responses
- Flask API versions endpoints (`/api/v1/engagement/events`) for backward compatibility
- Plugin gracefully degrades if Flask API unavailable (log error, retry later)

### Anti-Pattern 5: Overusing Event Observers for Plugin Communication

**What:** Using event observers to pass data between plugin components (e.g., trigger observer to update UI).

**Why bad:**
- Events are for real events, not internal messaging
- Creates "execution at a distance" (hard to debug)
- Performance overhead (event dispatcher propagates to all observers)
- Moodle documentation explicitly warns against this

**Instead:** Use callbacks, direct function calls, or dependency injection for intra-plugin communication. Reserve event observers for genuine Moodle events (user actions, system events).

## Build Order Recommendations

Based on component dependencies and data flow, suggested build order:

### Phase 1: Engagement Data Pipeline Foundation
1. **Flask API: Engagement event ingestion endpoint** (`POST /api/engagement/events`)
   - Database model: `EngagementEvent` (event_type, timestamp, user_id, course_id, module_id, context JSON)
   - Validation logic, deduplication
   - Batch endpoint (`POST /api/engagement/events/batch`)

2. **Moodle Plugin: Event observer skeleton**
   - Plugin structure (`local/adaptivelearning/`)
   - `db/events.php` with 2-3 key events (course_module_completion, user_loggedin)
   - `classes/observer.php` with curl POST to Flask API
   - Config for Flask API URL

3. **Test:** Trigger module completion in Moodle, verify event appears in Flask database

**Why first:** Establishes data pipeline before building features that consume data. Allows parallel work on dashboard while accumulating real engagement data.

### Phase 2: Scheduled Task for Reliability
4. **Moodle Plugin: Scheduled task for batch sync**
   - `classes/task/sync_engagement.php`
   - Query Moodle logs via web service API
   - Batch POST to Flask API
   - Config for last_sync_time

5. **Test:** Disable event observer, trigger events, run scheduled task, verify batch sync works

**Why second:** Provides fallback mechanism before relying on real-time observers. Allows backfill of historical data.

### Phase 3: Faculty Dashboard (Raw Metrics)
6. **Flask API: Dashboard aggregation endpoint** (`GET /api/dashboard/faculty/{course_id}`)
   - Query `EngagementEvent` table, aggregate by student/CLO
   - Calculate login counts, time spent, completion rates
   - Response includes raw metrics (no ML predictions yet)

7. **Moodle Plugin: Dashboard UI component**
   - Block plugin or report plugin
   - AJAX call to Flask API
   - Render charts/tables (use Moodle's charting library or Chart.js)

8. **Test:** Open dashboard, verify metrics match engagement data

**Why third:** Immediate value for faculty. Validates data quality. Establishes UI framework for future ML predictions.

### Phase 4: Assessment Generation (Auto-generate from Content)
9. **Flask API: Content-to-assessment generation** (`POST /api/assessments/generate`)
   - Reuse existing NLP models (spaCy, BART) for concept extraction
   - Generate questions aligned to CLO Bloom's levels
   - Database model: `GeneratedAssessment` (course_id, clo_id, question_text, type, blooms_level)

10. **Moodle Plugin: Web service for module content** (`local_adaptivelearning_get_module_content`)
    - Expose module content to Flask API
    - Flask can query for source material

11. **Test:** Trigger generation, verify questions align with CLOs

**Why fourth:** Builds on NLP foundation. Doesn't depend on engagement data.

### Phase 5: Assessment Generation (Question Bank Selection)
12. **Moodle Plugin: Web service for question bank** (`local_adaptivelearning_get_question_bank`)
    - Expose question bank filtered by course/CLO

13. **Flask API: Question bank filtering logic**
    - Use existing `clo_mapper` logic to match questions to CLOs
    - Filter by difficulty, Bloom's level

14. **Test:** Trigger generation with `source=question_bank`, verify questions from bank

**Why fifth:** Depends on content generation patterns. More complex (requires Moodle question bank API integration).

### Phase 6: Azure ML Integration (Stub for Future)
15. **Flask API: ML client module** (`ml_client.py`)
    - Stub interface for Azure ML endpoints
    - Methods: `predict_risk(user_id, course_id)`, `predict_clo_performance(user_id, clo_id)`
    - Returns dummy data for now

16. **Database: Add prediction columns**
    - `EngagementEvent`: nullable `risk_score`, `predicted_clo_performance` JSON
    - New table: `MLPredictions` (user_id, course_id, prediction_type, score, timestamp)

17. **Dashboard API: Include prediction fields** (if not null)
    - Dashboard response includes `predictions` key with ML outputs

18. **Test:** Mock ML responses, verify dashboard displays predictions

**Why last:** Doesn't block core features. Can be implemented when Azure ML is ready. Architecture supports it now.

## Future Azure ML Integration Architecture

### Integration Point Design

**Decoupled Pattern:** Flask backend acts as orchestrator between Moodle and Azure ML.

```
Moodle → Flask API → Azure ML Endpoint
  ↓         ↓              ↓
  UI      Database      Predictions
```

**Flask API responsibilities:**
- Feature engineering: Transform raw `EngagementEvent` data into ML features (e.g., "time_spent_last_7_days", "completion_rate_per_clo", "login_frequency")
- Batch prediction: Scheduled task queries Azure ML for all students in a course (nightly)
- On-demand prediction: Dashboard request triggers real-time Azure ML call for specific student
- Caching: Store predictions in database, refresh periodically (avoid repeated ML calls)

**Azure ML endpoint contract (future):**

```json
// Request to Azure ML
POST https://<endpoint>.azureml.net/score
Authorization: Bearer <key>
Content-Type: application/json

{
  "data": [
    {
      "user_id": 123,
      "course_id": 456,
      "features": {
        "login_count_7d": 8,
        "time_spent_total_mins": 240,
        "completion_rate": 0.75,
        "clo_coverage": [0.8, 0.6, 0.9],  // Per-CLO completion
        "avg_grade": 85.3
      }
    }
  ]
}

// Response from Azure ML
{
  "predictions": [
    {
      "user_id": 123,
      "risk_score": 0.23,  // 0-1, higher = more at-risk
      "clo_performance": [0.85, 0.72, 0.91],  // Per-CLO predicted final grade
      "recommendations": [
        {"type": "remedial", "clo_id": 2, "material_id": 789},
        {"type": "practice", "clo_id": 2, "material_id": 790}
      ]
    }
  ]
}
```

**Flask API stores predictions:**

```python
# ml_client.py (future implementation)
class AzureMLClient:
    def __init__(self, endpoint_url, api_key):
        self.endpoint_url = endpoint_url
        self.api_key = api_key

    def predict_risk(self, features):
        """Call Azure ML risk prediction endpoint"""
        response = requests.post(
            f"{self.endpoint_url}/score",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={"data": [features]}
        )
        return response.json()['predictions'][0]

    def engineer_features(self, user_id, course_id):
        """Transform engagement events into ML features"""
        # Query EngagementEvent table
        events = EngagementEvent.query.filter_by(
            user_id=user_id,
            course_id=course_id
        ).all()

        # Calculate features
        login_count_7d = len([e for e in events if e.event_type == 'user_loggedin' and is_within_7_days(e.timestamp)])
        # ... more feature engineering

        return {
            "user_id": user_id,
            "course_id": course_id,
            "features": {
                "login_count_7d": login_count_7d,
                # ... more features
            }
        }

# Scheduled task or on-demand endpoint
@app.route('/api/predictions/refresh/<int:course_id>', methods=['POST'])
def refresh_predictions(course_id):
    ml_client = AzureMLClient(
        endpoint_url=os.getenv('AZURE_ML_ENDPOINT'),
        api_key=os.getenv('AZURE_ML_KEY')
    )

    # Get all students in course
    students = get_course_students(course_id)  # Via Moodle API

    for student in students:
        # Engineer features
        features = ml_client.engineer_features(student['id'], course_id)

        # Call Azure ML
        prediction = ml_client.predict_risk(features)

        # Store in database
        ml_prediction = MLPrediction(
            user_id=student['id'],
            course_id=course_id,
            prediction_type='risk_score',
            score=prediction['risk_score'],
            details=prediction  # Full JSON
        )
        db.session.add(ml_prediction)

    db.session.commit()
    return {"status": "success", "updated": len(students)}
```

**Dashboard serves predictions:**

```python
@app.route('/api/dashboard/faculty/<int:course_id>')
def faculty_dashboard(course_id):
    # ... existing raw metrics aggregation ...

    # Add predictions if available
    predictions = MLPrediction.query.filter_by(
        course_id=course_id,
        prediction_type='risk_score'
    ).all()

    response['predictions'] = {
        'available': len(predictions) > 0,
        'by_student': [
            {
                'user_id': p.user_id,
                'risk_score': p.score,
                'updated_at': p.timestamp.isoformat()
            }
            for p in predictions
        ]
    }

    return response
```

**Moodle dashboard UI shows predictions:**

```javascript
// Moodle AJAX call
$.get('/api/dashboard/faculty/456', function(data) {
    // Render raw metrics
    renderMetrics(data.metrics);

    // Render predictions if available
    if (data.predictions.available) {
        renderPredictions(data.predictions.by_student);
    } else {
        showMessage("ML predictions not yet available. Check back later.");
    }
});
```

## Scalability Considerations

| Concern | At 100 users | At 1,000 users | At 10,000 users |
|---------|--------------|----------------|-----------------|
| **Engagement Event Volume** | ~10K events/day (manageable in SQLite) | ~100K events/day (consider PostgreSQL) | ~1M events/day (PostgreSQL + partitioning or time-series DB) |
| **Event Observer HTTP Calls** | Synchronous curl (5s timeout) | Add retry queue (failed events go to scheduled task) | Background job queue (e.g., Redis + Celery) |
| **Dashboard Query Performance** | Direct queries on `EngagementEvent` table | Add indexes on (course_id, timestamp), (user_id, course_id) | Materialized views or pre-aggregated tables (refresh nightly) |
| **Flask API Concurrency** | Flask development server (single-threaded) | Gunicorn with 4 workers | Gunicorn + load balancer, horizontal scaling |
| **NLP Model Memory** | Single instance (~2GB RAM for BART-large-mnli) | Same (models shared across workers) | Consider model quantization or distillation for smaller footprint |
| **Azure ML Endpoint Calls** | On-demand per student | Batch predictions (nightly for all students) | Batch + caching layer (Redis), stale predictions acceptable for 24h |

### Migration Path: SQLite → PostgreSQL

When scaling beyond 1,000 users:

1. **Database migration:**
   - Install PostgreSQL
   - Update `app.config['SQLALCHEMY_DATABASE_URI']` to PostgreSQL connection string
   - Use Alembic for schema migrations (preserves data)
   - Add indexes: `CREATE INDEX idx_engagement_course_time ON engagement_event(course_id, timestamp DESC);`

2. **Partitioning:**
   - Partition `EngagementEvent` by month (PostgreSQL native partitioning)
   - Archive old partitions to cold storage (S3, Azure Blob) after 1 year

3. **Read replicas:**
   - Dashboard queries hit read replica
   - Write operations (event ingestion) hit primary

**Don't prematurely optimize:** SQLite handles 100K events/day easily. Only migrate when queries slow down (>500ms) or write throughput becomes bottleneck.

## Key Architectural Decisions

| Decision | Rationale | Trade-offs |
|----------|-----------|-----------|
| **Event observers for real-time sync** | Immediate engagement capture, no polling delay | Adds HTTP latency to Moodle operations (mitigated by short timeout) |
| **Scheduled task as fallback** | Reliability against network failures, historical backfill | Adds complexity (two sync mechanisms to maintain) |
| **Flask API owns engagement data** | Separation of concerns (Moodle = LMS, Flask = analytics), easier to scale analytics independently | Requires synchronization, potential data consistency issues |
| **No direct Moodle DB access** | Future-proof against Moodle upgrades, respects Moodle architecture | Slower data access (web service API overhead), can't leverage Moodle's DB optimizations |
| **Raw metrics dashboard before ML** | Immediate value, validates data quality, establishes baseline | Delays ML features, but reduces risk of building ML on bad data |
| **SQLite for now, PostgreSQL later** | Simplicity in early stages, matches existing setup | Migration effort later, but avoids premature optimization |
| **Stub Azure ML integration** | Design for future without building it now, keeps architecture ML-ready | Adds unused code initially, but prevents rework later |

## Sources

### Official Moodle Documentation (MEDIUM-HIGH Confidence)
- [Events API - MoodleDocs](https://docs.moodle.org/dev/Events_API)
- [Component Communication - Moodle Developer Resources](https://moodledev.io/general/development/policies/component-communication)
- [Local Plugins - Moodle Developer Resources](https://docs.moodle.org/dev/Local_plugins)
- [Writing a New Service - Moodle Developer Resources](https://docs.moodle.org/dev/Web_services_API)
- [Machine Learning Backends - Moodle Developer Resources](https://moodledev.io/docs/4.4/apis/plugintypes/mlbackend)

### Community Resources and Examples (MEDIUM Confidence)
- [How to Create a Moodle Event Listener as a Local Plugin - LD Talent Blog](https://blog.ldtalentwork.com/2021/11/08/how-to-create-a-moodle-event-listener-as-a-local-plug-in/)
- [Getting Events API Observer to Send HTTP GET Request - Moodle Forums](https://moodle.org/mod/forum/discuss.php?d=431800)
- [Moodle Webhooks Plugin - GitHub](https://github.com/valentineus/moodle-webhooks)
- [Event Trigger Plugin - Catalyst](https://github.com/catalyst/moodle-tool_trigger)

### Analytics and Engagement Tracking (MEDIUM Confidence)
- [7 Best Moodle Reporting Plugins for Learning Analytics - Edwiser](https://edwiser.org/blog/7-best-moodle-reporting-plugins-for-learning-analytics/)
- [Engagement Analytics Plugin - MoodleDocs](https://docs.moodle.org/22/en/Engagement_Analytics_Plugin)
- [Learning Analytics for Moodle - Moodle Official](https://moodle.com/functionality-with-moodle/learning-analytics-for-moodle/)

### Web Services and External APIs (MEDIUM Confidence)
- [Using Web Services API in Moodle - Moodle US Support](https://supportus.moodle.com/support/solutions/articles/80001016973-using-the-web-services-application-programming-interface-api-in-moodle)
- [RESTful Protocol Plugin - Moodle Plugins Directory](https://moodle.org/plugins/webservice_restful)

**Note:** Official Moodle developer documentation (moodledev.io, docs.moodle.org) was not directly accessible via WebFetch (403 errors), so confidence levels reflect reliance on web search summaries and community resources. Core architectural patterns (event observers, web services, local plugins) are well-established and stable across Moodle versions, justifying MEDIUM-HIGH confidence despite access limitations.
