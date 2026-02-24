# CLOTool-PRISM Dataset Generator

Generate complete synthetic LMS datasets with students, courses, CLOs, assignments, and engagement events. Produces both JSON (for API integration) and CSV (for Excel analysis).

## Features

✓ **Complete Dataset** - 200 students, 5 courses, 2000 engagement events (customizable)  
✓ **Realistic Data** - Faker-generated names, emails, passwords, IP addresses  
✓ **Dual Output** - 10 JSON files + 1 CSV file with 15 performance columns  
✓ **API-Ready** - JSON matches CLOTool-PRISM app.py models exactly  
✓ **Data Integrity** - Unique constraints on engagement events, proper relationships  
✓ **Fast** - 200 students in ~5-10 seconds  

## Quick Start

### 1. Install Dependencies
```bash
pip install pandas numpy faker
```

### 2. Generate Dataset
```bash
python generate_complete_dataset.py
```

### 3. Check Results
```bash
ls -lh json_data/
head -5 json_data/input_students.csv
```

## Usage Examples

### Generate with defaults (200 students, 5 courses, 2000 events)
```bash
python generate_complete_dataset.py
```

### Generate 500 students with 10 courses
```bash
python generate_complete_dataset.py --num-students 500 --num-courses 10
```

### Generate large dataset (1000 students)
```bash
python generate_complete_dataset.py --num-students 1000 --num-events 5000
```

## Output Files

### JSON Files (10 files in `json_data/`)
- `users.json` - User accounts with Faker data
- `courses.json` - Course definitions
- `enrollments.json` - User-course enrollments
- `clo_frameworks.json` - CLO framework definitions
- `clos.json` - Individual CLOs (4 per course)
- `assignments.json` - Assignment definitions
- `clo_assignments.json` - CLO-assignment mappings
- `grades.json` - Student assignment grades
- `clo_grades.json` - Student CLO competency grades
- `engagement_events.json` - User engagement events

### CSV Files (1 file in `json_data/`)
- **`input_students.csv`** - Student performance data (15 columns for Excel)

## CSV Columns

```
Student_ID, Course_ID, Attendance_Percentage, Assignment_Score, Quiz_Score,
Midterm_Score, Final_Exam_Score, Forum_Participation, Video_Engagement_Hours,
Content_Access_Count, Login_Frequency_Per_Week, CLO1_Score, CLO2_Score,
CLO3_Score, CLO4_Score
```

## Data Schema

### Engagement Events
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

### CLO Grades
```json
{
  "course_id": 3,
  "user_id": 1,
  "competency_id": 9,
  "grade": 53.43,
  "note": "Student demonstrated understanding"
}
```

## Documentation

- **[UNIFIED_DATASET_GENERATOR_GUIDE.md](UNIFIED_DATASET_GENERATOR_GUIDE.md)** - Complete guide
- **[QUICK_START_UNIFIED_GENERATOR.md](QUICK_START_UNIFIED_GENERATOR.md)** - Quick reference
- **[docs/FAKER_USAGE_GUIDE.md](docs/FAKER_USAGE_GUIDE.md)** - Faker library usage

## Requirements

- Python 3.7+
- pandas
- numpy
- faker

## Installation

```bash
pip install -r requirements.txt
```

## Performance

| Students | Courses | Events | Time |
|----------|---------|--------|------|
| 200      | 5       | 2000   | 5-10 sec |
| 500      | 10      | 5000   | 15-20 sec |
| 1000     | 20      | 10000  | 30-45 sec |

## Integration with CLOTool-PRISM

### Upload Engagement Events
```bash
# Batch upload
curl -X POST http://localhost:5000/api/engagement/batch \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d @json_data/engagement_events.json
```

### Analyze in Excel
1. Open `json_data/input_students.csv` in Excel
2. Create pivot tables for performance analysis
3. Filter by Course_ID or Student_ID

## Troubleshooting

### Missing dependencies
```bash
pip install pandas numpy faker
```

### Permission denied
```bash
mkdir -p json_data
```

### Need help
See `UNIFIED_DATASET_GENERATOR_GUIDE.md` for detailed documentation.

## License

MIT License - see LICENSE file for details

---

**Ready to generate your dataset?**

```bash
python generate_complete_dataset.py
```

Your files will be in `./json_data/` ready for analysis and API upload!
