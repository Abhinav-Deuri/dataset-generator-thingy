# Dataset Generation - Complete Guide

## Overview

This tool generates realistic educational datasets with students, courses, CLOs, quizzes, and engagement data. It creates both JSON and CSV files ready for analysis, database import, or Moodle upload.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Generate dataset
python generate_and_convert.py --num-courses 15 --students 600

# Check results
ls -lh csv_data/
head -5 csv_data/master_dataset.csv
```

## Scripts

### generate_and_convert.py (Recommended)
One-command script that generates JSON and converts to CSV.

```bash
python generate_and_convert.py --num-courses 15 --students 600
```

### synthetic_data_as_json.py
Generate JSON dataset only.

```bash
python synthetic_data_as_json.py --num-courses 15 --students 600 --output-dir ./json_data
```

### json_to_csv_converter.py
Convert existing JSON files to CSV.

```bash
python json_to_csv_converter.py --input-dir ./json_data --output-dir ./csv_data
```

### test_generation.py
Test the complete pipeline.

```bash
python test_generation.py
```

## Output Files

### JSON Files (8 files)
- `students.json` - 600 student records
- `courses.json` - 15 course records
- `enrollments.json` - 450-750 enrollment records
- `clo_frameworks.json` - 60-80 CLO framework records
- `assignments.json` - 1000+ quiz and question records
- `clo_assignments.json` - 1000+ question-to-CLO mappings
- `student_attempts.json` - 5000+ quiz attempt records
- `engagement_events.json` - 10000+ engagement event records

### CSV Files (9 files)
- `students.csv` - Student demographics
- `courses.csv` - Course information
- `enrollments.csv` - Student-course enrollments
- `clo_frameworks.csv` - Learning outcomes with Bloom's levels
- `assignments.csv` - Quizzes and questions
- `clo_assignments.csv` - Question-to-CLO mappings
- `student_attempts.csv` - Quiz attempt records
- `engagement_events.csv` - Engagement tracking
- **`master_dataset.csv`** ⭐ - Aggregated student performance

## Master Dataset CSV

The `master_dataset.csv` contains one row per student per course with:

```
student_id, first_name, last_name, email, base_ability, engagement_level, year, major,
course_id, course_code, course_name, semester, enrollment_date, enrollment_type,
total_quiz_attempts, correct_attempts, accuracy_percentage,
total_points_possible, total_points_earned, average_time_per_question_seconds,
total_engagement_time_seconds, engagement_event_count, course_start_date, course_end_date
```

**Perfect for:**
- Excel/Sheets analysis
- Database import
- Statistical analysis
- Reporting
- Predictive modeling

## Data Characteristics

### Students (600)
- Realistic names (Faker library)
- Base ability: normally distributed (mean=0.7, std=0.15)
- Engagement levels: 20% low, 50% medium, 30% high
- Years: 1-4 (freshman to senior)
- Majors: 6 different options

### Courses (15)
- Realistic course names and codes
- 4-8 CLOs per course
- 5-12 quizzes per course
- 8-15 questions per quiz

### Enrollments
- 30-50 students per course
- 90% active, 10% dropped
- Enrollment types: 85% regular, 10% audit, 5% honors

### Performance
- Quiz attempts: 70-100% of questions
- Accuracy: based on student ability and difficulty
- Time-on-task: realistic based on difficulty
- Engagement: 20-100 events per student per course

## Usage Examples

### Generate with defaults
```bash
python generate_and_convert.py
# Creates: json_data/ and csv_data/
# 15 courses, 600 students
```

### Generate 20 courses with 1000 students
```bash
python generate_and_convert.py --num-courses 20 --students 1000
```

### Generate with reproducible seed
```bash
python generate_and_convert.py --num-courses 15 --students 600 --seed 12345
```

### Custom output directories
```bash
python generate_and_convert.py \
  --num-courses 15 \
  --students 600 \
  --json-dir ./my_json \
  --csv-dir ./my_csv
```

### Generate only JSON (skip CSV)
```bash
python generate_and_convert.py --skip-csv
```

## Performance

| Courses | Students | Time |
|---------|----------|------|
| 5       | 100      | 3 sec |
| 10      | 300      | 7 sec |
| 15      | 600      | 13 sec |
| 20      | 1000     | 20 sec |

## Verification

### Check generation worked
```bash
python test_generation.py
```

### View CSV files
```bash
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

## Troubleshooting

### Error: "ModuleNotFoundError: No module named 'faker'"
```bash
pip install faker
```

### CSV files are empty
```bash
# Check JSON files were generated
ls -lh json_data/
```

### Want to regenerate
```bash
rm -rf json_data csv_data
python generate_and_convert.py --num-courses 15 --students 600
```

### Getting different data each time?
```bash
# Use a fixed seed
python generate_and_convert.py --seed 42
```

## Next Steps

1. **Analyze in Excel**
   - Open `csv_data/master_dataset.csv`
   - Create pivot tables
   - Generate charts

2. **Import to Database**
   ```bash
   # MySQL example
   mysqlimport --local --fields-terminated-by=',' \
     -u user -p database csv_data/*.csv
   ```

3. **Upload to Moodle**
   - Use JSON files with Moodle API

4. **Analyze with Python**
   ```bash
   python -c "import pandas as pd; df = pd.read_csv('csv_data/master_dataset.csv'); print(df.groupby('course_name')['accuracy_percentage'].mean())"
   ```

## Support

For detailed information about Faker usage, see [FAKER_USAGE_GUIDE.md](FAKER_USAGE_GUIDE.md).

For questions or issues, please open an issue on GitHub.
