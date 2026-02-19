# Quick Start Guide: Educational Dataset Generation

## Overview

This guide walks you through generating, validating, and testing your educational LMS dataset.

## Prerequisites

```bash
# Install required packages
pip install faker
```

## Step 1: Generate Dataset

### Basic Generation (Default: 15 courses, 600 students)

```bash
python synthetic_data_as_json.py
```

This generates 8 JSON files in the `json_data/` directory.

### Custom Configuration

```bash
# Generate 20 courses with 800 students
python synthetic_data_as_json.py --num-courses 20 --students 800

# Generate with custom seed for reproducibility
python synthetic_data_as_json.py --num-courses 15 --students 600 --seed 123

# Generate to custom output directory
python synthetic_data_as_json.py --output-dir ./my_dataset
```

### Command-Line Options

| Option | Default | Description |
|--------|---------|-------------|
| `--num-courses` | 15 | Number of courses to generate |
| `--students` | 600 | Total number of students |
| `--seed` | 42 | Random seed for reproducibility |
| `--output-dir` | json_data | Output directory for JSON files |

## Step 2: Validate Dataset

After generation, validate the dataset for consistency:

```bash
# Validate default output directory
python validate_dataset.py

# Validate custom directory
python validate_dataset.py ./my_dataset
```

The validator checks:
- ✓ Referential integrity (all foreign keys valid)
- ✓ Uniqueness constraints (no duplicate IDs)
- ✓ Date constraints (timestamps within valid ranges)
- ✓ CLO constraints (weights sum to 1.0)
- ✓ Enrollment constraints (only active students have attempts/events)

## Step 3: Inspect Generated Files

### File Structure

```
json_data/
├── students.json              # 600 student records
├── courses.json               # 15 course records
├── clo_frameworks.json        # 15 CLO frameworks (4-8 CLOs each)
├── assignments.json           # ~100 quizzes with questions
├── clo_assignments.json       # Question-to-CLO mappings
├── enrollments.json           # ~600 enrollments (30-50 per course)
├── student_attempts.json      # ~5000-10000 quiz attempts
└── engagement_events.json     # ~10000-20000 engagement events
```

### View Sample Data

```bash
# View first 3 students
python -c "import json; data=json.load(open('json_data/students.json')); print(json.dumps(data[:3], indent=2))"

# View first course with CLOs
python -c "import json; data=json.load(open('json_data/clo_frameworks.json')); print(json.dumps(data[0], indent=2))"

# View first quiz with questions
python -c "import json; data=json.load(open('json_data/assignments.json')); print(json.dumps(data[0], indent=2))"
```

## Step 4: Analyze Dataset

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

# Load data
students = json.load(open('json_data/students.json'))
courses = json.load(open('json_data/courses.json'))
enrollments = json.load(open('json_data/enrollments.json'))
attempts = json.load(open('json_data/student_attempts.json'))
events = json.load(open('json_data/engagement_events.json'))

# Calculate stats
print(f'Students per course: {len(enrollments) / len(courses):.1f}')
print(f'Attempts per student: {len(attempts) / len(students):.1f}')
print(f'Events per student: {len(events) / len(students):.1f}')

# Engagement distribution
engagement = {}
for s in students:
    level = s['engagement_level']
    engagement[level] = engagement.get(level, 0) + 1
print(f'Engagement: {engagement}')
"
```

## Step 5: Test with Your System

### Upload to Moodle (if applicable)

```bash
# Use upload_data_enhanced.py to upload to Moodle
python upload_data_enhanced.py --moodle-url http://localhost/moodle --token YOUR_TOKEN
```

### Import to Database

```bash
# Example: Import to SQLite
python -c "
import json
import sqlite3

conn = sqlite3.connect('lms.db')
c = conn.cursor()

# Create tables and insert data
students = json.load(open('json_data/students.json'))
for s in students:
    c.execute('INSERT INTO students VALUES (?, ?, ?, ?)', 
              (s['student_id'], s['first_name'], s['last_name'], s['email']))
conn.commit()
"
```

## Common Issues & Solutions

### Issue: "ModuleNotFoundError: No module named 'faker'"

**Solution:**
```bash
pip install faker
```

### Issue: "FileNotFoundError: json_data directory not found"

**Solution:**
```bash
# The script creates the directory automatically, but you can pre-create it:
mkdir json_data
python synthetic_data_as_json.py
```

### Issue: Validation shows warnings about timestamps

**Solution:**
This is usually harmless. Warnings indicate edge cases but don't affect data validity. Errors are more serious.

### Issue: Dataset generation is slow

**Solution:**
- Reduce `--students` or `--num-courses`
- Use a faster machine
- Generation time is typically: 15 courses × 600 students ≈ 30-60 seconds

## Performance Benchmarks

| Configuration | Generation Time | File Size | Records |
|---------------|-----------------|-----------|---------|
| 10 courses, 400 students | ~20 sec | ~15 MB | ~3000 |
| 15 courses, 600 students | ~30 sec | ~25 MB | ~5000 |
| 20 courses, 800 students | ~45 sec | ~35 MB | ~7000 |

## Next Steps

1. **Validate**: Run `python validate_dataset.py` to ensure data quality
2. **Analyze**: Use the analysis scripts to understand your dataset
3. **Integrate**: Upload to your LMS or import to your database
4. **Test**: Run your application against the generated data

## Troubleshooting

### Check Data Integrity

```bash
python validate_dataset.py json_data
```

### View Specific Records

```bash
# Find a specific student
python -c "
import json
students = json.load(open('json_data/students.json'))
target = [s for s in students if s['student_id'] == 10001]
print(json.dumps(target, indent=2))
"
```

### Count by Category

```bash
# Count enrollments by status
python -c "
import json
enrollments = json.load(open('json_data/enrollments.json'))
active = len([e for e in enrollments if e['status'] == 'active'])
dropped = len([e for e in enrollments if e['status'] == 'dropped'])
print(f'Active: {active}, Dropped: {dropped}')
"
```

## Support

For issues or questions:
1. Check the validation report: `python validate_dataset.py`
2. Review the generated JSON files
3. Consult the dataset schema in the main generator file

---

**Last Updated:** 2026-02-16
