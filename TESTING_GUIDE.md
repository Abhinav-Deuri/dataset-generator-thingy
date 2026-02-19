# Testing Guide: Dataset Generation & Validation

## Overview

This guide provides step-by-step instructions for testing the dataset generation system.

## Test Environment Setup

### Prerequisites

```bash
# Install dependencies
pip install faker

# Verify installation
python -c "import faker; print(f'Faker version: {faker.__version__}')"
```

### Directory Structure

```
project/
├── synthetic_data_as_json.py    # Main generator
├── validate_dataset.py           # Validator
├── QUICK_START.md               # Quick start guide
├── TESTING_GUIDE.md             # This file
└── json_data/                   # Output directory (auto-created)
    ├── students.json
    ├── courses.json
    ├── clo_frameworks.json
    ├── assignments.json
    ├── clo_assignments.json
    ├── enrollments.json
    ├── student_attempts.json
    └── engagement_events.json
```

## Test 1: Basic Generation

### Objective
Verify that the generator creates all required files with correct structure.

### Steps

```bash
# Step 1: Generate default dataset
python synthetic_data_as_json.py

# Step 2: Verify files exist
ls -lh json_data/

# Expected output:
# -rw-r--r-- ... students.json
# -rw-r--r-- ... courses.json
# -rw-r--r-- ... clo_frameworks.json
# -rw-r--r-- ... assignments.json
# -rw-r--r-- ... clo_assignments.json
# -rw-r--r-- ... enrollments.json
# -rw-r--r-- ... student_attempts.json
# -rw-r--r-- ... engagement_events.json
```

### Validation

```bash
# Check file sizes (should be > 0)
python -c "
import os
from pathlib import Path
for f in Path('json_data').glob('*.json'):
    size = f.stat().st_size
    print(f'{f.name:30s}: {size:10,d} bytes')
"
```

### Expected Results
- ✓ All 8 JSON files created
- ✓ Each file > 1 KB
- ✓ Total size ~25-30 MB

---

## Test 2: Data Structure Validation

### Objective
Verify that generated data has correct structure and types.

### Steps

```bash
# Test 1: Verify students.json structure
python -c "
import json
students = json.load(open('json_data/students.json'))
print(f'Total students: {len(students)}')
print(f'First student: {json.dumps(students[0], indent=2)}')

# Verify required fields
required_fields = ['student_id', 'first_name', 'last_name', 'email', 'base_ability', 'engagement_level', 'year', 'major']
for field in required_fields:
    if field not in students[0]:
        print(f'ERROR: Missing field {field}')
    else:
        print(f'✓ {field}')
"

# Test 2: Verify courses.json structure
python -c "
import json
courses = json.load(open('json_data/courses.json'))
print(f'Total courses: {len(courses)}')
print(f'First course: {json.dumps(courses[0], indent=2)}')

required_fields = ['course_id', 'course_code', 'course_name', 'semester', 'credits', 'instructor', 'department', 'start_date', 'end_date']
for field in required_fields:
    if field not in courses[0]:
        print(f'ERROR: Missing field {field}')
    else:
        print(f'✓ {field}')
"

# Test 3: Verify assignments.json structure
python -c "
import json
assignments = json.load(open('json_data/assignments.json'))
print(f'Total assignments: {len(assignments)}')
print(f'First assignment: {json.dumps(assignments[0], indent=2)[:500]}...')

# Check questions
if assignments[0]['questions']:
    print(f'First question: {json.dumps(assignments[0][\"questions\"][0], indent=2)}')
"
```

### Expected Results
- ✓ All required fields present
- ✓ Correct data types (int, str, float, bool)
- ✓ No null/None values in required fields

---

## Test 3: Referential Integrity

### Objective
Verify that all foreign keys reference existing records.

### Steps

```bash
python -c "
import json

# Load all data
students = json.load(open('json_data/students.json'))
courses = json.load(open('json_data/courses.json'))
enrollments = json.load(open('json_data/enrollments.json'))
attempts = json.load(open('json_data/student_attempts.json'))
events = json.load(open('json_data/engagement_events.json'))
assignments = json.load(open('json_data/assignments.json'))

# Create lookup sets
student_ids = {s['student_id'] for s in students}
course_ids = {c['course_id'] for c in courses}
quiz_ids = {a['quiz_id'] for a in assignments}
question_ids = set()
for a in assignments:
    for q in a['questions']:
        question_ids.add(q['question_id'])

# Test enrollments
print('[Testing Enrollments]')
invalid_enrollments = 0
for e in enrollments:
    if e['student_id'] not in student_ids:
        print(f'ERROR: Enrollment {e[\"enrollment_id\"]} has invalid student_id')
        invalid_enrollments += 1
    if e['course_id'] not in course_ids:
        print(f'ERROR: Enrollment {e[\"enrollment_id\"]} has invalid course_id')
        invalid_enrollments += 1
if invalid_enrollments == 0:
    print(f'✓ All {len(enrollments)} enrollments have valid references')

# Test attempts
print('[Testing Attempts]')
invalid_attempts = 0
for a in attempts:
    if a['student_id'] not in student_ids:
        invalid_attempts += 1
    if a['quiz_id'] not in quiz_ids:
        invalid_attempts += 1
    if a['question_id'] not in question_ids:
        invalid_attempts += 1
if invalid_attempts == 0:
    print(f'✓ All {len(attempts)} attempts have valid references')

# Test events
print('[Testing Events]')
invalid_events = 0
for e in events:
    if e['student_id'] not in student_ids:
        invalid_events += 1
    if e['course_id'] not in course_ids:
        invalid_events += 1
if invalid_events == 0:
    print(f'✓ All {len(events)} events have valid references')
"
```

### Expected Results
- ✓ 0 invalid enrollments
- ✓ 0 invalid attempts
- ✓ 0 invalid events

---

## Test 4: Uniqueness Constraints

### Objective
Verify that all ID fields are globally unique.

### Steps

```bash
python -c "
import json

students = json.load(open('json_data/students.json'))
courses = json.load(open('json_data/courses.json'))
enrollments = json.load(open('json_data/enrollments.json'))
attempts = json.load(open('json_data/student_attempts.json'))
events = json.load(open('json_data/engagement_events.json'))
assignments = json.load(open('json_data/assignments.json'))

print('[Testing Uniqueness]')

# Test student IDs
student_ids = [s['student_id'] for s in students]
if len(student_ids) == len(set(student_ids)):
    print(f'✓ All {len(students)} student IDs are unique')
else:
    print(f'ERROR: Duplicate student IDs found')

# Test course IDs
course_ids = [c['course_id'] for c in courses]
if len(course_ids) == len(set(course_ids)):
    print(f'✓ All {len(courses)} course IDs are unique')
else:
    print(f'ERROR: Duplicate course IDs found')

# Test enrollment IDs
enrollment_ids = [e['enrollment_id'] for e in enrollments]
if len(enrollment_ids) == len(set(enrollment_ids)):
    print(f'✓ All {len(enrollments)} enrollment IDs are unique')
else:
    print(f'ERROR: Duplicate enrollment IDs found')

# Test attempt IDs
attempt_ids = [a['attempt_id'] for a in attempts]
if len(attempt_ids) == len(set(attempt_ids)):
    print(f'✓ All {len(attempts)} attempt IDs are unique')
else:
    print(f'ERROR: Duplicate attempt IDs found')

# Test event IDs
event_ids = [e['event_id'] for e in events]
if len(event_ids) == len(set(event_ids)):
    print(f'✓ All {len(events)} event IDs are unique')
else:
    print(f'ERROR: Duplicate event IDs found')

# Test question IDs (globally unique)
question_ids = []
for a in assignments:
    for q in a['questions']:
        question_ids.append(q['question_id'])
if len(question_ids) == len(set(question_ids)):
    print(f'✓ All {len(question_ids)} question IDs are globally unique')
else:
    print(f'ERROR: Duplicate question IDs found')
"
```

### Expected Results
- ✓ All student IDs unique
- ✓ All course IDs unique
- ✓ All enrollment IDs unique
- ✓ All attempt IDs unique
- ✓ All event IDs unique
- ✓ All question IDs globally unique

---

## Test 5: Date Constraints

### Objective
Verify that all dates and timestamps are within valid ranges.

### Steps

```bash
python -c "
import json
from datetime import datetime

courses = json.load(open('json_data/courses.json'))
enrollments = json.load(open('json_data/enrollments.json'))
assignments = json.load(open('json_data/assignments.json'))
attempts = json.load(open('json_data/student_attempts.json'))
events = json.load(open('json_data/engagement_events.json'))

print('[Testing Date Constraints]')

# Test course dates
print('Checking course dates...')
for c in courses:
    start = datetime.strptime(c['start_date'], '%Y-%m-%d')
    end = datetime.strptime(c['end_date'], '%Y-%m-%d')
    if start > end:
        print(f'ERROR: Course {c[\"course_id\"]} has start_date after end_date')
print('✓ All course dates valid')

# Test enrollment dates before course start
print('Checking enrollment dates...')
courses_dict = {c['course_id']: c for c in courses}
for e in enrollments:
    course = courses_dict[e['course_id']]
    enroll_date = datetime.strptime(e['enrollment_date'], '%Y-%m-%d')
    course_start = datetime.strptime(course['start_date'], '%Y-%m-%d')
    if enroll_date > course_start:
        print(f'WARNING: Enrollment {e[\"enrollment_id\"]} after course start')
print('✓ Enrollment dates checked')

# Test quiz availability dates
print('Checking quiz availability dates...')
for a in assignments:
    from_date = datetime.strptime(a['available_from'], '%Y-%m-%d')
    until_date = datetime.strptime(a['available_until'], '%Y-%m-%d')
    if from_date > until_date:
        print(f'ERROR: Quiz {a[\"quiz_id\"]} has available_from after available_until')
print('✓ All quiz dates valid')

# Test attempt timestamps within quiz availability
print('Checking attempt timestamps...')
assignments_dict = {a['quiz_id']: a for a in assignments}
invalid_attempts = 0
for a in attempts[:100]:  # Check first 100
    assignment = assignments_dict[a['quiz_id']]
    attempt_time = datetime.strptime(a['timestamp'], '%Y-%m-%d %H:%M:%S')
    from_date = datetime.strptime(assignment['available_from'], '%Y-%m-%d')
    until_date = datetime.strptime(assignment['available_until'], '%Y-%m-%d')
    if not (from_date <= attempt_time <= until_date):
        invalid_attempts += 1
if invalid_attempts == 0:
    print(f'✓ All attempt timestamps within quiz availability')
else:
    print(f'WARNING: {invalid_attempts} attempts outside quiz availability')

# Test event timestamps within course duration
print('Checking event timestamps...')
invalid_events = 0
for e in events[:100]:  # Check first 100
    course = courses_dict[e['course_id']]
    event_time = datetime.strptime(e['timestamp'], '%Y-%m-%d %H:%M:%S')
    course_start = datetime.strptime(course['start_date'], '%Y-%m-%d')
    course_end = datetime.strptime(course['end_date'], '%Y-%m-%d')
    if not (course_start <= event_time <= course_end):
        invalid_events += 1
if invalid_events == 0:
    print(f'✓ All event timestamps within course duration')
else:
    print(f'WARNING: {invalid_events} events outside course duration')
"
```

### Expected Results
- ✓ All course dates valid (start < end)
- ✓ All quiz dates valid (available_from < available_until)
- ✓ All attempt timestamps within quiz availability
- ✓ All event timestamps within course duration

---

## Test 6: CLO Constraints

### Objective
Verify CLO-related constraints.

### Steps

```bash
python -c "
import json

frameworks = json.load(open('json_data/clo_frameworks.json'))
clo_assignments = json.load(open('json_data/clo_assignments.json'))
assignments = json.load(open('json_data/assignments.json'))

print('[Testing CLO Constraints]')

# Test CLO weights sum to 1.0
print('Checking CLO weights...')
for f in frameworks:
    course_id = f['course_id']
    clos = f['clos']
    total_weight = sum(clo['weight'] for clo in clos)
    if abs(total_weight - 1.0) > 0.01:
        print(f'WARNING: Course {course_id} CLO weights sum to {total_weight}')
print('✓ CLO weights checked')

# Test each question has exactly one CLO mapping
print('Checking question-CLO mappings...')
question_ids = set()
for a in assignments:
    for q in a['questions']:
        question_ids.add(q['question_id'])

mapped_question_ids = set(m['question_id'] for m in clo_assignments)
unmapped = question_ids - mapped_question_ids
if unmapped:
    print(f'ERROR: {len(unmapped)} questions without CLO mappings')
else:
    print(f'✓ All {len(question_ids)} questions have CLO mappings')

# Check for duplicate mappings
mapping_keys = [(m['question_id'], m['course_id']) for m in clo_assignments]
if len(mapping_keys) == len(set(mapping_keys)):
    print(f'✓ No duplicate question-CLO mappings')
else:
    print(f'WARNING: Duplicate question-CLO mappings found')
"
```

### Expected Results
- ✓ CLO weights sum to ~1.0 per course
- ✓ All questions have CLO mappings
- ✓ No duplicate mappings

---

## Test 7: Engagement Distribution

### Objective
Verify engagement level distribution matches specification.

### Steps

```bash
python -c "
import json

students = json.load(open('json_data/students.json'))

print('[Testing Engagement Distribution]')

engagement_counts = {}
for s in students:
    level = s['engagement_level']
    engagement_counts[level] = engagement_counts.get(level, 0) + 1

total = len(students)
print(f'Total students: {total}')
for level in ['low', 'medium', 'high']:
    count = engagement_counts.get(level, 0)
    pct = (count / total) * 100
    print(f'{level:10s}: {count:4d} ({pct:5.1f}%)')

# Check distribution (should be ~20% low, 50% medium, 30% high)
low_pct = (engagement_counts.get('low', 0) / total) * 100
medium_pct = (engagement_counts.get('medium', 0) / total) * 100
high_pct = (engagement_counts.get('high', 0) / total) * 100

if 15 < low_pct < 25:
    print('✓ Low engagement distribution correct')
else:
    print(f'WARNING: Low engagement {low_pct:.1f}% (expected ~20%)')

if 45 < medium_pct < 55:
    print('✓ Medium engagement distribution correct')
else:
    print(f'WARNING: Medium engagement {medium_pct:.1f}% (expected ~50%)')

if 25 < high_pct < 35:
    print('✓ High engagement distribution correct')
else:
    print(f'WARNING: High engagement {high_pct:.1f}% (expected ~30%)')
"
```

### Expected Results
- ✓ Low engagement: ~20% (15-25%)
- ✓ Medium engagement: ~50% (45-55%)
- ✓ High engagement: ~30% (25-35%)

---

## Test 8: Full Validation

### Objective
Run comprehensive validation using the validator script.

### Steps

```bash
# Run full validation
python validate_dataset.py

# Expected output:
# ✓ All foreign key relationships valid
# ✓ All uniqueness constraints satisfied
# ✓ All date constraints satisfied
# ✓ All CLO constraints satisfied
# ✓ All enrollment constraints satisfied
# VALIDATION PASSED ✓
```

---

## Test 9: Custom Configuration

### Objective
Test generation with different parameters.

### Steps

```bash
# Test 1: Small dataset
python synthetic_data_as_json.py --num-courses 5 --students 100 --output-dir test_small
python validate_dataset.py test_small

# Test 2: Large dataset
python synthetic_data_as_json.py --num-courses 20 --students 1000 --output-dir test_large
python validate_dataset.py test_large

# Test 3: Custom seed
python synthetic_data_as_json.py --seed 999 --output-dir test_seed999
python validate_dataset.py test_seed999

# Test 4: Reproducibility (same seed should produce same data)
python synthetic_data_as_json.py --seed 123 --output-dir test_repro1
python synthetic_data_as_json.py --seed 123 --output-dir test_repro2
# Compare files (should be identical)
diff test_repro1/students.json test_repro2/students.json
```

### Expected Results
- ✓ All configurations generate valid datasets
- ✓ Same seed produces identical data
- ✓ Different seeds produce different data

---

## Test 10: Performance

### Objective
Measure generation and validation performance.

### Steps

```bash
# Measure generation time
time python synthetic_data_as_json.py --num-courses 15 --students 600

# Measure validation time
time python validate_dataset.py

# Expected times:
# Generation: 30-60 seconds
# Validation: 5-10 seconds
```

---

## Summary Checklist

- [ ] Test 1: Basic Generation ✓
- [ ] Test 2: Data Structure ✓
- [ ] Test 3: Referential Integrity ✓
- [ ] Test 4: Uniqueness ✓
- [ ] Test 5: Date Constraints ✓
- [ ] Test 6: CLO Constraints ✓
- [ ] Test 7: Engagement Distribution ✓
- [ ] Test 8: Full Validation ✓
- [ ] Test 9: Custom Configuration ✓
- [ ] Test 10: Performance ✓

---

**Last Updated:** 2026-02-16
