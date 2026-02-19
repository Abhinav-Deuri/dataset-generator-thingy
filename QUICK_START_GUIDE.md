# Quick Start Guide: Generate Dataset & Convert to CSV

## Complete Workflow

### Step 1: Generate JSON Dataset

```bash
python synthetic_data_as_json.py --num-courses 15 --students 600 --seed 42 --output-dir ./json_data
```

**Output:** 8 JSON files in `./json_data/`
- students.json
- courses.json
- enrollments.json
- clo_frameworks.json
- assignments.json
- clo_assignments.json
- student_attempts.json
- engagement_events.json

### Step 2: Convert JSON to CSV

```bash
python json_to_csv_converter.py --input-dir ./json_data --output-dir ./csv_data
```

**Output:** 9 CSV files in `./csv_data/`
- students.csv
- courses.csv
- enrollments.csv
- clo_frameworks.csv
- assignments.csv
- clo_assignments.csv
- student_attempts.csv
- engagement_events.csv
- **master_dataset.csv** (aggregated student performance data)

---

## One-Line Quick Test

```bash
# Generate small dataset and convert to CSV
python synthetic_data_as_json.py --num-courses 5 --students 100 --output-dir ./test_data && python json_to_csv_converter.py --input-dir ./test_data --output-dir ./test_csv
```

---

## CSV Files Explained

### 1. **students.csv**
Student demographic and ability data
```
student_id, first_name, last_name, full_name, email, enrollment_date, base_ability, engagement_level, year, major
```

### 2. **courses.csv**
Course information
```
course_id, course_code, course_name, semester, credits, instructor, department, description, start_date, end_date, max_students
```

### 3. **enrollments.csv**
Student-course enrollments
```
enrollment_id, course_id, student_id, enrollment_date, status, enrollment_type
```

### 4. **clo_frameworks.csv**
Course Learning Outcomes with Bloom's levels
```
course_id, course_name, clo_id, description, bloom_level, weight, formative_weight, summative_weight
```

### 5. **assignments.csv**
Quizzes and questions
```
quiz_id, course_id, title, description, time_limit_minutes, passing_score, available_from, available_until, question_id, question_number, question_text, question_type, points, difficulty
```

### 6. **clo_assignments.csv**
Question-to-CLO mappings
```
question_id, quiz_id, course_id, clo_id, clo_description, bloom_level
```

### 7. **student_attempts.csv**
Student quiz attempt records
```
attempt_id, student_id, quiz_id, question_id, is_correct, points_earned, points_possible, time_spent_seconds, attempt_number, timestamp
```

### 8. **engagement_events.csv**
Student engagement tracking
```
event_id, student_id, course_id, event_type, timestamp, duration_seconds, resource_id, session_id
```

### 9. **master_dataset.csv** ⭐ (Most Useful)
Aggregated student performance per course
```
student_id, first_name, last_name, email, base_ability, engagement_level, year, major,
course_id, course_code, course_name, semester, enrollment_date, enrollment_type,
total_quiz_attempts, correct_attempts, accuracy_percentage,
total_points_possible, total_points_earned, average_time_per_question_seconds,
total_engagement_time_seconds, engagement_event_count, course_start_date, course_end_date
```

---

## Example Usage

### Generate 20 courses with 500 students
```bash
python synthetic_data_as_json.py --num-courses 20 --students 500 --seed 123 --output-dir ./large_dataset
python json_to_csv_converter.py --input-dir ./large_dataset --output-dir ./large_dataset_csv
```

### Generate with custom seed for reproducibility
```bash
python synthetic_data_as_json.py --num-courses 10 --students 300 --seed 999 --output-dir ./reproducible_data
python json_to_csv_converter.py --input-dir ./reproducible_data --output-dir ./reproducible_csv
```

---

## File Locations After Generation

```
your_project/
├── synthetic_data_as_json.py
├── json_to_csv_converter.py
├── json_data/                    ← JSON files (8 files)
│   ├── students.json
│   ├── courses.json
│   ├── enrollments.json
│   ├── clo_frameworks.json
│   ├── assignments.json
│   ├── clo_assignments.json
│   ├── student_attempts.json
│   └── engagement_events.json
└── csv_data/                     ← CSV files (9 files)
    ├── students.csv
    ├── courses.csv
    ├── enrollments.csv
    ├── clo_frameworks.csv
    ├── assignments.csv
    ├── clo_assignments.json
    ├── student_attempts.csv
    ├── engagement_events.csv
    └── master_dataset.csv        ← Use this for analysis!
```

---

## Validation

### Check JSON generation
```bash
python validate_dataset.py
```

### Check CSV files
```bash
# Count records in each CSV
wc -l csv_data/*.csv

# View first few rows
head -5 csv_data/master_dataset.csv

# Get summary statistics
python -c "import pandas as pd; df = pd.read_csv('csv_data/master_dataset.csv'); print(df.describe())"
```

---

## Next Steps

1. **Analyze in Excel/Sheets**: Open `master_dataset.csv` in Excel or Google Sheets
2. **Import to Database**: Use any CSV import tool to load into your database
3. **Upload to Moodle**: Use `upload_data.py` with the JSON files
4. **Data Analysis**: Use pandas/Python to analyze the CSV files

---

## Troubleshooting

### "No such file or directory: json_data"
Make sure you ran the generator first:
```bash
python synthetic_data_as_json.py --output-dir ./json_data
```

### CSV files are empty
Check that JSON files were generated correctly:
```bash
ls -lh json_data/
```

### Want to regenerate with different parameters?
```bash
# Delete old files
rm -rf json_data csv_data

# Generate new dataset
python synthetic_data_as_json.py --num-courses 20 --students 800 --output-dir ./json_data
python json_to_csv_converter.py --input-dir ./json_data --output-dir ./csv_data
```

---

## Performance Notes

| Courses | Students | Generation Time | CSV Conversion Time |
|---------|----------|-----------------|-------------------|
| 5       | 100      | ~2 seconds      | ~1 second         |
| 10      | 300      | ~5 seconds      | ~2 seconds        |
| 15      | 600      | ~10 seconds     | ~3 seconds        |
| 20      | 1000     | ~15 seconds     | ~5 seconds        |

---

## Questions?

- **JSON files**: See `synthetic_data_as_json.py` for generation logic
- **CSV conversion**: See `json_to_csv_converter.py` for conversion logic
- **Data validation**: See `validate_dataset.py` for validation checks
