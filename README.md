# CLO-Driven Adaptive Learning System

A Moodle-integrated system that extracts Course Learning Outcomes (CLOs) from syllabi, tracks student engagement, and maps activities to CLOs using NLP. Built as a Moodle PHP plugin backed by a Flask REST API.

SIU-funded research project.

## Architecture

```
Moodle Instance                          Flask API Server
┌──────────────────────────┐             ┌──────────────────────────┐
│  local_adaptivelearning  │             │  app.py                  │
│  (PHP plugin)            │   HTTP/S    │                          │
│                          │────────────>│  Models:                 │
│  - Event observers       │  Bearer     │    Course, CLO, Activity │
│  - Batch sync task       │  token      │    EngagementEvent       │
│  - Admin settings UI     │  auth       │                          │
│                          │<────────────│  NLP Pipeline:           │
│                          │   JSON      │    spaCy + HuggingFace   │
└──────────────────────────┘             │    BART zero-shot clf    │
                                         └──────────────────────────┘
```

**Moodle plugin** (`local/adaptivelearning/`) handles event capture, UI, and scheduled tasks. **Flask API** (`app.py`) handles data storage, NLP processing, and engagement analytics.

## Features

### CLO Extraction & Mapping
- Extract CLOs from PDF syllabi using spaCy + HuggingFace transformers
- Classify Bloom's taxonomy levels with confidence scores
- Map course activities to CLOs using zero-shot classification (BART)
- Faculty verification workflow (unverified -> verified)

### Engagement Data Pipeline
- Real-time event capture: logins, module completions, resource views
- Fire-and-forget observer pattern (5-second timeout, non-blocking)
- 15-minute batch sync fallback via Moodle scheduled task
- Composite unique constraint for event deduplication
- Query endpoint with filters: student, course, CLO, date range, event type
- Time-on-task estimation from page view patterns (30-min idle timeout)

## API Endpoints

All endpoints require `Authorization: Bearer <token>` header.

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Health check |
| POST | `/api/courses/<id>/extract-clos` | Extract CLOs from PDF syllabus |
| POST | `/api/courses/<id>/map-activities` | Map activities to verified CLOs |
| PATCH | `/api/clos/<id>` | Verify/unverify a CLO |
| POST | `/api/engagement/events` | Ingest single engagement event |
| POST | `/api/engagement/events/batch` | Ingest batch of events |
| GET | `/api/engagement/query` | Query events with filters |

### Engagement Query Parameters

```
GET /api/engagement/query?user_id=1&course_id=5&event_type=module_viewed
    &start_date=2026-01-01&end_date=2026-06-30
    &clo_id=3&include_time_on_task=true
```

All parameters are optional. Results limited to 1000 records, ordered by timestamp descending.

## Setup

### Flask API

```bash
# Python 3.10+
pip install flask flask-sqlalchemy flask-restful marshmallow spacy transformers torch spacy-layout

# Download spaCy model (optional, blank English used by default)
python -m spacy download en_core_web_sm

# Set API token
export ADAPTIVE_LEARNING_API_TOKEN="your-secret-token"

# Run
python app.py
# Starts on http://localhost:8000
```

The SQLite database (`cloi_api.db`) is created automatically on first run.

### Moodle Plugin

Copy `local/adaptivelearning/` to your Moodle instance's `local/` directory, then run the Moodle upgrade.

**Plugin settings** (Site Administration > Plugins > Local plugins > Adaptive Learning):
- **API URL**: Flask API base URL (e.g., `https://your-server:8000`)
- **API Token**: Must match `ADAPTIVE_LEARNING_API_TOKEN`

**Requirements**: Moodle 5.0+, PHP 8.2+

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `ADAPTIVE_LEARNING_API_TOKEN` | Yes | Bearer token for API authentication |
| `MOODLE_TLS_VERIFY` | No | Set to `false` for local dev with self-signed certs (default: `true`) |

## Project Structure

```
.
├── app.py                  # Flask API (models, endpoints, NLP pipeline)
├── clo_extractor.py        # CLO extraction from PDFs
├── clo_mapper.py           # Activity-to-CLO mapping
├── manager.py              # Moodle web service API client
├── course_mgmt.py          # Course management utilities
├── clo_mgmt.py             # CLO management utilities
├── local/
│   └── adaptivelearning/   # Moodle plugin
│       ├── version.php
│       ├── settings.php
│       ├── lib.php
│       ├── classes/
│       │   ├── api/
│       │   │   └── engagement_client.php
│       │   ├── event/
│       │   │   └── observer.php
│       │   └── task/
│       │       └── sync_engagement_events.php
│       ├── db/
│       │   ├── access.php
│       │   ├── events.php
│       │   └── tasks.php
│       └── lang/en/
│           └── local_adaptivelearning.php
└── json_data/              # Sample data exports
```

## Data Model

### EngagementEvent

| Column | Type | Description |
|--------|------|-------------|
| `event_type` | String | `login`, `module_completion`, `module_viewed` |
| `timestamp` | Integer | Unix timestamp from Moodle |
| `user_id` | Integer | Moodle user ID |
| `course_id` | Integer | Moodle course ID (null for logins) |
| `module_id` | Integer | Moodle module ID (null for logins) |
| `context` | JSON | Additional metadata (e.g., `completion_state`) |

Deduplication: composite unique constraint on `(timestamp, user_id, event_type, module_id)`.

## License

GPL v3 (Moodle plugin). Flask API components follow the same license.

