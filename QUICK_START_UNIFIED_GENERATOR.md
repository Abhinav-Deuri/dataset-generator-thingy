# Quick Start: Unified Dataset Generator

## One-Command Setup

```bash
# Generate complete dataset with defaults (200 students, 5 courses, 2000 events)
python generate_complete_dataset.py
```

## Output Files

All files saved to `./json_data/`:

| File | Records | Purpose |
|------|---------|---------|
| users.json | 200 | User accounts with Faker data |
| courses.json | 5 | Course definitions |
| enrollments.json | ~600 | User-course enrollments |
| clo_frameworks.json | 5 | CLO frameworks (1 per course) |
| clos.json | 20 | CLOs (4 per course) |
| assignments.json | 20 | Assignments (4 per course) |
| clo_assignments.json | 40 | CLO-assignment mappings |
| grades.json | ~2400 | Assignment grades |
| clo_grades.json | ~2400 | CLO competency grades |
| engagement_events.json | 2000 | User engagement events |
| input_students.csv | ~600 | Excel-ready performance data |

## Custom Parameters

```bash
# Generate 500 students, 10 courses, 5000 events
python generate_complete_dataset.py --num-students 500 --num-courses 10 --num-events 5000

# Generate 1000 students (large dataset)
python generate_complete_dataset.py --num-students 1000
```

## CSV Columns (input_students.csv)

```
Student_ID, Course_ID, Attendance_Percentage, Assignment_Score, Quiz_Score,
Midterm_Score, Final_Exam_Score, Forum_Participation, Video_Engagement_Hours,
Content_Access_Count, Login_Frequency_Per_Week, CLO1_Score, CLO2_Score,
CLO3_Score, CLO4_Score
```

## Next Steps

1. ✓ Run generator
2. ✓ Check `./json_data/` for all 11 files
3. ✓ Open `input_students.csv` in Excel
4. ✓ Upload JSON files via API endpoints
5. ✓ View dashboard in CLOTool-PRISM

## Troubleshooting

**Missing dependencies?**
```bash
pip install pandas numpy faker
```

**Permission denied?**
```bash
mkdir -p json_data
```

**Need help?**
See `UNIFIED_DATASET_GENERATOR_GUIDE.md` for detailed documentation.
