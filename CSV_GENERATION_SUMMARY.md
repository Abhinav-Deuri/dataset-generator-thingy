# CSV Generation Summary

## What You Now Have

I've created **3 new scripts** to generate datasets and convert them to CSV:

### 1. **synthetic_data_as_json.py** (Already existed)
Generates realistic educational dataset as JSON files

### 2. **json_to_csv_converter.py** (NEW)
Converts JSON files to 9 CSV files including a master dataset

### 3. **generate_and_convert.py** (NEW)
One-command script that does both steps automatically

---

## How to Use

### Option A: One Command (Easiest)

```bash
python generate_and_convert.py --num-courses 15 --students 600
```

This will:
1. Generate JSON files in `./json_data/`
2. Convert to CSV files in `./csv_data/`
3. Create `master_dataset.csv` with aggregated student performance

### Option B: Step by Step

```bash
# Step 1: Generate JSON
python synthetic_data_as_json.py --num-courses 15 --students 600 --output-dir ./json_data

# Step 2: Convert to CSV
python json_to_csv_converter.py --input-dir ./json_data --output-dir ./csv_data
```

### Option C: Custom Parameters

```bash
# Generate 20 courses with 1000 students, custom seed
python generate_and_convert.py --num-courses 20 --students 1000 --seed 999 --json-dir ./my_data --csv-dir ./my_csv

# Or just JSON (skip CSV conversion)
python generate_and_convert.py --num-courses 15 --students 600 --skip-csv
```

---

## CSV Files Generated

After running the converter, you'll have 9 CSV files:

| File | Records | Purpose |
|------|---------|---------|
| **students.csv** | 600 | Student demographics & ability |
| **courses.csv** | 15 | Course information |
| **enrollments.csv** | 450-750 | Student-course enrollments |
| **clo_frameworks.csv** | 60-80 | Learning outcomes with Bloom's levels |
| **assignments.csv** | 1000+ | Quizzes and questions |
| **clo_assignments.csv** | 1000+ | Question-to-CLO mappings |
| **student_attempts.csv** | 5000+ | Quiz attempt records |
| **engagement_events.csv** | 10000+ | Student engagement tracking |
| **master_dataset.csv** ⭐ | 450-750 | **Aggregated student performance** |

---

## Master Dataset CSV (Most Useful)

The `master_dataset.csv` contains one row per student per course with:

```
student_id, first_name, last_name, email, base_ability, engagement_level, year, major,
course_id, course_code, course_name, semester, enrollment_date, enrollment_type,
total_quiz_attempts, correct_attempts, accuracy_percentage,
total_points_possible, total_points_earned, average_time_per_question_seconds,
total_engagement_time_seconds, engagement_event_count, course_start_date, course_end_date
```

**Use this for:**
- Excel/Sheets analysis
- Database import
- Statistical analysis
- Reporting to stakeholders

---

## File Locations

After running `generate_and_convert.py`:

```
your_project/
├── synthetic_data_as_json.py
├── json_to_csv_converter.py
├── generate_and_convert.py
├── json_data/                    ← 8 JSON files
│   ├── students.json
│   ├── courses.json
│   ├── enrollments.json
│   ├── clo_frameworks.json
│   ├── assignments.json
│   ├── clo_assignments.json
│   ├── student_attempts.json
│   └── engagement_events.json
└── csv_data/                     ← 9 CSV files
    ├── students.csv
    ├── courses.csv
    ├── enrollments.csv
    ├── clo_frameworks.csv
    ├── assignments.csv
    ├── clo_assignments.csv
    ├── student_attempts.csv
    ├── engagement_events.csv
    └── master_dataset.csv        ← Use this!
```

---

## Quick Examples

### Generate and convert with defaults
```bash
python generate_and_convert.py
# Creates: json_data/ and csv_data/
```

### Generate 20 courses, 1000 students
```bash
python generate_and_convert.py --num-courses 20 --students 1000
```

### Generate with reproducible seed
```bash
python generate_and_convert.py --num-courses 15 --students 600 --seed 12345
```

### Generate only JSON (no CSV)
```bash
python generate_and_convert.py --skip-csv
```

### Custom output directories
```bash
python generate_and_convert.py --json-dir ./my_json --csv-dir ./my_csv
```

---

## Verify Generation

### Check file sizes
```bash
ls -lh json_data/
ls -lh csv_data/
```

### Count records
```bash
wc -l csv_data/*.csv
```

### View sample data
```bash
head -5 csv_data/master_dataset.csv
```

### Get statistics (requires pandas)
```bash
python -c "import pandas as pd; df = pd.read_csv('csv_data/master_dataset.csv'); print(df.describe())"
```

---

## Performance

| Courses | Students | Time |
|---------|----------|------|
| 5       | 100      | ~3 sec |
| 10      | 300      | ~7 sec |
| 15      | 600      | ~13 sec |
| 20      | 1000     | ~20 sec |

---

## What's in Each CSV?

### students.csv
```
student_id,first_name,last_name,full_name,email,enrollment_date,base_ability,engagement_level,year,major
10001,John,Smith,John Smith,john.smith@university.edu,2025-01-15,0.742,medium,2,Computer Science
```

### master_dataset.csv (Most Important)
```
student_id,first_name,last_name,email,base_ability,engagement_level,year,major,course_id,course_code,course_name,semester,enrollment_date,enrollment_type,total_quiz_attempts,correct_attempts,accuracy_percentage,total_points_possible,total_points_earned,average_time_per_question_seconds,total_engagement_time_seconds,engagement_event_count,course_start_date,course_end_date
10001,John,Smith,john.smith@university.edu,0.742,medium,2,Computer Science,100,CS101,Introduction to Python Programming,Fall 2024,2024-08-08,regular,45,32,71.11,150,107,95.23,12450,68,2024-08-15,2024-11-13
```

---

## Next Steps

1. **Generate dataset**
   ```bash
   python generate_and_convert.py --num-courses 15 --students 600
   ```

2. **Analyze in Excel**
   - Open `csv_data/master_dataset.csv` in Excel
   - Create pivot tables
   - Generate charts

3. **Import to database**
   ```bash
   # MySQL example
   mysqlimport --local --fields-terminated-by=',' --lines-terminated-by='\n' \
     -u user -p database csv_data/*.csv
   ```

4. **Upload to Moodle**
   ```bash
   python upload_data.py
   ```

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'faker'"
```bash
pip install faker
```

### CSV files are empty
Check JSON files were generated:
```bash
ls -lh json_data/
```

### Want to regenerate?
```bash
rm -rf json_data csv_data
python generate_and_convert.py --num-courses 20 --students 800
```

---

## Summary

You now have a complete pipeline:

```
Generate JSON → Convert to CSV → Analyze/Import
```

**One command does it all:**
```bash
python generate_and_convert.py --num-courses 15 --students 600
```

The CSV files are ready for:
- ✓ Excel/Sheets analysis
- ✓ Database import
- ✓ Statistical analysis
- ✓ Reporting
- ✓ Moodle upload (via JSON)
