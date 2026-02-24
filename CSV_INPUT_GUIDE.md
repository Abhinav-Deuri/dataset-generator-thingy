# CSV Input Guide - Student Data to Moodle Dataset

## Overview

The `csv_to_moodle_dataset.py` script converts CSV files with student performance data into Moodle-compatible JSON files for the CLOTool-PRISM system.

---

## CSV Input Format

### Required Headers

```
Student_ID, Course_ID, Attendance_Percentage, Assignment_Score, Quiz_Score,
Midterm_Score, Final_Exam_Score, Forum_Participation, Video_Engagement_Hours,
Content_Access_Count, Login_Frequency_Per_Week, CLO1_Score, CLO2_Score,
CLO3_Score, CLO4_Score
```

### Column Descriptions

| Column | Type | Range | Description |
|--------|------|-------|-------------|
| Student_ID | String | - | Unique student identifier (e.g., "S001") |
| Course_ID | String | - | Unique course identifier (e.g., "C001") |
| Attendance_Percentage | Float | 0-100 | Percentage of classes attended |
| Assignment_Score | Float | 0-100 | Average assignment score |
| Quiz_Score | Float | 0-100 | Average quiz score |
| Midterm_Score | Float | 0-100 | Midterm exam score |
| Final_Exam_Score | Float | 0-100 | Final exam score |
| Forum_Participation | Float | 0-10 | Forum participation level (0-10 scale) |
| Video_Engagement_Hours | Float | 0+ | Hours spent watching course videos |
| Content_Access_Count | Float | 0+ | Number of times content was accessed |
| Login_Frequency_Per_Week | Float | 0+ | Average logins per week |
| CLO1_Score | Float | 0-100 | Learning outcome 1 score |
| CLO2_Score | Float | 0-100 | Learning outcome 2 score |
| CLO3_Score | Float | 0-100 | Learning outcome 3 score |
| CLO4_Score | Float | 0-100 | Learning outcome 4 score |

---

## Example CSV Data

```csv
Student_ID,Course_ID,Attendance_Percentage,Assignment_Score,Quiz_Score,Midterm_Score,Final_Exam_Score,Forum_Participation,Video_Engagement_Hours,Content_Access_Count,Login_Frequency_Per_Week,CLO1_Score,CLO2_Score,CLO3_Score,CLO4_Score
S001,C001,95,88,92,85,90,8,12,45,5,85,88,90,87
S002,C001,85,75,80,78,82,6,8,30,3,78,80,82,79
S003,C001,92,90,88,87,91,9,14,50,6,88,90,92,89
S004,C001,78,70,72,75,78,4,5,20,2,72,75,78,74
S005,C001,88,82,85,83,86,7,10,35,4,83,85,87,84
```

---

## How It Works

### Step 1: Read CSV
```
Input: sample_student_data.csv
  ├─ Student_ID: S001, S002, S003, ...
  ├─ Course_ID: C001, C002, C003, ...
  └─ Performance metrics: scores, engagement, CLO grades
```

### Step 2: Generate Users (Faker)
```
For each unique Student_ID:
  ├─ Generate firstname (Faker)
  ├─ Generate lastname (Faker)
  ├─ Generate email (Faker)
  ├─ Generate password (Faker)
  └─ Create userid (1000+)
```

### Step 3: Generate Courses
```
For each unique Course_ID:
  ├─ Create courseid (100+)
  ├─ Create course name
  └─ Generate description (Faker)
```

### Step 4: Generate Enrollments
```
For each Student_ID + Course_ID combination:
  └─ Create enrollment linking student to course
```

### Step 5: Generate CLO Frameworks
```
For each course:
  ├─ Create 4 CLO definitions
  ├─ CLO1: Remember level
  ├─ CLO2: Understand level
  ├─ CLO3: Apply level
  └─ CLO4: Analyze level
```

### Step 6: Generate Assignments & Questions
```
For each course:
  ├─ Create 3 assignments
  └─ Each assignment has 5 questions
```

### Step 7: Generate Grades
```
For each student-course pair:
  ├─ Use Assignment_Score from CSV
  └─ Create grade for each assignment
```

### Step 8: Generate CLO Grades
```
For each student-course pair:
  ├─ Use CLO1_Score, CLO2_Score, CLO3_Score, CLO4_Score from CSV
  └─ Create grade for each CLO
```

### Step 9: Generate Engagement Events
```
For each student-course pair:
  ├─ Use Video_Engagement_Hours to calculate event duration
  ├─ Use Login_Frequency_Per_Week to calculate number of events
  ├─ Use Content_Access_Count for event frequency
  └─ Generate engagement events with Faker IP addresses
```

---

## Usage

### Basic Usage
```bash
python csv_to_moodle_dataset.py --input-csv sample_student_data.csv
```

### Custom Output Directory
```bash
python csv_to_moodle_dataset.py \
  --input-csv sample_student_data.csv \
  --output-dir ./my_json_data
```

---

## Output Files

The script generates 9 JSON files:

```
json_data/
├── users.json                 # Students with Faker-generated names
├── courses.json               # Courses from unique Course_IDs
├── enrollments.json           # Student-course relationships
├── clo_frameworks.json        # CLO definitions (4 per course)
├── clo_assignments.json       # Question→CLO mappings
├── assignments.json           # Quizzes with questions
├── grades.json                # Assignment grades from CSV
├── clo_grades.json            # CLO grades from CSV
└── engagement_events.json     # Engagement events from CSV metrics
```

---

## Data Mapping

### CSV → JSON Mapping

| CSV Column | JSON File | Field | Usage |
|-----------|-----------|-------|-------|
| Student_ID | users.json | userid | User identifier |
| Course_ID | courses.json | courseid | Course identifier |
| Assignment_Score | grades.json | grade | Assignment grade |
| CLO1_Score | clo_grades.json | grade | CLO1 grade |
| CLO2_Score | clo_grades.json | grade | CLO2 grade |
| CLO3_Score | clo_grades.json | grade | CLO3 grade |
| CLO4_Score | clo_grades.json | grade | CLO4 grade |
| Video_Engagement_Hours | engagement_events.json | context.duration_seconds | Event duration |
| Login_Frequency_Per_Week | engagement_events.json | event count | Number of events |
| Content_Access_Count | engagement_events.json | event count | Event frequency |

---

## Example Output

### users.json (Faker Generated)
```json
{
  "userid": 1000,
  "username": "john.smith1000",
  "firstname": "John",
  "lastname": "Smith",
  "email": "john.smith@example.com",
  "password": "SecurePass123!",
  "auth": "manual",
  "role": "student"
}
```

### grades.json (From CSV Assignment_Score)
```json
{
  "studentid": 1000,
  "assignmentid": 5000,
  "grade": 88.0,
  "timestamp": 1704067200
}
```

### clo_grades.json (From CSV CLO Scores)
```json
{
  "course_id": 100,
  "user_id": 1000,
  "competency_id": 1,
  "grade": 85.0,
  "note": null,
  "timestamp": 1704067200
}
```

### engagement_events.json (From CSV Engagement Metrics)
```json
{
  "event_id": 50000,
  "event_type": "module_viewed",
  "timestamp": 1704067200,
  "user_id": 1000,
  "course_id": 100,
  "module_id": null,
  "context": {
    "action": "view",
    "duration_seconds": 1200,
    "ip_address": "192.168.1.100"
  }
}
```

---

## Creating Your Own CSV

### Step 1: Create CSV File
```bash
# Create file with headers
echo "Student_ID,Course_ID,Attendance_Percentage,Assignment_Score,Quiz_Score,Midterm_Score,Final_Exam_Score,Forum_Participation,Video_Engagement_Hours,Content_Access_Count,Login_Frequency_Per_Week,CLO1_Score,CLO2_Score,CLO3_Score,CLO4_Score" > my_data.csv
```

### Step 2: Add Student Data
```bash
# Add rows
echo "S001,C001,95,88,92,85,90,8,12,45,5,85,88,90,87" >> my_data.csv
echo "S002,C001,85,75,80,78,82,6,8,30,3,78,80,82,79" >> my_data.csv
# ... more rows
```

### Step 3: Convert to JSON
```bash
python csv_to_moodle_dataset.py --input-csv my_data.csv
```

---

## Tips & Best Practices

### Data Quality
- Ensure Student_ID and Course_ID are unique identifiers
- Keep scores in 0-100 range for consistency
- Use realistic engagement metrics (hours, counts, frequency)
- Ensure CLO scores are between 0-100

### Performance
- For 100 students: ~1-2 seconds
- For 1000 students: ~5-10 seconds
- For 10000 students: ~30-60 seconds

### Validation
```bash
# Check generated files
ls -lh json_data/

# Count records
wc -l json_data/*.json

# Verify JSON syntax
python -m json.tool json_data/users.json > /dev/null && echo "Valid JSON"
```

---

## Troubleshooting

### "FileNotFoundError: No such file or directory"
```bash
# Check CSV file exists
ls -la sample_student_data.csv

# Use full path if needed
python csv_to_moodle_dataset.py --input-csv /path/to/sample_student_data.csv
```

### "KeyError: 'Student_ID'"
```
CSV headers don't match. Ensure headers are exactly:
Student_ID, Course_ID, Attendance_Percentage, ...
```

### "ValueError: could not convert string to float"
```
Check that numeric columns contain valid numbers, not text.
```

### Missing Faker
```bash
pip install faker
```

---

## Integration with CLOTool-PRISM

### Load Generated JSON into Database
```python
import json
from app import db, EngagementEvent, QuestionCLOMapping

# Load engagement events
with open('json_data/engagement_events.json') as f:
    events = json.load(f)

for event in events:
    db.session.add(EngagementEvent(
        event_type=event['event_type'],
        timestamp=event['timestamp'],
        user_id=event['user_id'],
        course_id=event['course_id'],
        module_id=event['module_id'],
        context=event['context']
    ))

db.session.commit()
```

---

## Summary

The CSV to Moodle converter:
- ✓ Reads student performance data from CSV
- ✓ Generates realistic user data with Faker
- ✓ Creates Moodle-compatible JSON files
- ✓ Maps CSV metrics to engagement events
- ✓ Preserves CLO scores and grades
- ✓ Ready for CLOTool-PRISM system

**Get started:**
```bash
python csv_to_moodle_dataset.py --input-csv sample_student_data.csv
```

