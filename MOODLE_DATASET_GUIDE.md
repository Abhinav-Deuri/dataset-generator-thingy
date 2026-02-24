# Moodle Synthetic Dataset Generator - Complete Guide

## Overview

This guide explains the Moodle-compatible synthetic dataset generator and how it maps to your CLOTool-PRISM system.

---

## What is This Generator?

The `generate_moodle_dataset.py` script creates realistic educational data that matches:
- **Moodle LMS schema** (users, courses, enrollments)
- **CLO tracking system** (competencies, mappings, grades)
- **Engagement tracking** (events, timestamps, context)
- **Your app.py models** (EngagementEvent, QuestionCLOMapping, etc.)

It uses the **Faker library** to generate realistic names, emails, and content.

---

## Generated JSON Files (9 Total)

### 1. users.json
**Purpose:** Student and teacher accounts

**Fields:**
- `userid` - Unique user ID (1000+)
- `username` - Login username (generated with Faker)
- `firstname` - First name (Faker)
- `lastname` - Last name (Faker)
- `email` - Email address (Faker)
- `password` - Hashed password (Faker)
- `auth` - Authentication method ("manual")
- `role` - "student" or "teacher"

**Example:**
```json
{
  "userid": 1000,
  "username": "john.smith456",
  "firstname": "John",
  "lastname": "Smith",
  "email": "john.smith@example.com",
  "password": "SecurePass123!",
  "auth": "manual",
  "role": "student"
}
```

### 2. courses.json
**Purpose:** Course information

**Fields:**
- `courseid` - Unique course ID (100+)
- `fullname` - Full course name
- `shortname` - Short code (e.g., "CS100")
- `categoryid` - Category ID (1-5)
- `summary` - Course description (Faker)

**Example:**
```json
{
  "courseid": 100,
  "fullname": "Introduction to Python Programming",
  "shortname": "CS100",
  "categoryid": 1,
  "summary": "Learn Python fundamentals..."
}
```

### 3. enrollments.json
**Purpose:** Student-course relationships

**Fields:**
- `roleid` - Role ID (5 = student)
- `userid` - Student user ID
- `courseid` - Course ID

**Example:**
```json
{
  "roleid": 5,
  "userid": 1000,
  "courseid": 100
}
```

### 4. clo_frameworks.json
**Purpose:** CLO (Competency/Learning Outcome) definitions

**Fields:**
- `framework_id` - Framework ID (same as course ID)
- `course_id` - Associated course
- `shortname` - Framework name
- `idnumber` - Unique identifier
- `description` - Framework description
- `clos` - Array of CLO objects

**CLO Object Fields:**
- `competency_id` - Unique CLO ID
- `shortname` - CLO code (e.g., "CLO1")
- `idnumber` - Unique identifier
- `description` - Learning outcome description (Faker)
- `bloom_level` - Cognitive level (Remember, Understand, Apply, Analyze, Evaluate, Create)

**Example:**
```json
{
  "framework_id": 100,
  "course_id": 100,
  "shortname": "CS100_Framework",
  "idnumber": "framework_100",
  "description": "CLO Framework for Introduction to Python Programming",
  "clos": [
    {
      "competency_id": 1,
      "shortname": "CLO1",
      "idnumber": "CS100_CLO1",
      "description": "Students will understand Python syntax...",
      "bloom_level": "Understand"
    }
  ]
}
```

### 5. assignments.json
**Purpose:** Quizzes and assignments with questions

**Fields:**
- `assignment_id` - Unique assignment ID (5000+)
- `course_id` - Associated course
- `name` - Assignment name
- `intro` - Description (Faker)
- `introformat` - Format (1 = HTML)
- `assignsubmission_file_enabled` - File submission allowed (0/1)
- `questions` - Array of question objects

**Question Object Fields:**
- `question_id` - Unique question ID (10000+)
- `question_number` - Sequential number
- `text` - Question text (Faker)
- `type` - Question type (multiple_choice, short_answer, essay)
- `points` - Points possible (1, 2, 5, 10)

**Example:**
```json
{
  "assignment_id": 5000,
  "course_id": 100,
  "name": "Assignment 1: Python Basics",
  "intro": "Test your understanding of Python fundamentals...",
  "introformat": 1,
  "assignsubmission_file_enabled": 1,
  "questions": [
    {
      "question_id": 10000,
      "question_number": 1,
      "text": "What is the output of print(2 + 3)?",
      "type": "multiple_choice",
      "points": 2
    }
  ]
}
```

### 6. clo_assignments.json
**Purpose:** Question-to-CLO mappings (matches QuestionCLOMapping model)

**Fields:**
- `course_id` - Course ID
- `question_id` - Question ID
- `competency_id` - CLO ID
- `clo_shortname` - CLO code
- `clo_description` - CLO text
- `bloom_level` - Cognitive level
- `confidence_score` - Mapping confidence (0.7-0.99)
- `status` - "verified" or "unverified"

**Example:**
```json
{
  "course_id": 100,
  "question_id": 10000,
  "competency_id": 1,
  "clo_shortname": "CLO1",
  "clo_description": "Students will understand Python syntax...",
  "bloom_level": "Understand",
  "confidence_score": 0.892,
  "status": "verified"
}
```

### 7. grades.json
**Purpose:** Student assignment grades

**Fields:**
- `studentid` - Student user ID
- `assignmentid` - Assignment ID
- `grade` - Grade (0-100)
- `timestamp` - When graded (Unix timestamp)

**Example:**
```json
{
  "studentid": 1000,
  "assignmentid": 5000,
  "grade": 85.50,
  "timestamp": 1704067200
}
```

### 8. clo_grades.json
**Purpose:** CLO-based competency grades

**Fields:**
- `course_id` - Course ID
- `user_id` - Student user ID
- `competency_id` - CLO ID
- `grade` - Grade (0-100)
- `note` - Optional feedback (Faker)
- `timestamp` - When graded (Unix timestamp)

**Example:**
```json
{
  "course_id": 100,
  "user_id": 1000,
  "competency_id": 1,
  "grade": 78.50,
  "note": "Good understanding of basic concepts",
  "timestamp": 1704067200
}
```

### 9. engagement_events.json
**Purpose:** Student learning activities (matches EngagementEvent model)

**Fields:**
- `event_id` - Unique event ID (50000+)
- `event_type` - Type of event (login, module_viewed, module_completion, quiz_attempted, forum_post)
- `timestamp` - When event occurred (Unix timestamp)
- `user_id` - Student user ID
- `course_id` - Course ID
- `module_id` - Module/content ID (optional)
- `context` - Additional context (JSON object)

**Context Object Fields:**
- `action` - Action type (view, submit, complete)
- `duration_seconds` - Time spent (60-3600)
- `ip_address` - IP address (Faker)

**Example:**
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

---

## How to Use

### Generate Dataset

```bash
# Default: 5 courses, 100 students, 4 CLOs per course
python generate_moodle_dataset.py

# Custom parameters
python generate_moodle_dataset.py --num-courses 10 --num-students 500 --num-clos 6

# Custom output directory
python generate_moodle_dataset.py --output-dir ./my_data
```

### Output

```
json_data/
├── users.json                 (100 records)
├── courses.json               (5 records)
├── enrollments.json           (150-400 records)
├── clo_frameworks.json        (5 records with 4 CLOs each)
├── clo_assignments.json       (200-500 records)
├── assignments.json           (15-30 records with questions)
├── grades.json                (500-2000 records)
├── clo_grades.json            (500-2000 records)
└── engagement_events.json     (2000-10000 records)
```

---

## Faker Library Usage

The generator uses **Faker** to create realistic data:

```python
from faker import Faker
fake = Faker()

# Names
fake.first_name()      # "John"
fake.last_name()       # "Smith"

# Contact
fake.email()           # "john.smith@example.com"
fake.password()        # "SecurePass123!"
fake.ipv4()            # "192.168.1.100"

# Text
fake.sentence()        # "The quick brown fox..."
fake.paragraph()       # Multiple sentences
```

---

## Mapping to Your System

### EngagementEvent Model (app.py:124)
```python
class EngagementEvent(db.Model):
    event_type = db.Column(db.String(50))      # From engagement_events.json
    timestamp = db.Column(db.Integer)          # Unix timestamp
    user_id = db.Column(db.Integer)            # From users.json
    course_id = db.Column(db.Integer)          # From courses.json
    module_id = db.Column(db.Integer)          # From engagement_events.json
    context = db.Column(db.JSON)               # From engagement_events.json
```

### QuestionCLOMapping Model (app.py:140)
```python
class QuestionCLOMapping(db.Model):
    question_id = db.Column(db.Integer)        # From assignments.json
    course_id = db.Column(db.Integer)          # From courses.json
    clo_id = db.Column(db.Integer)             # From clo_frameworks.json
    clo_text = db.Column(db.Text)              # From clo_assignments.json
    confidence_score = db.Column(db.Float)     # From clo_assignments.json
    blooms_level = db.Column(db.String(50))    # From clo_frameworks.json
    status = db.Column(db.String(20))          # From clo_assignments.json
```

---

## Data Relationships

```
users (students)
  ↓
enrollments
  ↓
courses
  ├→ clo_frameworks (CLO definitions)
  ├→ assignments (quizzes/assignments)
  │   ├→ questions
  │   └→ clo_assignments (question→CLO mappings)
  ├→ grades (assignment grades)
  ├→ clo_grades (competency grades)
  └→ engagement_events (learning activities)
```

---

## Example Workflow

### 1. Generate Dataset
```bash
python generate_moodle_dataset.py --num-courses 3 --num-students 50
```

### 2. Load into Your System
```python
import json

# Load users
with open('json_data/users.json') as f:
    users = json.load(f)

# Load engagement events
with open('json_data/engagement_events.json') as f:
    events = json.load(f)

# Process events
for event in events:
    # Create EngagementEvent in database
    db.session.add(EngagementEvent(
        event_type=event['event_type'],
        timestamp=event['timestamp'],
        user_id=event['user_id'],
        course_id=event['course_id'],
        module_id=event['module_id'],
        context=event['context']
    ))
```

### 3. Analyze Data
```python
# Get engagement for a student
events = EngagementEvent.query.filter_by(user_id=1000).all()

# Get CLO mappings for a course
mappings = QuestionCLOMapping.query.filter_by(course_id=100).all()

# Calculate time-on-task
from app import calculate_time_on_task
time_spent = calculate_time_on_task(user_id=1000, course_id=100)
```

---

## Key Features

✓ **Realistic Data** - Uses Faker for names, emails, content
✓ **Moodle Compatible** - Matches Moodle LMS schema
✓ **CLO Tracking** - Full competency framework
✓ **Engagement Events** - Timestamped learning activities
✓ **Relationships** - Proper foreign key relationships
✓ **Scalable** - Generate 100s of students/courses
✓ **Reproducible** - Fixed seed for consistent data

---

## Customization

### Add More Event Types
Edit `generate_engagement_events()`:
```python
event_types = [
    "login", 
    "module_viewed", 
    "module_completion", 
    "quiz_attempted", 
    "forum_post",
    "assignment_submitted",  # Add new type
    "grade_viewed"            # Add new type
]
```

### Change Bloom Levels
Edit `generate_clo_frameworks()`:
```python
bloom_levels = [
    "Remember", 
    "Understand", 
    "Apply", 
    "Analyze", 
    "Evaluate", 
    "Create"
]
```

### Adjust Grade Distribution
Edit `generate_grades()`:
```python
# Change grade range
grade = round(random.uniform(50, 95), 2)  # 50-95 instead of 40-100
```

---

## Troubleshooting

### Faker not installed?
```bash
pip install faker
```

### JSON files not created?
```bash
# Check output directory
ls -la json_data/

# Verify permissions
chmod 755 json_data/
```

### Data looks unrealistic?
- Adjust Faker seed: `Faker.seed(999)`
- Modify grade ranges
- Change event type distribution

---

## Summary

The Moodle dataset generator creates production-ready synthetic data that:
- ✓ Matches your Moodle schema
- ✓ Integrates with CLOTool-PRISM
- ✓ Uses realistic Faker data
- ✓ Supports engagement tracking
- ✓ Enables testing and development

**Ready to generate your dataset!**

```bash
python generate_moodle_dataset.py --num-courses 5 --num-students 100
```

