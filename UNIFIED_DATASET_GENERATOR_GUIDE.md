# Unified Dataset Generator Guide

## Overview

`generate_complete_dataset.py` is the primary tool for generating complete synthetic LMS datasets with all required components for the CLOTool-PRISM system. It combines pandas-based CSV generation with Faker-generated realistic data and produces both JSON files (for API integration) and CSV files (for Excel analysis).

## What It Generates

### JSON Files (10 files)
1. **users.json** - User accounts with Faker-generated names, emails, passwords
2. **courses.json** - Course definitions
3. **enrollments.json** - User-course enrollments
4. **clo_frameworks.json** - CLO framework definitions
5. **clos.json** - Individual CLOs (4 per course)
6. **assignments.json** - Assignment definitions
7. **clo_assignments.json** - CLO-assignment mappings
8. **grades.json** - Student assignment grades
9. **clo_grades.json** - Student CLO competency grades
10. **engagement_events.json** - User engagement events (login, quiz_attempted, module_viewed, etc.)

### CSV Files (1 file)
- **input_students.csv** - Student performance data with 15 columns for Excel analysis

## Quick Start

### Basic Usage
```bash
python generate_complete_dataset.py
```

This generates:
- 200 students
- 5 courses
- 2000 engagement events
- All files saved to `./json_data/`

### Custom Parameters
```bash
python generate_complete_dataset.py --num-students 500 --num-courses 10 --num-events 5000
```

## Data Schema

### CSV Columns (input_students.csv)
```
Student_ID              - Unique student identifier (S0001, S0002, ...)
Course_ID               - Course identifier (C001, C002, ...)
Attendance_Percentage   - Attendance rate (0-100)
Assignment_Score        - Average assignment score (0-100)
Quiz_Score              - Average quiz score (0-100)
Midterm_Score           - Midterm exam score (0-100)
Final_Exam_Score        - Final exam score (0-100)
Forum_Participation     - Number of forum posts (0-50)
Video_Engagement_Hours  - Hours spent on video content (0-20)
Content_Access_Count    - Number of content accesses (5-100)
Login_Frequency_Per_Week - Logins per week (1-14)
CLO1_Score              - CLO 1 competency score (0-100)
CLO2_Score              - CLO 2 competency score (0-100)
CLO3_Score              - CLO 3 competency score (0-100)
CLO4_Score              - CLO 4 competency score (0-100)
```

### JSON Schema Examples

#### users.json
```json
{
  "userid": 1,
  "username": "danielle.johnson82",
  "firstname": "Danielle",
  "lastname": "Johnson",
  "email": "john21@example.net",
  "password": "J#+P@CsS4Vl8",
  "auth": "manual",
  "role": "student"
}
```

#### engagement_events.json
```json
{
  "event_type": "quiz_attempted",
  "timestamp": "2025-08-23T07:08:33",
  "user_id": 119,
  "course_id": 4,
  "module_id": 16,
  "context": {
    "duration_seconds": 657,
    "completion": false,
    "ip_address": "83.241.87.147"
  }
}
```

#### clo_grades.json
```json
{
  "course_id": 3,
  "user_id": 1,
  "competency_id": 9,
  "grade": 53.43,
  "note": "Student demonstrated understanding of core concepts"
}
```

## Data Relationships

- **Users → Enrollments → Courses**: Each user is enrolled in multiple courses
- **Courses → CLO Frameworks → CLOs**: Each course has 1 framework with 4 CLOs
- **Courses → Assignments**: Each course has multiple assignments
- **Assignments → CLO Assignments**: Each assignment maps to CLOs
- **Enrollments → Grades**: Each enrollment has grades for assignments
- **Enrollments → CLO Grades**: Each enrollment has grades for CLOs
- **Enrollments → Engagement Events**: Each enrollment generates engagement events

## Data Integrity Features

### Unique Constraints
- **Engagement Events**: Unique on (timestamp, user_id, event_type, module_id)
  - Prevents duplicate event recording
  - Handles concurrent submissions

### Event Types
- `login` - User login event
- `quiz_attempted` - Quiz submission
- `module_viewed` - Module access
- `forum_post` - Forum participation
- `assignment_submitted` - Assignment submission

## Integration with CLOTool-PRISM

### API Endpoints
The generated JSON files can be uploaded via:

1. **Batch Upload Engagement Events**
   ```
   POST /api/engagement/batch
   ```
   Accepts `engagement_events.json` format

2. **Individual Event Upload**
   ```
   POST /api/engagement
   ```
   Accepts single event from `engagement_events.json`

### Database Models
Generated data matches these app.py models:
- `EngagementEvent` - Engagement event schema
- `QuestionCLOMapping` - CLO-question relationships
- User, Course, Enrollment models

## Customization

### Modify Default Parameters
Edit `generate_complete_dataset.py`:
```python
NUM_STUDENTS = 200      # Change number of students
NUM_COURSES = 5         # Change number of courses
```

### Adjust Event Distribution
In `generate_engagement_events()`:
```python
event_types = ['login', 'quiz_attempted', 'module_viewed', 'forum_post', 'assignment_submitted']
weights = [0.2, 0.3, 0.3, 0.1, 0.1]  # Adjust event type distribution
```

## Output Location

All files are saved to `./json_data/` directory:
- JSON files: `./json_data/*.json`
- CSV files: `./json_data/*.csv`

## Troubleshooting

### Missing Dependencies
```bash
pip install pandas numpy faker
```

### Permission Errors
Ensure write permissions to `./json_data/` directory:
```bash
mkdir -p json_data
chmod 755 json_data
```

### Large Dataset Generation
For 1000+ students, increase timeout:
```bash
timeout 120 python generate_complete_dataset.py --num-students 1000
```

## Next Steps

1. **Generate Dataset**: Run `python generate_complete_dataset.py`
2. **Verify Output**: Check `./json_data/` for all 11 files
3. **Upload to API**: Use batch endpoints to load data
4. **Analyze in Excel**: Open `input_students.csv` for performance analysis
5. **Dashboard**: View engagement metrics in CLOTool-PRISM dashboard

## Performance Metrics

Typical generation times:
- 200 students, 5 courses, 2000 events: ~5-10 seconds
- 500 students, 10 courses, 5000 events: ~15-20 seconds
- 1000 students, 20 courses, 10000 events: ~30-45 seconds

## Support

For issues or questions:
1. Check data in `./json_data/` directory
2. Verify JSON structure matches schema examples
3. Ensure all required columns present in CSV
4. Check app.py for model definitions
