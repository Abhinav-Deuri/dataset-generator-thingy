# CLOTool-PRISM System Architecture

## Overview

This document explains how the Moodle dataset generator integrates with your CLOTool-PRISM system.

---

## System Components

### 1. Data Generation Layer
**File:** `generate_moodle_dataset.py`

Generates synthetic Moodle-compatible data:
- Users (students, teachers)
- Courses
- Enrollments
- CLO frameworks
- Assignments & questions
- Grades
- Engagement events

**Uses:** Faker library for realistic names, emails, content

**Output:** 9 JSON files in `json_data/` directory

---

### 2. Data Models (app.py)

#### EngagementEvent Model
```python
class EngagementEvent(db.Model):
    event_type = db.Column(db.String(50))      # login, module_viewed, etc.
    timestamp = db.Column(db.Integer)          # Unix timestamp
    user_id = db.Column(db.Integer)            # Student ID
    course_id = db.Column(db.Integer)          # Course ID
    module_id = db.Column(db.Integer)          # Content module ID
    context = db.Column(db.JSON)               # Additional context
    
    # Unique constraint prevents duplicate events
    __table_args__ = (
        UniqueConstraint('timestamp', 'user_id', 'event_type', 'module_id'),
    )
```

**Maps to:** `engagement_events.json`

#### QuestionCLOMapping Model
```python
class QuestionCLOMapping(db.Model):
    question_id = db.Column(db.Integer)        # Question ID
    course_id = db.Column(db.Integer)          # Course ID
    clo_id = db.Column(db.Integer)             # CLO/Competency ID
    clo_text = db.Column(db.Text)              # CLO description
    confidence_score = db.Column(db.Float)     # Mapping confidence
    blooms_level = db.Column(db.String(50))    # Cognitive level
    status = db.Column(db.String(20))          # verified/unverified
    
    # Unique constraint ensures one mapping per question-course
    __table_args__ = (
        UniqueConstraint('question_id', 'course_id'),
    )
```

**Maps to:** `clo_assignments.json`

---

### 3. API Endpoints (app.py)

#### Engagement Event Endpoints

**POST /api/engagement-events**
- Create single engagement event
- Validates against EngagementEventSchema
- Enforces unique constraint

**POST /api/engagement-events/batch**
- Create multiple events
- Batch processing
- Validates against EngagementEventBatchSchema

**GET /api/engagement-events**
- Query engagement events
- Filter by user_id, course_id, event_type
- Returns paginated results

#### Question-CLO Mapping Endpoints

**POST /api/question-clo-mappings**
- Create question-CLO mapping
- Validates confidence_score
- Enforces unique constraint

**GET /api/question-clo-mappings**
- Query mappings
- Filter by course_id, question_id, status

**PATCH /api/question-clo-mappings/{mapping_id}**
- Update mapping status
- Update confidence score

---

### 4. Data Flow

```
generate_moodle_dataset.py
    ↓
json_data/ (9 JSON files)
    ↓
Load into Database
    ↓
app.py Models
    ├→ EngagementEvent
    ├→ QuestionCLOMapping
    ├→ Course
    ├→ CLO
    └→ Activity
    ↓
API Endpoints
    ├→ /api/engagement-events
    ├→ /api/question-clo-mappings
    ├→ /api/clo-extractor
    └→ /api/clo-mapper
    ↓
Dashboard & Analytics
```

---

## JSON File Schemas

### engagement_events.json
```json
{
  "event_id": 50000,
  "event_type": "module_viewed",
  "timestamp": 1704067200,
  "user_id": 1000,
  "course_id": 100,
  "module_id": 5432,
  "context": {
    "action": "view",
    "duration_seconds": 1200,
    "ip_address": "192.168.1.100"
  }
}
```

**Validation Rules:**
- `event_type` must be one of: login, module_viewed, module_completion, quiz_attempted, forum_post
- `timestamp` must be Unix timestamp (integer)
- `user_id` must exist in users table
- `course_id` must exist in courses table
- Unique constraint: (timestamp, user_id, event_type, module_id)

### clo_assignments.json
```json
{
  "course_id": 100,
  "question_id": 10000,
  "competency_id": 1,
  "clo_shortname": "CLO1",
  "clo_description": "Understand Python syntax",
  "bloom_level": "Understand",
  "confidence_score": 0.892,
  "status": "verified"
}
```

**Validation Rules:**
- `confidence_score` must be 0.0-1.0
- `status` must be "verified" or "unverified"
- `bloom_level` must be valid Bloom's level
- Unique constraint: (question_id, course_id)

---

## Database Schema

### engagement_events Table
```sql
CREATE TABLE engagement_events (
    id INTEGER PRIMARY KEY,
    event_type VARCHAR(50) NOT NULL,
    timestamp INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    course_id INTEGER,
    module_id INTEGER,
    context JSON,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (timestamp, user_id, event_type, module_id)
);
```

### question_clo_mappings Table
```sql
CREATE TABLE question_clo_mappings (
    id INTEGER PRIMARY KEY,
    question_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    clo_id INTEGER NOT NULL,
    clo_text TEXT NOT NULL,
    confidence_score FLOAT NOT NULL,
    blooms_level VARCHAR(50) NOT NULL,
    blooms_confidence FLOAT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'unverified',
    question_text TEXT,
    question_name VARCHAR(500),
    all_candidates JSON,
    reviewed_by INTEGER,
    reviewed_at INTEGER,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (question_id, course_id)
);
```

---

## Integration Steps

### Step 1: Generate Dataset
```bash
python generate_moodle_dataset.py --num-courses 5 --num-students 100
```

### Step 2: Load Engagement Events
```python
import json
from app import db, EngagementEvent

with open('json_data/engagement_events.json') as f:
    events = json.load(f)

for event in events:
    try:
        db.session.add(EngagementEvent(
            event_type=event['event_type'],
            timestamp=event['timestamp'],
            user_id=event['user_id'],
            course_id=event['course_id'],
            module_id=event['module_id'],
            context=event['context']
        ))
    except Exception as e:
        print(f"Error loading event: {e}")
        db.session.rollback()

db.session.commit()
```

### Step 3: Load Question-CLO Mappings
```python
import json
from app import db, QuestionCLOMapping

with open('json_data/clo_assignments.json') as f:
    mappings = json.load(f)

for mapping in mappings:
    try:
        db.session.add(QuestionCLOMapping(
            question_id=mapping['question_id'],
            course_id=mapping['course_id'],
            clo_id=mapping['competency_id'],
            clo_text=mapping['clo_description'],
            confidence_score=mapping['confidence_score'],
            blooms_level=mapping['bloom_level'],
            blooms_confidence=0.85,  # Default
            status=mapping['status']
        ))
    except Exception as e:
        print(f"Error loading mapping: {e}")
        db.session.rollback()

db.session.commit()
```

### Step 4: Verify Data
```python
from app import db, EngagementEvent, QuestionCLOMapping

# Check engagement events
events = EngagementEvent.query.all()
print(f"Total events: {len(events)}")

# Check mappings
mappings = QuestionCLOMapping.query.all()
print(f"Total mappings: {len(mappings)}")

# Check unique constraints
duplicate_events = db.session.query(EngagementEvent).group_by(
    EngagementEvent.timestamp,
    EngagementEvent.user_id,
    EngagementEvent.event_type,
    EngagementEvent.module_id
).having(db.func.count() > 1).all()

print(f"Duplicate events: {len(duplicate_events)}")
```

---

## API Usage Examples

### Create Engagement Event
```bash
curl -X POST http://localhost:5000/api/engagement-events \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "event_type": "module_viewed",
    "timestamp": 1704067200,
    "user_id": 1000,
    "course_id": 100,
    "module_id": 5432,
    "context": {
      "action": "view",
      "duration_seconds": 1200
    }
  }'
```

### Batch Create Events
```bash
curl -X POST http://localhost:5000/api/engagement-events/batch \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "events": [
      {
        "event_type": "login",
        "timestamp": 1704067200,
        "user_id": 1000,
        "course_id": 100
      },
      {
        "event_type": "module_viewed",
        "timestamp": 1704067300,
        "user_id": 1000,
        "course_id": 100,
        "module_id": 5432
      }
    ]
  }'
```

### Query Engagement Events
```bash
curl -X GET "http://localhost:5000/api/engagement-events?user_id=1000&course_id=100" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Create Question-CLO Mapping
```bash
curl -X POST http://localhost:5000/api/question-clo-mappings \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "question_id": 10000,
    "course_id": 100,
    "clo_id": 1,
    "clo_text": "Understand Python syntax",
    "confidence_score": 0.892,
    "blooms_level": "Understand",
    "status": "verified"
  }'
```

---

## Key Features

### Data Integrity
- ✓ Unique constraints prevent duplicates
- ✓ Foreign key relationships enforced
- ✓ Validation on all inputs
- ✓ Transaction support

### Scalability
- ✓ Batch API for bulk operations
- ✓ Indexed queries for performance
- ✓ Pagination support
- ✓ Efficient JSON storage

### Reliability
- ✓ Error handling and rollback
- ✓ Logging and monitoring
- ✓ Data validation
- ✓ Constraint enforcement

---

## Troubleshooting

### Duplicate Event Error
```
IntegrityError: (sqlite3.IntegrityError) UNIQUE constraint failed
```

**Solution:** Check for duplicate (timestamp, user_id, event_type, module_id) combinations

### Duplicate Mapping Error
```
IntegrityError: (sqlite3.IntegrityError) UNIQUE constraint failed
```

**Solution:** Check for duplicate (question_id, course_id) combinations

### Foreign Key Error
```
IntegrityError: (sqlite3.IntegrityError) FOREIGN KEY constraint failed
```

**Solution:** Ensure user_id and course_id exist in respective tables

---

## Performance Optimization

### Indexing
```sql
CREATE INDEX idx_engagement_user_course ON engagement_events(user_id, course_id);
CREATE INDEX idx_engagement_timestamp ON engagement_events(timestamp);
CREATE INDEX idx_mapping_course ON question_clo_mappings(course_id);
CREATE INDEX idx_mapping_status ON question_clo_mappings(status);
```

### Batch Operations
Use batch API for bulk inserts:
```python
# Instead of individual inserts
for event in events:
    db.session.add(EngagementEvent(...))
    db.session.commit()  # Slow!

# Use batch API
POST /api/engagement-events/batch with all events
```

### Query Optimization
```python
# Use eager loading
events = EngagementEvent.query.options(
    db.joinedload(EngagementEvent.course)
).all()

# Use pagination
events = EngagementEvent.query.paginate(page=1, per_page=100)
```

---

## Summary

The CLOTool-PRISM system consists of:

1. **Data Generation** - `generate_moodle_dataset.py` creates realistic data
2. **Data Models** - `app.py` defines database schema
3. **API Layer** - RESTful endpoints for data access
4. **Database** - SQLite/PostgreSQL with constraints
5. **Analytics** - Dashboard and reporting

**Complete workflow:**
```
Generate Data → Load into DB → Query via API → Analyze Results
```

**Get started:**
```bash
python generate_moodle_dataset.py
# Then load data using integration steps above
```

