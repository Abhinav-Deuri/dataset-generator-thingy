# How to Run: Complete Step-by-Step Guide

## Overview

This guide walks you through running the dataset generation system from start to finish, including testing and validation.

## Prerequisites

### System Requirements

- **Python 3.7+** (3.9+ recommended)
- **pip** (Python package manager)
- **2 GB free disk space** (for large datasets)
- **4 GB RAM** (for generation and validation)

### Install Python

**Windows:**
1. Download from https://www.python.org/downloads/
2. Run installer
3. Check "Add Python to PATH"
4. Click "Install Now"

**macOS:**
```bash
brew install python3
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get install python3 python3-pip
```

### Verify Installation

```bash
python --version
pip --version
```

Expected output:
```
Python 3.9.x
pip 21.x.x
```

---

## Step 1: Install Dependencies

### Install Faker Library

```bash
pip install faker
```

### Verify Installation

```bash
python -c "import faker; print(f'Faker {faker.__version__} installed successfully')"
```

Expected output:
```
Faker 18.x.x installed successfully
```

---

## Step 2: Generate Dataset

### Option A: Default Configuration (Recommended for First Run)

```bash
python synthetic_data_as_json.py
```

**What this does:**
- Generates 15 courses
- Generates 600 students
- Creates 8 JSON files in `json_data/` directory
- Takes ~30-60 seconds

**Output:**
```
======================================================================
EDUCATIONAL DATASET GENERATOR
======================================================================
Generating dataset with:
  - Courses: 15
  - Students: 600
  - Seed: 42
  - Output: /path/to/json_data

======================================================================

[1/8] Generating students...
      ✓ Generated 600 students
[2/8] Generating courses...
      ✓ Generated 15 courses
[3/8] Generating CLO frameworks...
      ✓ Generated 15 frameworks with 60 CLOs
[4/8] Generating assignments and questions...
      ✓ Generated 100 assignments with 1200 questions
[5/8] Generating CLO-question mappings...
      ✓ Generated 1200 mappings
[6/8] Generating enrollments...
      ✓ Generated 600 enrollments
[7/8] Generating student attempts...
      ✓ Generated 5000 student attempts
[8/8] Generating engagement events...
      ✓ Generated 10000 engagement events

======================================================================
DATASET SUMMARY
======================================================================
Students:              600
Courses:               15
CLO Frameworks:        15
Total CLOs:            60
Assignments/Quizzes:   100
Total Questions:       1200
CLO-Question Mappings: 1200
Enrollments:           600
Student Attempts:      5000
Engagement Events:     10000
Output Directory:      /path/to/json_data
======================================================================
```

### Option B: Custom Configuration

```bash
# Small dataset (for testing)
python synthetic_data_as_json.py --num-courses 5 --students 100

# Large dataset (for performance testing)
python synthetic_data_as_json.py --num-courses 20 --students 800

# Custom output directory
python synthetic_data_as_json.py --output-dir ./my_dataset

# Reproducible dataset (same seed = same data)
python synthetic_data_as_json.py --seed 12345

# All options combined
python synthetic_data_as_json.py \
  --num-courses 20 \
  --students 1000 \
  --seed 42 \
  --output-dir ./large_dataset
```

### Command Reference

```bash
python synthetic_data_as_json.py [OPTIONS]

Options:
  --num-courses INT      Number of courses (default: 15)
  --students INT         Number of students (default: 600)
  --seed INT            Random seed (default: 42)
  --output-dir PATH     Output directory (default: json_data)
  --help                Show help message
```

---

## Step 3: Verify Generated Files

### Check Files Exist

```bash
# Linux/macOS
ls -lh json_data/

# Windows
dir json_data\
```

Expected output:
```
-rw-r--r--  ... students.json
-rw-r--r--  ... courses.json
-rw-r--r--  ... clo_frameworks.json
-rw-r--r--  ... assignments.json
-rw-r--r--  ... clo_assignments.json
-rw-r--r--  ... enrollments.json
-rw-r--r--  ... student_attempts.json
-rw-r--r--  ... engagement_events.json
```

### View Sample Data

```bash
# View first student
python -c "import json; data=json.load(open('json_data/students.json')); print(json.dumps(data[0], indent=2))"

# View first course
python -c "import json; data=json.load(open('json_data/courses.json')); print(json.dumps(data[0], indent=2))"

# Count records
python -c "
import json
for f in ['students.json', 'courses.json', 'enrollments.json', 'assignments.json', 'student_attempts.json', 'engagement_events.json']:
    data = json.load(open(f'json_data/{f}'))
    print(f'{f:30s}: {len(data):6d} records')
"
```

---

## Step 4: Validate Dataset

### Run Validation

```bash
python validate_dataset.py
```

**What this does:**
- Checks referential integrity (all foreign keys valid)
- Verifies uniqueness constraints (no duplicate IDs)
- Validates date constraints (timestamps in valid ranges)
- Checks CLO constraints (weights sum to 1.0)
- Verifies enrollment constraints

**Expected output:**
```
======================================================================
DATASET VALIDATOR
======================================================================

[Loading Data]
✓ Loaded students.json
✓ Loaded courses.json
✓ Loaded clo_frameworks.json
✓ Loaded assignments.json
✓ Loaded clo_assignments.json
✓ Loaded enrollments.json
✓ Loaded student_attempts.json
✓ Loaded engagement_events.json

[Validating Referential Integrity]
✓ All foreign key relationships valid

[Validating Uniqueness Constraints]
✓ All uniqueness constraints satisfied

[Validating Date Constraints]
✓ All date constraints satisfied

[Validating CLO Constraints]
✓ All CLO constraints satisfied

[Validating Enrollment Constraints]
✓ All enrollment constraints satisfied

[Calculating Statistics]

======================================================================
DATASET VALIDATION REPORT
======================================================================

[Dataset Statistics]
  total_students: 600
  total_courses: 15
  total_enrollments: 600
  active_enrollments: 540
  dropped_enrollments: 60
  avg_students_per_course: 40.0
  total_quizzes: 100
  total_questions: 1200
  total_attempts: 5000
  total_events: 10000
  avg_attempts_per_student: 8.3
  avg_events_per_student: 16.7
  engagement_distribution:
    low: 120
    medium: 300
    high: 180
  year_distribution:
    1: 150
    2: 150
    3: 150
    4: 150

[Errors] (0)
  ✓ No errors found

[Warnings] (0)
  ✓ No warnings found

======================================================================
VALIDATION PASSED ✓
======================================================================
```

### Validate Custom Directory

```bash
python validate_dataset.py ./my_dataset
```

---

## Step 5: Run Automated Tests

### Option A: Linux/macOS

```bash
# Make script executable
chmod +x run_tests.sh

# Run tests
./run_tests.sh
```

### Option B: Windows

```bash
# Run batch file
run_tests.bat
```

### Option C: Manual Testing

```bash
# Test 1: Generate small dataset
python synthetic_data_as_json.py --num-courses 3 --students 50 --output-dir test_small

# Test 2: Validate
python validate_dataset.py test_small

# Test 3: Check reproducibility
python synthetic_data_as_json.py --num-courses 3 --students 50 --seed 123 --output-dir test_repro1
python synthetic_data_as_json.py --num-courses 3 --students 50 --seed 123 --output-dir test_repro2

# Test 4: Compare files (should be identical)
# Linux/macOS
diff test_repro1/students.json test_repro2/students.json

# Windows
fc test_repro1\students.json test_repro2\students.json
```

---

## Step 6: Analyze Dataset

### Count Records

```bash
python -c "
import json
from pathlib import Path

files = ['students.json', 'courses.json', 'enrollments.json', 'assignments.json', 'student_attempts.json', 'engagement_events.json']
for f in files:
    data = json.load(open(f'json_data/{f}'))
    print(f'{f:30s}: {len(data):6d} records')
"
```

### Calculate Statistics

```bash
python -c "
import json

students = json.load(open('json_data/students.json'))
courses = json.load(open('json_data/courses.json'))
enrollments = json.load(open('json_data/enrollments.json'))
attempts = json.load(open('json_data/student_attempts.json'))
events = json.load(open('json_data/engagement_events.json'))

print('Dataset Statistics:')
print(f'  Students per course: {len(enrollments) / len(courses):.1f}')
print(f'  Attempts per student: {len(attempts) / len(students):.1f}')
print(f'  Events per student: {len(events) / len(students):.1f}')

# Engagement distribution
engagement = {}
for s in students:
    level = s['engagement_level']
    engagement[level] = engagement.get(level, 0) + 1
print(f'  Engagement: {engagement}')

# Year distribution
years = {}
for s in students:
    year = s['year']
    years[year] = years.get(year, 0) + 1
print(f'  Years: {years}')
"
```

### Analyze Engagement Events

```bash
python -c "
import json

events = json.load(open('json_data/engagement_events.json'))

# Count by event type
by_type = {}
for e in events:
    t = e['event_type']
    by_type[t] = by_type.get(t, 0) + 1

print('Engagement Events by Type:')
for t, count in sorted(by_type.items(), key=lambda x: -x[1]):
    pct = (count / len(events)) * 100
    print(f'  {t:30s}: {count:6d} ({pct:5.1f}%)')
"
```

---

## Step 7: Export & Use Data

### Export to CSV

```bash
python -c "
import json
import csv

# Export students to CSV
students = json.load(open('json_data/students.json'))
with open('students.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=students[0].keys())
    writer.writeheader()
    writer.writerows(students)
print('✓ Exported students.csv')

# Export courses to CSV
courses = json.load(open('json_data/courses.json'))
with open('courses.csv', 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=courses[0].keys())
    writer.writeheader()
    writer.writerows(courses)
print('✓ Exported courses.csv')
"
```

### Import to SQLite

```bash
python -c "
import json
import sqlite3

conn = sqlite3.connect('lms.db')
c = conn.cursor()

# Create tables
c.execute('''CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY,
    first_name TEXT,
    last_name TEXT,
    email TEXT,
    base_ability REAL,
    engagement_level TEXT
)''')

# Load and insert data
students = json.load(open('json_data/students.json'))
for s in students:
    c.execute('INSERT INTO students VALUES (?, ?, ?, ?, ?, ?)',
              (s['student_id'], s['first_name'], s['last_name'], 
               s['email'], s['base_ability'], s['engagement_level']))

conn.commit()
print(f'✓ Imported {len(students)} students to SQLite')
"
```

---

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'faker'"

**Solution:**
```bash
pip install faker
```

### Issue: "FileNotFoundError: json_data directory not found"

**Solution:**
The script creates the directory automatically. If you get this error:
```bash
mkdir json_data
python synthetic_data_as_json.py
```

### Issue: Generation is very slow

**Solution:**
- Reduce `--students` or `--num-courses`
- Close other applications
- Use a faster machine
- Typical time: 15 courses × 600 students ≈ 30-60 seconds

### Issue: "Permission denied" on Linux/macOS

**Solution:**
```bash
chmod +x run_tests.sh
./run_tests.sh
```

### Issue: Validation shows warnings

**Solution:**
Warnings are usually harmless. They indicate edge cases but don't affect data validity. Errors are more serious.

---

## Performance Benchmarks

| Configuration | Time | File Size | Records |
|---------------|------|-----------|---------|
| 5 courses, 100 students | ~10 sec | ~3 MB | ~500 |
| 10 courses, 400 students | ~20 sec | ~15 MB | ~2000 |
| 15 courses, 600 students | ~30 sec | ~25 MB | ~3000 |
| 20 courses, 800 students | ~45 sec | ~35 MB | ~4000 |
| 30 courses, 1500 students | ~90 sec | ~75 MB | ~8000 |

---

## Next Steps

1. **Validate**: Run `python validate_dataset.py` to ensure data quality
2. **Analyze**: Use the analysis scripts to understand your dataset
3. **Integrate**: Upload to your LMS or import to your database
4. **Test**: Run your application against the generated data

---

## Quick Reference

### Generate & Validate (One Command)

```bash
# Generate and validate
python synthetic_data_as_json.py && python validate_dataset.py
```

### Generate Multiple Datasets

```bash
# Generate 3 different datasets with different seeds
for seed in 42 123 999; do
    python synthetic_data_as_json.py --seed $seed --output-dir dataset_$seed
done
```

### Clean Up

```bash
# Remove generated files
rm -rf json_data/

# Windows
rmdir /s /q json_data
```

---

## Support

For issues or questions:
1. Check the validation report: `python validate_dataset.py`
2. Review the generated JSON files
3. Consult the QUICK_START.md or TESTING_GUIDE.md
4. Check the troubleshooting section above

---

**Last Updated:** 2026-02-16
