# Phase 2: Engagement Data Pipeline - Research

**Researched:** 2026-02-09
**Domain:** Event-driven data pipelines (Moodle event observers + Flask API ingestion)
**Confidence:** HIGH for architecture patterns, MEDIUM for Moodle-specific implementation details

## Summary

Phase 2 builds a real-time engagement event pipeline with batch sync fallback. The architecture leverages Moodle's native event observer system to POST engagement data to the Flask API immediately when events occur (user logins, module completions, resource views), with a scheduled task providing 15-minute batch sync as a safety net for missed events.

The standard approach is:
1. **Real-time layer**: Moodle event observers use the built-in `curl` class to POST JSON to Flask endpoints (5-second timeout, non-blocking via error suppression)
2. **Batch fallback**: Scheduled task queries Moodle's standard log store every 15 minutes and syncs missed events
3. **Flask ingestion**: RESTful endpoint receives events, validates with marshmallow/pydantic, stores in SQLAlchemy with composite unique constraint for deduplication
4. **Query layer**: SQLAlchemy filters enable querying by student, course, CLO, and time period

**Primary recommendation:** Use Moodle's `curl` class for real-time POSTs from event observers (simple, built-in, no external dependencies), marshmallow for Flask request validation (mature, works with existing Flask-RESTful), SQLAlchemy composite unique constraints for event deduplication, and Moodle's scheduled task API for the 15-minute batch fallback.

## Standard Stack

The established libraries/tools for this domain:

### Core (Moodle Side)

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Moodle Event API | Core (3.x+) | Trigger callbacks when events occur | Native event system, zero config observers |
| Moodle curl class | Core | HTTP client for API calls | Built-in, handles SSL/proxy, consistent with Moodle patterns |
| Moodle Task API | Core (2.7+) | Scheduled/ad-hoc background jobs | Integrated with cron, handles locking/concurrency |
| Moodle Logging API (logstore_standard) | Core | Query historical events | SQL-based reader interface, performant for batch queries |

### Core (Flask Side)

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Flask-RESTful | 0.3.10+ | RESTful API resources | Already in use (existing CLO endpoints), mature |
| marshmallow | 3.20+ | Request validation & serialization | Standard for Flask, better for complex schemas than Pydantic |
| SQLAlchemy | 2.0+ | ORM with composite constraints | Already in use (Course, CLO, Activity models), native constraint support |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| Flask-Pydantic | 0.12+ | Type-hint based validation | Simpler validations if switching from marshmallow |
| bulk_insert_mappings | SQLAlchemy method | High-performance bulk inserts | Batch sync endpoint (15-min fallback) |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Moodle curl class | ReactPHP (async) | ReactPHP enables non-blocking I/O but requires external library; curl class is simpler and "good enough" for 5-sec timeout fire-and-forget |
| marshmallow | Pydantic | Pydantic is faster and uses type hints, but marshmallow has better nesting/custom validation and is more established in Flask-RESTful |
| Composite unique constraint | Application-level deduplication | DB constraint is atomic and handles race conditions; app logic requires extra queries |

**Installation:**
```bash
# Flask side (already have Flask, Flask-RESTful, SQLAlchemy)
pip install marshmallow==3.20.0
# Optionally: pip install Flask-Pydantic  (if choosing Pydantic over marshmallow)
```

## Architecture Patterns

### Recommended Project Structure

```
local/adaptivelearning/               # Moodle plugin root
├── classes/
│   ├── event/
│   │   └── observer.php              # Event callbacks (user_loggedin, course_module_completion_updated, course_module_viewed)
│   ├── task/
│   │   └── sync_engagement_events.php  # Scheduled task for 15-min batch sync
│   └── api/
│       └── engagement_client.php     # Helper class wrapping curl for Flask API calls
├── db/
│   ├── events.php                    # Event observer registration (already exists from Phase 1)
│   └── tasks.php                     # Scheduled task registration (NEW)
├── settings.php                      # Admin config for API URL, token (already exists)

app.py                                 # Flask API root
├── models.py (NEW)                   # EngagementEvent model with composite unique constraint
├── resources/
│   └── engagement.py (NEW)           # EngagementEventResource (POST /api/engagement/events)
└── schemas.py (NEW)                  # Marshmallow schemas for request validation
```

### Pattern 1: Real-Time Event Observer with Fire-and-Forget HTTP POST

**What:** Event observers call Flask API immediately when events occur, using short timeout (5 seconds) to avoid blocking Moodle request
**When to use:** All engagement events (logins, completions, views) that need near-real-time capture
**Example:**

```php
// Source: Moodle Event API docs + curl class PHPDoc
// local/adaptivelearning/classes/event/observer.php

namespace local_adaptivelearning\event;

defined('MOODLE_INTERNAL') || die();

class observer {

    public static function course_module_completion_updated(
        \core\event\course_module_completion_updated $event
    ): void {
        $data = [
            'event_type' => 'module_completion',
            'user_id' => $event->relateduserid,
            'course_id' => $event->courseid,
            'module_id' => $event->contextinstanceid,
            'timestamp' => $event->timecreated,
            'context' => [
                'completion_state' => $event->other['completionstate'] ?? null,
            ]
        ];

        self::send_to_flask_api($data);
    }

    private static function send_to_flask_api(array $data): void {
        $config = get_config('local_adaptivelearning');
        $apiurl = $config->apiurl ?? '';
        $apitoken = $config->apitoken ?? '';

        if (empty($apiurl) || empty($apitoken)) {
            debugging('Adaptive Learning: API not configured', DEBUG_DEVELOPER);
            return;
        }

        // Use Moodle's curl class with short timeout (fire-and-forget)
        $curl = new \curl();
        $curl->setHeader([
            'Authorization: Bearer ' . $apitoken,
            'Content-Type: application/json',
            'Accept: application/json'
        ]);

        // 5-second timeout: non-blocking, batch sync will catch failures
        $options = [
            'CURLOPT_TIMEOUT' => 5,
            'CURLOPT_CONNECTTIMEOUT' => 2,
        ];

        $jsondata = json_encode($data);
        $endpoint = rtrim($apiurl, '/') . '/api/engagement/events';

        try {
            $result = $curl->post($endpoint, $jsondata, $options);
            // Don't block on failures: batch sync fallback will recover
            if ($curl->get_errno()) {
                debugging("Adaptive Learning: API call failed (will retry via batch sync): " . $curl->error, DEBUG_DEVELOPER);
            }
        } catch (\Exception $e) {
            debugging("Adaptive Learning: Exception during API call: " . $e->getMessage(), DEBUG_DEVELOPER);
        }
    }
}
```

**Why this works:**
- Moodle event observers are called AFTER database transaction commits (non-internal observers), so data is already persisted
- Short timeout (5 sec) prevents blocking Moodle request thread
- Failure is acceptable: scheduled task provides recovery mechanism
- No external PHP dependencies beyond Moodle core

### Pattern 2: Scheduled Task for Batch Sync Fallback

**What:** Every 15 minutes, query Moodle's log store for recent events and POST to Flask in batches
**When to use:** Recover from real-time observer failures (network outages, Flask downtime)
**Example:**

```php
// Source: Moodle Task API docs (moodledev.io)
// local/adaptivelearning/classes/task/sync_engagement_events.php

namespace local_adaptivelearning\task;

defined('MOODLE_INTERNAL') || die();

class sync_engagement_events extends \core\task\scheduled_task {

    public function get_name() {
        return get_string('syncengagementevents', 'local_adaptivelearning');
    }

    public function execute() {
        global $DB;

        $config = get_config('local_adaptivelearning');
        $last_sync = $config->last_engagement_sync ?? (time() - 15 * 60); // Default: 15 min ago

        // Query Moodle's standard log store for events since last sync
        $sql = "SELECT * FROM {logstore_standard_log}
                WHERE eventname IN (:login, :completion, :viewed)
                  AND timecreated > :since
                ORDER BY timecreated ASC";

        $params = [
            'login' => '\core\event\user_loggedin',
            'completion' => '\core\event\course_module_completion_updated',
            'viewed' => '\core\event\course_module_viewed',
            'since' => $last_sync
        ];

        $events = $DB->get_records_sql($sql, $params);

        if (empty($events)) {
            mtrace("Adaptive Learning: No events to sync");
            return;
        }

        mtrace("Adaptive Learning: Syncing " . count($events) . " events");

        // Batch POST to Flask API (will deduplicate on Flask side)
        $batch = array_map(function($event) {
            return [
                'event_type' => self::map_event_type($event->eventname),
                'user_id' => $event->userid,
                'course_id' => $event->courseid,
                'module_id' => $event->contextinstanceid ?? null,
                'timestamp' => $event->timecreated,
                'context' => json_decode($event->other ?? '{}', true)
            ];
        }, $events);

        // POST batch to Flask (Flask handles deduplication)
        $curl = new \curl();
        $curl->setHeader([
            'Authorization: Bearer ' . $config->apitoken,
            'Content-Type: application/json',
        ]);

        $endpoint = rtrim($config->apiurl, '/') . '/api/engagement/events/batch';
        $result = $curl->post($endpoint, json_encode(['events' => $batch]), ['CURLOPT_TIMEOUT' => 30]);

        if ($curl->get_errno()) {
            mtrace("Adaptive Learning: Batch sync failed: " . $curl->error);
        } else {
            // Update last sync timestamp
            set_config('last_engagement_sync', time(), 'local_adaptivelearning');
            mtrace("Adaptive Learning: Batch sync complete");
        }
    }

    private static function map_event_type($eventname) {
        $map = [
            '\core\event\user_loggedin' => 'login',
            '\core\event\course_module_completion_updated' => 'module_completion',
            '\core\event\course_module_viewed' => 'module_viewed',
        ];
        return $map[$eventname] ?? 'unknown';
    }
}
```

```php
// db/tasks.php - Register scheduled task
$tasks = [
    [
        'classname' => 'local_adaptivelearning\task\sync_engagement_events',
        'blocking' => 0,     // Non-blocking: can run in parallel
        'minute' => '*/15',  // Every 15 minutes
        'hour' => '*',
        'day' => '*',
        'month' => '*',
        'dayofweek' => '*'
    ]
];
```

**Why this works:**
- Scheduled tasks run via cron (recommended: every 1 minute for Moodle)
- `*/15` cron pattern = every 15 minutes
- Queries Moodle's built-in log store (logstore_standard) using SQL reader interface
- Batch POST reduces API calls vs per-event
- Flask deduplication prevents duplicate events from being stored

### Pattern 3: Flask Event Ingestion with Deduplication

**What:** Flask endpoint receives engagement events (single or batch), validates schema, deduplicates via composite unique constraint
**When to use:** Both real-time POST from observers AND batch POST from scheduled task
**Example:**

```python
# Source: Flask-RESTful docs + SQLAlchemy UniqueConstraint docs
# models.py

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import UniqueConstraint
from datetime import datetime

db = SQLAlchemy()

class EngagementEvent(db.Model):
    __tablename__ = 'engagement_events'

    id = db.Column(db.Integer, primary_key=True)
    event_type = db.Column(db.String(50), nullable=False)  # login, module_completion, module_viewed
    timestamp = db.Column(db.Integer, nullable=False)       # Unix timestamp from Moodle
    user_id = db.Column(db.Integer, nullable=False)
    course_id = db.Column(db.Integer, nullable=True)        # Null for login events
    module_id = db.Column(db.Integer, nullable=True)        # Null for login events
    context = db.Column(db.JSON, nullable=True)             # Additional metadata (completion_state, etc.)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # Server receipt time

    # Composite unique constraint for deduplication (ENG-09)
    __table_args__ = (
        UniqueConstraint('timestamp', 'user_id', 'event_type', 'module_id',
                         name='uq_engagement_event'),
    )

    def __repr__(self):
        return f"<EngagementEvent {self.event_type} u{self.user_id} t{self.timestamp}>"
```

```python
# schemas.py - Marshmallow validation

from marshmallow import Schema, fields, validate, ValidationError

class EngagementEventSchema(Schema):
    event_type = fields.Str(required=True, validate=validate.OneOf(['login', 'module_completion', 'module_viewed']))
    timestamp = fields.Int(required=True)
    user_id = fields.Int(required=True)
    course_id = fields.Int(allow_none=True)
    module_id = fields.Int(allow_none=True)
    context = fields.Dict(allow_none=True)

    class Meta:
        strict = True

class EngagementEventBatchSchema(Schema):
    events = fields.List(fields.Nested(EngagementEventSchema), required=True)
```

```python
# resources/engagement.py - Flask-RESTful resource

from flask_restful import Resource, abort
from flask import request
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError
from models import db, EngagementEvent
from schemas import EngagementEventSchema, EngagementEventBatchSchema
from app import require_api_token

class EngagementEventResource(Resource):
    method_decorators = [require_api_token]

    def post(self):
        """Single event ingestion (real-time from observers)"""
        schema = EngagementEventSchema()
        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            abort(400, message=f"Validation error: {err.messages}")

        event = EngagementEvent(**data)
        try:
            db.session.add(event)
            db.session.commit()
            return {'status': 'created', 'id': event.id}, 201
        except IntegrityError:
            db.session.rollback()
            # Duplicate event: already exists (composite unique constraint)
            return {'status': 'duplicate', 'message': 'Event already recorded'}, 200

class EngagementEventBatchResource(Resource):
    method_decorators = [require_api_token]

    def post(self):
        """Batch event ingestion (scheduled task fallback)"""
        schema = EngagementEventBatchSchema()
        try:
            data = schema.load(request.get_json())
        except ValidationError as err:
            abort(400, message=f"Validation error: {err.messages}")

        events = data['events']
        inserted = 0
        duplicates = 0

        # Use bulk_insert_mappings for performance (ENG-06)
        try:
            db.session.bulk_insert_mappings(EngagementEvent, events)
            db.session.commit()
            inserted = len(events)
        except IntegrityError:
            # Fallback: insert one-by-one to handle partial duplicates
            db.session.rollback()
            for event_data in events:
                event = EngagementEvent(**event_data)
                try:
                    db.session.add(event)
                    db.session.commit()
                    inserted += 1
                except IntegrityError:
                    db.session.rollback()
                    duplicates += 1

        return {
            'status': 'batch_processed',
            'inserted': inserted,
            'duplicates': duplicates,
            'total': len(events)
        }, 201
```

**Why this works:**
- Composite unique constraint (`timestamp + user_id + event_type + module_id`) prevents duplicates at DB level (atomic, handles race conditions)
- Marshmallow validates incoming JSON before DB insert (catches malformed data early)
- Batch endpoint uses `bulk_insert_mappings` for performance (requirement ENG-06: batch sync every 15 min)
- IntegrityError on duplicate = 200 OK (idempotent: safe to retry)
- Single-event endpoint returns 201 on success, 200 on duplicate (observer doesn't need to care)

### Pattern 4: Time-on-Task Calculation from Session Views

**What:** Estimate time spent on a module by analyzing consecutive page view events (cap at 30-min idle timeout)
**When to use:** Faculty dashboard wants "time spent on module X" metric
**Example:**

```python
# Source: Learning analytics research + industry standard (30-min timeout)
# analytics/time_on_task.py

from sqlalchemy import func
from models import EngagementEvent

def calculate_time_on_task(user_id, course_id, module_id=None, start_date=None, end_date=None):
    """
    Estimate time-on-task from page view patterns (ENG-04).

    Algorithm:
    1. Fetch all 'module_viewed' events for user/course/module (ordered by timestamp)
    2. For consecutive views, compute time delta
    3. If delta > 30 minutes, assume idle (cap contribution at 0)
    4. Sum all valid deltas

    Args:
        user_id (int): Moodle user ID
        course_id (int): Moodle course ID
        module_id (int, optional): Specific module ID (None = entire course)
        start_date (datetime, optional): Filter events after this date
        end_date (datetime, optional): Filter events before this date

    Returns:
        int: Estimated seconds on task
    """
    IDLE_TIMEOUT = 30 * 60  # 30 minutes in seconds

    query = EngagementEvent.query.filter(
        EngagementEvent.event_type == 'module_viewed',
        EngagementEvent.user_id == user_id,
        EngagementEvent.course_id == course_id
    )

    if module_id:
        query = query.filter(EngagementEvent.module_id == module_id)
    if start_date:
        query = query.filter(EngagementEvent.timestamp >= start_date.timestamp())
    if end_date:
        query = query.filter(EngagementEvent.timestamp <= end_date.timestamp())

    events = query.order_by(EngagementEvent.timestamp).all()

    if len(events) < 2:
        return 0  # Need at least 2 views to calculate time

    total_time = 0
    for i in range(len(events) - 1):
        delta = events[i + 1].timestamp - events[i].timestamp
        if delta <= IDLE_TIMEOUT:
            total_time += delta
        # Else: idle timeout exceeded, don't count this interval

    return total_time
```

**Why this works:**
- Industry standard: 30-minute idle timeout for session-based time-on-task (aligns with LMS/Moodle defaults)
- Conservative estimate: only counts time between consecutive views (undercounts vs overcounts)
- Queryable by student, course, module, date range (requirement ENG-08)

### Anti-Patterns to Avoid

- **Blocking event observers**: Never use long timeouts (>5 sec) in observers; Moodle request thread blocks, degrading UX
- **Application-level deduplication**: Don't check for duplicates with SELECT before INSERT; race conditions exist, use DB constraint
- **Ignoring batch sync failures**: Scheduled task should log failures but continue; don't crash on single API error
- **Storing full Moodle event objects**: Only extract necessary fields (user_id, course_id, module_id, timestamp, context JSON); avoid bloat
- **Synchronous observer calls without timeout**: Always set CURLOPT_TIMEOUT; network issues can hang Moodle indefinitely

## Don't Hand-Roll

Problems that look simple but have existing solutions:

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| HTTP client in Moodle | Custom fsockopen/socket code | Moodle `curl` class | Handles SSL, proxies, debugging, already tested |
| Event deduplication | SELECT-then-INSERT logic | Composite `UniqueConstraint` in SQLAlchemy | Atomic at DB level, handles race conditions, simpler code |
| Request validation | Manual `isset()` / type checks | marshmallow Schema | Declarative, reusable, handles nested objects, error messages |
| Bulk inserts | Loop with individual INSERT | `bulk_insert_mappings()` | 10x faster for large batches (100+ rows), reduces DB round-trips |
| Cron scheduling | Custom cron job calling PHP script | Moodle Task API | Integrated with Moodle cron, handles locking, admin UI for monitoring |
| Time-on-task from raw logs | Custom session reconstruction | Standard 30-min idle timeout algorithm | Well-researched, aligns with Moodle/LMS standards, interpretable to faculty |

**Key insight:** Moodle's core APIs (curl, Task API, Event API, Logging API) are battle-tested across thousands of institutions. Custom implementations introduce bugs and maintenance burden. Flask ecosystem (marshmallow, SQLAlchemy) follows similar "use the framework" philosophy.

## Common Pitfalls

### Pitfall 1: Event Observers Block on Long API Calls

**What goes wrong:** Event observer makes HTTP POST with no timeout or long timeout (30+ sec), Flask API is slow/down, Moodle request hangs
**Why it happens:** Developers treat observers like background jobs, but they run synchronously in the request thread (for non-internal observers, after DB commit but before response to user)
**How to avoid:**
- Always set short timeout: `CURLOPT_TIMEOUT => 5` (5 seconds max)
- Accept failures: batch sync scheduled task recovers missed events
- Use fire-and-forget pattern: don't retry in observer, log failure and continue
**Warning signs:**
- Moodle requests taking 10+ seconds after enabling plugin
- PHP max_execution_time errors in logs
- User reports of "slow Moodle" when completing modules

### Pitfall 2: Duplicate Events from Race Conditions

**What goes wrong:** Real-time observer AND batch sync both POST the same event, Flask stores duplicate
**Why it happens:** Application-level deduplication (SELECT before INSERT) has time-of-check-time-of-use race: two requests check, both see "no event", both insert
**How to avoid:**
- Use database-level `UniqueConstraint` on composite key (timestamp + user_id + event_type + module_id)
- Catch `IntegrityError` in Flask, return 200 (idempotent success)
- Scheduled task can safely re-POST recent events; DB rejects duplicates atomically
**Warning signs:**
- Same user_id + module_id + timestamp appearing multiple times in `engagement_events` table
- Engagement metrics (login counts, completion counts) are inflated

### Pitfall 3: Timestamp Precision Mismatch

**What goes wrong:** Moodle uses Unix timestamp (seconds), but multiple events can occur in same second; composite key collision
**Why it happens:** User clicks multiple resources in rapid succession, Moodle records all with same `timecreated` (second precision)
**How to avoid:**
- Include `module_id` in composite key (distinguishes events in same second)
- For login events (no module_id), include `event_type` in key
- Accept: if user logs in twice in same second, only one event recorded (rare edge case)
**Warning signs:**
- `IntegrityError` on legitimate events (different modules, same second)
- Missing engagement events for rapid-fire module views

### Pitfall 4: Scheduled Task Doesn't Update last_sync Timestamp

**What goes wrong:** Batch sync scheduled task queries all events since plugin install on every run (15-min cron), re-processing thousands of events
**Why it happens:** Forgot to update `last_engagement_sync` config after successful batch POST
**How to avoid:**
- Use `set_config('last_engagement_sync', time(), 'local_adaptivelearning')` after successful batch POST
- Query log store with `WHERE timecreated > :since` using last_sync value
- Initialize with `get_config('local_adaptivelearning')->last_engagement_sync ?? (time() - 15*60)` (default: 15 min ago on first run)
**Warning signs:**
- Batch sync takes longer each time (linear growth)
- Flask logs show thousands of duplicate events rejected
- Database CPU spikes every 15 minutes

### Pitfall 5: Ignoring Event Context Data

**What goes wrong:** Observer POSTs minimal data (user_id, timestamp), loses completion_state or other context; can't distinguish "module started" vs "module completed"
**Why it happens:** Minimal data reduces payload size, but Moodle events contain critical metadata in `$event->other` array
**How to avoid:**
- Store `context` field (JSON) in `EngagementEvent` model
- For completions: store `completion_state` (0=incomplete, 1=complete, 2=pass, 3=fail)
- For views: store resource type (pdf, video, quiz)
- Use marshmallow `fields.Dict(allow_none=True)` for flexible context schema
**Warning signs:**
- Can't distinguish "student opened module" from "student completed module"
- Faculty dashboard shows all module views as equal (no completion tracking)

### Pitfall 6: Bulk Insert Fails on First Duplicate

**What goes wrong:** Batch sync uses `bulk_insert_mappings()`, single duplicate event causes entire batch to fail with `IntegrityError`
**Why it happens:** `bulk_insert_mappings()` is all-or-nothing; DB rejects transaction if any row violates constraint
**How to avoid:**
- Wrap `bulk_insert_mappings()` in try/except
- On `IntegrityError`, fallback to one-by-one insert loop (catches per-event errors)
- Log duplicates vs inserted counts for observability
**Warning signs:**
- Batch sync reports "0 events inserted" but no error logged
- Engagement data stops updating after first successful batch

## Code Examples

Verified patterns from official sources:

### Querying Engagement Events by Student, Course, CLO, Date Range (ENG-08)

```python
# Source: SQLAlchemy ORM query patterns + Flask-RESTful docs
# resources/engagement.py

from flask_restful import Resource
from flask import request
from models import db, EngagementEvent, Activity
from datetime import datetime

class EngagementQueryResource(Resource):
    method_decorators = [require_api_token]

    def get(self):
        """
        Query engagement events with filters.

        Query params:
            user_id (int, optional): Filter by student
            course_id (int, optional): Filter by course
            clo_id (int, optional): Filter by CLO (joins via Activity.mapped_clos)
            start_date (str, optional): ISO 8601 date (e.g., "2026-01-01")
            end_date (str, optional): ISO 8601 date
            event_type (str, optional): Filter by type (login, module_completion, module_viewed)

        Returns:
            JSON array of engagement events
        """
        user_id = request.args.get('user_id', type=int)
        course_id = request.args.get('course_id', type=int)
        clo_id = request.args.get('clo_id', type=int)
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        event_type = request.args.get('event_type')

        query = EngagementEvent.query

        if user_id:
            query = query.filter(EngagementEvent.user_id == user_id)
        if course_id:
            query = query.filter(EngagementEvent.course_id == course_id)
        if event_type:
            query = query.filter(EngagementEvent.event_type == event_type)

        # Date range filtering (convert ISO 8601 to Unix timestamp)
        if start_date:
            start_ts = int(datetime.fromisoformat(start_date).timestamp())
            query = query.filter(EngagementEvent.timestamp >= start_ts)
        if end_date:
            end_ts = int(datetime.fromisoformat(end_date).timestamp())
            query = query.filter(EngagementEvent.timestamp <= end_ts)

        # CLO filtering: join to Activity table (module_id -> Activity -> mapped_clos)
        if clo_id:
            # Subquery: find module_ids that map to this CLO
            clo_modules = db.session.query(Activity.id).filter(
                Activity.mapped_clos.contains([f"CLO {clo_id}"])  # JSON array contains
            ).subquery()
            query = query.filter(EngagementEvent.module_id.in_(clo_modules))

        events = query.order_by(EngagementEvent.timestamp.desc()).limit(1000).all()

        return {
            'events': [
                {
                    'id': e.id,
                    'event_type': e.event_type,
                    'user_id': e.user_id,
                    'course_id': e.course_id,
                    'module_id': e.module_id,
                    'timestamp': e.timestamp,
                    'context': e.context
                }
                for e in events
            ],
            'count': len(events)
        }
```

### Moodle Scheduled Task Registration

```php
// Source: Moodle Task API docs (moodledev.io/docs/4.1/apis/subsystems/task/scheduled)
// local/adaptivelearning/db/tasks.php

defined('MOODLE_INTERNAL') || die();

$tasks = [
    [
        'classname' => 'local_adaptivelearning\task\sync_engagement_events',
        'blocking' => 0,          // 0 = non-blocking, can run in parallel
        'minute' => '*/15',       // Every 15 minutes
        'hour' => '*',            // Every hour
        'day' => '*',             // Every day
        'month' => '*',           // Every month
        'dayofweek' => '*'        // Every day of week
    ]
];
```

**Note:** Moodle cron should run every 1 minute (recommended) for precise task scheduling. Task API handles locking to prevent overlapping executions.

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Ad-hoc event tracking in custom tables | Moodle Event API + standard observers | Moodle 2.6+ (2014) | Unified event system, automatic logging, pluggable storage |
| Synchronous HTTP calls in observers | Fire-and-forget with batch fallback | 2020+ (microservices era) | Resilient to network failures, doesn't block user requests |
| Application-level deduplication (SELECT-INSERT) | Database composite unique constraints | SQLAlchemy 1.0+ (2015) | Atomic, handles race conditions, simpler code |
| Manual JSON validation | Schema libraries (marshmallow, Pydantic) | 2018+ (typed Python) | Declarative, reusable, better error messages |
| Loop-based bulk inserts | `bulk_insert_mappings()` | SQLAlchemy 1.0+ (2015) | 10x faster for 100+ rows, reduces DB round-trips |

**Deprecated/outdated:**
- **Old Events API** (pre-Moodle 2.6): Deprecated, used `events_trigger()` function — use Event API with observer classes instead
- **Synchronous curl without timeout**: Older PHP tutorials omit `CURLOPT_TIMEOUT` — always set timeout in production
- **Moodle direct DB access**: Bypassing Moodle APIs — use Logging API (`logstore_standard` reader) for batch queries instead

## Open Questions

Things that couldn't be fully resolved:

1. **Should batch sync query ALL event types or only completion/views?**
   - What we know: Login events (`user_loggedin`) don't have `courseid` or `cmid` context initially (attached to session, not specific course)
   - What's unclear: Whether login events should be tracked globally or per-course (first page load after login determines course context)
   - Recommendation: Track login events without course_id (set to NULL), query by user_id + timestamp only; faculty dashboard shows "total logins" across courses

2. **How to handle time-on-task for final module view in a session?**
   - What we know: Algorithm calculates time between consecutive views (view N to view N+1)
   - What's unclear: Last view in session has no "next view" to measure against
   - Recommendation: Ignore final view (conservative estimate) OR assume average session length (5 minutes) if no subsequent view within 30 min

3. **Should event observers retry on 4xx errors vs 5xx errors?**
   - What we know: 5xx = server error (Flask down, retry makes sense); 4xx = client error (malformed data, retry won't help)
   - What's unclear: Whether to differentiate in observer (adds complexity) or treat all errors as "batch sync will handle"
   - Recommendation: Fire-and-forget for all errors (simplicity); batch sync retries everything, Flask handles validation

4. **What's the optimal batch size for bulk_insert_mappings()?**
   - What we know: 100+ rows benefits from bulk insert; memory usage scales with batch size
   - What's unclear: Whether to insert all events from 15-min window at once (could be 1000+) or chunk into smaller batches (e.g., 500 per chunk)
   - Recommendation: Start with single bulk insert (simplicity); if hitting memory limits or timeout, chunk into 500-row batches

## Sources

### Primary (HIGH confidence)

- [Moodle Events API](https://docs.moodle.org/dev/Events_API) - Event observer registration and patterns
- [Moodle Task API](https://moodledev.io/docs/4.1/apis/subsystems/task/scheduled) - Scheduled task creation and cron configuration
- [Moodle curl class PHPDoc](https://phpdoc.moodledev.io/4.1/da/d9f/classcurl.html) - HTTP client API reference
- [Moodle Logging API](https://docs.moodle.org/dev/Logging_2) - Log store querying (`logstore_standard`)
- [SQLAlchemy UniqueConstraint docs](https://docs.sqlalchemy.org/en/21/core/constraints.html) - Composite constraint syntax
- [SQLAlchemy bulk_insert_mappings](https://docs.sqlalchemy.org/en/20/_modules/examples/performance/bulk_inserts.html) - Performance optimization for batch inserts
- [marshmallow Schema validation](https://marshmallow.readthedocs.io/) - Request validation patterns

### Secondary (MEDIUM confidence)

- [How to Create Event Idempotency Keys](https://oneuptime.com/blog/post/2026-01-30-event-idempotency-keys/view) - Composite key deduplication patterns
- [PHP cURL in 2026: Production-Ready Guide](https://thelinuxcode.com/php-curl-in-2026-a-practical-productionready-guide/) - Timeout configuration and error handling
- [How to Perform Bulk Inserts With SQLAlchemy Efficiently](https://towardsdatascience.com/how-to-perform-bulk-inserts-with-sqlalchemy-efficiently-in-python-23044656b97d/) - Performance benchmarks
- [Better parameter validation in Flask with marshmallow](https://www.cameronmacleod.com/blog/better-validation-flask-marshmallow) - Flask-marshmallow integration patterns
- [Moodle forum: Getting observer to send HTTP GET](https://moodle.org/mod/forum/discuss.php?d=431800) - Community discussion on HTTP calls from observers

### Tertiary (LOW confidence)

- WebSearch results for "time on task calculation session timeout" - Industry standard 30-min idle timeout (not Moodle-specific)
- WebSearch results for "event observer non-blocking PHP" - ReactPHP mentioned but not used (curl class sufficient)

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - All libraries are Moodle core or established Flask ecosystem (marshmallow, SQLAlchemy)
- Architecture patterns: HIGH - Event API, Task API, curl class patterns verified from official Moodle docs; Flask-RESTful + SQLAlchemy patterns match existing codebase
- Pitfalls: MEDIUM - Based on general web development experience + Moodle community discussions; some edge cases unverified
- Time-on-task algorithm: MEDIUM - 30-min idle timeout is industry standard, but specific implementation varies across LMS platforms

**Research date:** 2026-02-09
**Valid until:** 2026-04-09 (60 days - stable technologies, Moodle LTS release cycle is 6 months)
