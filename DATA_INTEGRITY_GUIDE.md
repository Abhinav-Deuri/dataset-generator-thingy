# Data Integrity & Key Behaviors Guide

## Overview

The enhanced dataset generator now includes advanced data integrity features with specific upsert and deduplication behaviors for production-ready data management.

---

## Data Structures & Key Integrity Behaviors

### 1. EngagementEvent - Deduplication via Unique Constraint

**File:** `engagement_events.json`

**Unique Constraint:** `(timestamp, user_id, event_type, module_id)`

**Behavior:** Events are deduplicated based on this composite key. If the same event (same timestamp, user, type, and module) is ingested multiple times, only one record is kept.

**Example:**
```json
{
  "event_id": 50001,
  "student_id": 10001,
  "course_id": 100,
  "event_type": "module_viewed",
  "timestamp": "2024-08-20 14:30:45",
  "duration_seconds": 180,
  "module_id": 5432,
  "resource_id": 1234,
  "session_id": "session_12345"
}
```

**Why This Matters:**
- Prevents duplicate event logging from retries or network issues
- Ensures accurate engagement metrics
- Maintains data consistency across multiple ingestion attempts

---

### 2. StudentRiskPrediction - Upsert Behavior

**File:** `student_risk_predictions.json`

**Upsert Key:** `(user_id, course_id)`

**Behavior:** For each student-course combination, there is exactly one risk prediction record. If a new prediction is generated for the same student-course pair, it updates (upserts) the existing record.

**Example:**
```json
{
  "prediction_id": 1,
  "user_id": 10001,
  "course_id": 100,
  "risk_score": 0.342,
  "risk_level": "low",
  "predicted_performance": 76.50,
  "confidence": 0.892,
  "created_at": "2024-08-20 10:00:00",
  "updated_at": "2024-08-20 14:30:00"
}
```

**Risk Levels:**
- `low` - risk_score < 0.3
- `medium` - 0.3 ≤ risk_score < 0.7
- `high` - risk_score ≥ 0.7

**Risk Score Calculation:**
```
base_risk = 1.0 - student.base_ability
engagement_factor = {"low": 0.3, "medium": 0.15, "high": 0.0}
risk_score = base_risk + engagement_factor
```

**Why This Matters:**
- Ensures one prediction per student per course
- Allows predictions to be updated as new data arrives
- Prevents duplicate prediction records
- Enables time-series tracking of risk changes

---

### 3. QuestionCLOMapping - Upsert Behavior

**File:** `clo_assignments.json`

**Upsert Key:** `(question_id, course_id)`

**Behavior:** Each question is mapped to exactly one CLO per course. If a question is remapped to a different CLO, the existing mapping is updated (upserted).

**Example:**
```json
{
  "question_id": 1,
  "quiz_id": 500,
  "course_id": 100,
  "clo_id": "CLO-1",
  "clo_description": "Students will be able to understand key concepts in Introduction to Python Programming.",
  "bloom_level": "Understand",
  "confidence_score": 0.892,
  "status": "verified"
}
```

**Status Values:**
- `verified` - Mapping has been reviewed and approved
- `unverified` - Mapping is pending review

**Why This Matters:**
- Ensures one-to-one question-to-CLO mapping per course
- Allows mappings to be updated as CLO definitions change
- Prevents orphaned or duplicate mappings
- Tracks mapping confidence for quality assurance

---

### 4. Time-on-Task Estimation

**Calculation Method:** Consecutive `module_viewed` events

**Algorithm:**
```
1. Get all module_viewed events for a student in a course
2. Sort by timestamp
3. For each consecutive pair of events:
   - Calculate time delta = event2.timestamp - event1.timestamp
   - If 0 < delta ≤ 30 minutes: add delta to total_time
   - If delta > 30 minutes: skip (idle timeout)
4. Return total_time in seconds
```

**Example:**
```
Event 1: module_viewed at 14:00:00
Event 2: module_viewed at 14:15:30  → delta = 930 sec (15.5 min) → ADD
Event 3: module_viewed at 15:00:00  → delta = 2670 sec (44.5 min) → SKIP (> 30 min)
Event 4: module_viewed at 15:05:00  → delta = 300 sec (5 min) → ADD

Total time-on-task = 930 + 300 = 1230 seconds (20.5 minutes)
```

**Why This Matters:**
- Provides accurate time-on-task metrics
- Ignores idle periods (e.g., student leaves browser open)
- Enables meaningful engagement analysis
- Supports learning analytics and intervention decisions

---

## Data Generation Process

### Step 1: Generate Base Data
```
Students → Courses → Enrollments → CLO Frameworks
```

### Step 2: Generate Activity Data
```
Assignments (with Questions) → CLO-Question Mappings (with upsert dedup)
```

### Step 3: Generate Performance Data
```
Student Attempts → Risk Predictions (with upsert behavior)
```

### Step 4: Generate Engagement Data
```
Engagement Events (with deduplication via unique constraint)
```

---

## Key Integrity Constraints

### Unique Constraints

**EngagementEvent:**
```sql
UNIQUE (timestamp, user_id, event_type, module_id)
```

### Upsert Constraints

**StudentRiskPrediction:**
```sql
PRIMARY KEY (user_id, course_id)
-- On conflict: UPDATE
```

**QuestionCLOMapping:**
```sql
PRIMARY KEY (question_id, course_id)
-- On conflict: UPDATE
```

---

## Data Validation

### Deduplication Check
```python
# Verify no duplicate engagement events
seen = set()
for event in engagement_events:
    key = (event['timestamp'], event['user_id'], event['event_type'], event['module_id'])
    assert key not in seen, f"Duplicate event: {key}"
    seen.add(key)
```

### Upsert Check
```python
# Verify one prediction per student-course
predictions_by_key = {}
for pred in predictions:
    key = (pred['user_id'], pred['course_id'])
    assert key not in predictions_by_key, f"Duplicate prediction: {key}"
    predictions_by_key[key] = pred

# Verify one mapping per question-course
mappings_by_key = {}
for mapping in clo_assignments:
    key = (mapping['question_id'], mapping['course_id'])
    assert key not in mappings_by_key, f"Duplicate mapping: {key}"
    mappings_by_key[key] = mapping
```

---

## Database Schema Examples

### EngagementEvent Table
```sql
CREATE TABLE engagement_events (
    id INTEGER PRIMARY KEY,
    event_type VARCHAR(50) NOT NULL,
    timestamp DATETIME NOT NULL,
    user_id INTEGER NOT NULL,
    course_id INTEGER,
    module_id INTEGER,
    context JSON,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (timestamp, user_id, event_type, module_id)
);
```

### StudentRiskPrediction Table
```sql
CREATE TABLE student_risk_predictions (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    risk_score FLOAT NOT NULL,
    risk_level VARCHAR(20) NOT NULL,
    predicted_performance FLOAT,
    confidence FLOAT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, course_id)
);
```

### QuestionCLOMapping Table
```sql
CREATE TABLE question_clo_mappings (
    id INTEGER PRIMARY KEY,
    question_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    clo_id VARCHAR(50) NOT NULL,
    clo_description TEXT,
    bloom_level VARCHAR(50),
    confidence_score FLOAT,
    status VARCHAR(20) DEFAULT 'unverified',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (question_id, course_id)
);
```

---

## Usage Examples

### Generate Dataset with Enhanced Integrity
```bash
python generate_and_convert.py --num-courses 15 --students 600
```

### Verify Data Integrity
```bash
python validate_dataset.py
```

### Check for Duplicates
```python
import json

with open('json_data/engagement_events.json') as f:
    events = json.load(f)

seen = set()
duplicates = []
for event in events:
    key = (event['timestamp'], event['student_id'], event['event_type'], event['module_id'])
    if key in seen:
        duplicates.append(event)
    seen.add(key)

print(f"Total events: {len(events)}")
print(f"Unique events: {len(seen)}")
print(f"Duplicates: {len(duplicates)}")
```

---

## Summary

| Feature | Behavior | Purpose |
|---------|----------|---------|
| **EngagementEvent** | Deduplication via unique constraint | Prevent duplicate event logging |
| **StudentRiskPrediction** | Upsert by (user_id, course_id) | One prediction per student-course |
| **QuestionCLOMapping** | Upsert by (question_id, course_id) | One mapping per question-course |
| **Time-on-Task** | Consecutive events, 30-min timeout | Accurate engagement metrics |

These integrity behaviors ensure:
- ✓ Data consistency
- ✓ No duplicate records
- ✓ Accurate metrics
- ✓ Production-ready quality
- ✓ Scalable architecture

---

## Next Steps

1. Generate dataset: `python generate_and_convert.py`
2. Validate integrity: `python validate_dataset.py`
3. Import to database with constraints
4. Monitor for constraint violations
5. Update predictions as new data arrives
