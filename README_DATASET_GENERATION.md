# Educational Dataset Generation System

## Overview

A comprehensive Python-based system for generating realistic educational LMS (Learning Management System) datasets with students, courses, learning outcomes (CLOs), quizzes, and engagement data.

## Features

✓ **600+ Students** - Realistic student profiles with ability levels and engagement patterns
✓ **15-20 Courses** - Diverse course offerings across multiple disciplines
✓ **CLO Frameworks** - 4-8 learning outcomes per course with Bloom's taxonomy levels
✓ **Quiz System** - 5-12 quizzes per course with 8-15 questions each
✓ **Student Attempts** - 5,000-10,000 quiz attempts with realistic performance
✓ **Engagement Events** - 10,000-20,000 engagement events (logins, views, posts, etc.)
✓ **Referential Integrity** - All foreign keys validated
✓ **Date Constraints** - All timestamps within valid ranges
✓ **Reproducibility** - Seed-based generation for consistent datasets

## Quick Start

### Installation

```bash
# Install dependencies
pip install faker

# Verify installation
python synthetic_data_as_json.py --help
```

### Generate Dataset

```bash
# Default: 15 courses, 600 students
python synthetic_data_as_json.py

# Custom configuration
python synthetic_data_as_json.py --num-courses 20 --students 800 --seed 42

# Custom output directory
python synthetic_data_as_json.py --output-dir ./my_dataset
```

### Validate Dataset

```bash
# Validate generated data
python validate_dataset.py

# Validate custom directory
python validate_dataset.py ./my_dataset
```

## Generated Files

| File | Records | Description |
|------|---------|-------------|
| `students.json` | 600 | Student profiles with ability and engagement levels |
| `courses.json` | 15 | Course definitions with dates and instructors |
| `clo_frameworks.json` | 15 | CLO frameworks (4-8 CLOs per course) |
| `assignments.json` | ~100 | Quizzes with embedded questions (8-15 per quiz) |
| `clo_assignments.json` | ~1000 | Question-to-CLO mappings |
| `enrollments.json` | ~600 | Student enrollments (30-50 per course) |
| `student_attempts.json` | ~5000-10000 | Quiz attempt records |
| `engagement_events.json` | ~10000-20000 | Engagement events (logins, views, posts, etc.) |

## Data Schema

### Students

```json
{
  "student_id": 10001,
  "first_name": "John",
  "last_name": "Doe",
  "full_name": "John Doe",
  "email": "john.doe@university.edu",
  "enrollment_date": "2024-01-15",
  "base_ability": 0.75,
  "engagement_level": "high",
  "year": 2,
  "major": "Computer Science"
}
```

### Courses

```json
{
  "course_id": 100,
  "course_code": "CS101",
  "course_name": "Introduction to Python Programming",
  "semester": "Fall 2024",
  "credits": 3,
  "instructor": "Dr. Smith",
  "department": "Computer Science",
  "description": "This course covers the fundamentals of introduction to python programming.",
  "start_date": "2024-08-15",
  "end_date": "2024-12-15",
  "max_students": 50
}
```

### CLO Frameworks

```json
{
  "course_id": 100,
  "course_name": "Introduction to Python Programming",
  "clos": [
    {
      "clo_id": "CLO-1",
      "description": "Students will be able to understand key concepts in Introduction to Python Programming.",
      "bloom_level": "Understand",
      "weight": 0.25,
      "assessment_plan": {
        "formative_weight": 0.4,
        "summative_weight": 0.6
      }
    }
  ]
}
```

### Assignments (Quizzes)

```json
{
  "quiz_id": 500,
  "course_id": 100,
  "title": "CS101 Quiz 1",
  "description": "Quiz covering topics from Introduction to Python Programming",
  "time_limit_minutes": 60,
  "passing_score": 70,
  "available_from": "2024-09-01",
  "available_until": "2024-09-15",
  "questions": [
    {
      "question_id": 1,
      "quiz_id": 500,
      "question_number": 1,
      "text": "Question 1 about Introduction to Python Programming",
      "type": "multiple_choice",
      "points": 5,
      "difficulty": "medium"
    }
  ]
}
```

### Enrollments

```json
{
  "enrollment_id": 2000,
  "course_id": 100,
  "student_id": 10001,
  "enrollment_date": "2024-08-01",
  "status": "active",
  "enrollment_type": "regular"
}
```

### Student Attempts

```json
{
  "attempt_id": 9000,
  "student_id": 10001,
  "quiz_id": 500,
  "question_id": 1,
  "is_correct": true,
  "points_earned": 5,
  "points_possible": 5,
  "time_spent_seconds": 120,
  "attempt_number": 1,
  "timestamp": "2024-09-05 14:30:45"
}
```

### Engagement Events

```json
{
  "event_id": 50000,
  "student_id": 10001,
  "course_id": 100,
  "event_type": "video_watched",
  "timestamp": "2024-09-05 10:15:30",
  "duration_seconds": 600,
  "resource_id": 5432,
  "session_id": "session_12345"
}
```

## Configuration Options

### Command-Line Arguments

```bash
python synthetic_data_as_json.py [OPTIONS]

Options:
  --num-courses INT      Number of courses (default: 15)
  --students INT         Number of students (default: 600)
  --seed INT            Random seed (default: 42)
  --output-dir PATH     Output directory (default: json_data)
  --help                Show help message
```

### Examples

```bash
# Small dataset for testing
python synthetic_data_as_json.py --num-courses 5 --students 100

# Large dataset for performance testing
python synthetic_data_as_json.py --num-courses 30 --students 1500

# Reproducible dataset
python synthetic_data_as_json.py --seed 12345

# Custom output location
python synthetic_data_as_json.py --output-dir /data/lms_dataset
```

## Validation

The validation system checks:

- ✓ **Referential Integrity** - All foreign keys reference existing records
- ✓ **Uniqueness** - All ID fields are globally unique
- ✓ **Date Constraints** - All timestamps within valid ranges
- ✓ **CLO Constraints** - CLO weights sum to 1.0, all questions mapped
- ✓ **Enrollment Constraints** - Only active students have attempts/events

### Run Validation

```bash
# Validate default output
python validate_dataset.py

# Validate custom directory
python validate_dataset.py ./my_dataset

# Detailed validation report
python validate_dataset.py json_data 2>&1 | tee validation_report.txt
```

## Data Characteristics

### Student Distribution

- **Engagement Levels**: 20% low, 50% medium, 30% high
- **Ability Levels**: Normal distribution (mean=0.7, std=0.15)
- **Years**: Evenly distributed (1-4)
- **Majors**: 6 different majors

### Course Distribution

- **Departments**: Computer Science, IT, Data Science, Software Engineering, Business Analytics, Cybersecurity
- **Credits**: 3 or 4 credits
- **Duration**: 90-120 days
- **Max Students**: 40-60 per course

### Quiz Distribution

- **Quizzes per Course**: 5-12
- **Questions per Quiz**: 8-15
- **Question Types**: Multiple choice, true/false, short answer
- **Difficulty**: 40% easy, 40% medium, 20% hard
- **Points**: 1, 2, 3, 5, or 10 points

### Engagement Events

- **Event Types**: 10 different types (video watched, forum post, etc.)
- **Events per Student**: 20-100 (based on engagement level)
- **Duration**: Varies by event type (5 seconds to 30 minutes)

## Performance

| Configuration | Generation Time | File Size | Records |
|---------------|-----------------|-----------|---------|
| 10 courses, 400 students | ~20 sec | ~15 MB | ~3000 |
| 15 courses, 600 students | ~30 sec | ~25 MB | ~5000 |
| 20 courses, 800 students | ~45 sec | ~35 MB | ~7000 |
| 30 courses, 1500 students | ~90 sec | ~75 MB | ~15000 |

## Use Cases

### 1. LMS Development & Testing

```bash
# Generate test dataset
python synthetic_data_as_json.py --num-courses 10 --students 300

# Import to your LMS
python upload_data_enhanced.py --moodle-url http://localhost/moodle --token YOUR_TOKEN
```

### 2. Analytics & Reporting

```bash
# Generate dataset for analytics testing
python synthetic_data_as_json.py --num-courses 20 --students 1000

# Analyze engagement patterns
python -c "
import json
events = json.load(open('json_data/engagement_events.json'))
by_type = {}
for e in events:
    t = e['event_type']
    by_type[t] = by_type.get(t, 0) + 1
for t, count in sorted(by_type.items(), key=lambda x: -x[1]):
    print(f'{t:30s}: {count:6d}')
"
```

### 3. Machine Learning & Prediction

```bash
# Generate large dataset for ML training
python synthetic_data_as_json.py --num-courses 30 --students 2000 --seed 42

# Use for training predictive models
# - Student performance prediction
# - Risk assessment
# - Engagement forecasting
```

### 4. Database Performance Testing

```bash
# Generate large dataset
python synthetic_data_as_json.py --num-courses 50 --students 5000

# Import to database and test query performance
```

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'faker'"

**Solution:**
```bash
pip install faker
```

### Issue: Generation is slow

**Solution:**
- Reduce `--students` or `--num-courses`
- Use a faster machine
- Generation is I/O bound (JSON writing)

### Issue: Validation shows errors

**Solution:**
1. Check the error message
2. Review the validation report
3. Regenerate with `--seed 42` for reproducibility
4. Check disk space (ensure enough space for output files)

### Issue: Files are too large

**Solution:**
- Reduce `--students` or `--num-courses`
- Compress JSON files: `gzip json_data/*.json`
- Use streaming JSON parser for large files

## Integration Examples

### Import to SQLite

```python
import json
import sqlite3

conn = sqlite3.connect('lms.db')
c = conn.cursor()

# Create tables
c.execute('''CREATE TABLE students (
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
```

### Import to MongoDB

```python
import json
from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017/')
db = client['lms']

# Load and insert data
students = json.load(open('json_data/students.json'))
db.students.insert_many(students)

courses = json.load(open('json_data/courses.json'))
db.courses.insert_many(courses)
```

### Import to Moodle

```bash
# Use the provided upload script
python upload_data_enhanced.py \
  --moodle-url http://localhost/moodle \
  --token YOUR_API_TOKEN \
  --json-dir json_data
```

## Documentation

- **QUICK_START.md** - Quick start guide with common tasks
- **TESTING_GUIDE.md** - Comprehensive testing procedures
- **README_DATASET_GENERATION.md** - This file

## Support & Contribution

For issues, questions, or contributions:

1. Check the documentation files
2. Review the validation report
3. Consult the testing guide
4. Check the troubleshooting section

## License

This dataset generation system is provided as-is for educational and research purposes.

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-02-16 | Initial release |

---

**Last Updated:** 2026-02-16
**Maintained By:** Educational Data Systems Team
