# Dataset Generation Guide - Enhanced Version

Complete step-by-step guide for generating and uploading large-scale synthetic Moodle datasets (10-20 courses, 30-50 students per course).

## Quick Start

### Generate Dataset (15 courses, 40 students each)
```bash
python synthetic_data_as_json.py --num-courses 15 --students-per-course 40
```

### Validate Dataset
```bash
python validate_dataset.py
```

### Upload to Moodle
```bash
python upload_data_enhanced.py --token YOUR_MOODLE_TOKEN
```

---

## Detailed Instructions

### Step 1: Generate Synthetic Dataset

The enhanced `synthetic_data_as_json.py` generates complete datasets without requiring external CSV files.

#### Basic Usage
```bash
# Generate 15 courses with 40 students each (default)
python synthetic_data_as_json.py

# Generate 20 courses with 50 students each
python synthetic_data_as_json.py --num-courses 20 --students-per-course 50

# Generate with custom seed for reproducibility
python synthetic_data_as_json.py --num-courses 15 --students-per-course 40 --seed 123

# Generate to custom output directory
python synthetic_data_as_json.py --num-courses 15 --output-dir ./my_dataset
```

#### Command-Line Options
```
--num-courses              Number of courses to generate (default: 15)
--students-per-course      Students per course (default: 40)
--seed                     Random seed for reproducibility (default: 42)
--output-dir               Output directory for JSON files (default: json_data)
--csv-path                 Path to existing CSV file (optional, generates synthetic if not provided)
```

#### What Gets Generated

The script creates 10 JSON files in the output directory:

| File | Records | Purpose |
|------|---------|---------|
| `users.json` | 600-1000 | User accounts (students + teachers) |
| `courses.json` | 15-20 | Course definitions |
| `enrollments.json` | 450-1000 | Course enrollments |
| `clo_frameworks.json` | 15-20 | CLO organizational containers |
| `clos.json` | 60-80 | Learning outcomes (4 per course) |
| `clo_assignments.json` | 60-80 | CLO-to-course mappings |
| `assignments.json` | 30-40 | Assignments/activities (2 per course) |
| `grades.json` | 1200-3200 | Assignment grades |
| `clo_grades.json` | 1200-3200 | CLO-based grades |
| `moodle_like_export.json` | Combined | Single-file export for bulk import |

#### Example Output
```
======================================================================
MOODLE SYNTHETIC DATA GENERATOR
======================================================================
[*] Configuration:
    Courses: 15
    Students per course: 40
    Total students: 600
    Seed: 42
    Output directory: json_data

[*] Generating synthetic CSV: 15 courses × 40 students/course
[✓] Generated synthetic CSV: json_data/synthetic_data.csv
    Total records: 600

[*] Data Summary:
    Unique students in CSV: 600
    Unique courses in CSV: 15

[*] Synthesizing users...
    Created 615 users (600 students + 15 teachers)

[*] Creating courses...
    Created 15 courses

[*] Creating enrollments...
    Created 615 enrollments

[*] Creating CLO frameworks and CLOs...
    Created 15 frameworks, 60 CLOs, 30 assignments

[*] Creating grades...
    Created 1200 assignment grades, 2400 CLO grades

[*] Writing JSON files to json_data...
[✓] JSON files written successfully!

======================================================================
SUMMARY
======================================================================
Users:              615
Courses:            15
Enrollments:        615
CLO Frameworks:     15
CLOs:               60
Assignments:        30
Assignment Grades:  1200
CLO Grades:         2400
Output Directory:   /path/to/json_data
======================================================================
```

---

### Step 2: Validate Dataset

Before uploading, validate the generated dataset for integrity.

#### Basic Usage
```bash
# Validate default json_data directory
python validate_dataset.py

# Validate custom directory
python validate_dataset.py --json-dir ./my_dataset
```

#### What Gets Validated

- **Users**: No duplicate usernames/emails, all required fields present
- **Courses**: No duplicate shortnames, all required fields present
- **Enrollments**: Valid role IDs, correct student/teacher counts
- **CLOs**: All required fields, proper framework references
- **Assignments**: All required fields, valid course references
- **Grades**: Grade values in valid range (0-100), all required fields
- **CLO Grades**: Grade values in valid range, all required fields

#### Example Output
```
======================================================================
DATASET VALIDATOR
======================================================================
[*] Validating dataset in: /path/to/json_data

[*] Validating users...
    [✓] 615 users (600 students, 15 teachers)

[*] Validating courses...
    [✓] 15 courses

[*] Validating enrollments...
    [✓] 615 enrollments (600 students, 15 teachers)
    [✓] Average 40.0 students per course

[*] Validating CLOs...
    [✓] 60 CLOs

[*] Validating assignments...
    [✓] 30 assignments

[*] Validating grades...
    [✓] 1200 assignment grades

[*] Validating CLO grades...
    [✓] 2400 CLO grades

======================================================================
VALIDATION RESULTS
======================================================================

[✓] No errors found

[*] STATISTICS:
    assignments_total: 30
    avg_students_per_course: 40.0
    clo_grades_total: 2400
    clos_total: 60
    courses_total: 15
    enrollments_students: 600
    enrollments_teachers: 15
    enrollments_total: 615
    grades_total: 1200
    users_students: 600
    users_teachers: 15
    users_total: 615

======================================================================
[✓] Validation PASSED
======================================================================
```

---

### Step 3: Upload to Moodle

Upload the validated dataset to your Moodle instance using the enhanced uploader with batching.

#### Prerequisites

1. Moodle instance running and accessible
2. Web service token with appropriate permissions
3. Enabled web services in Moodle

#### Get Your Moodle Token

1. Log in to Moodle as admin
2. Go to **Site administration → Server → Web services → Manage tokens**
3. Create a new token for your user
4. Copy the token

#### Basic Usage
```bash
# Upload to default Moodle instance (http://localhost/moodle)
python upload_data_enhanced.py --token YOUR_TOKEN

# Upload to custom Moodle URL
python upload_data_enhanced.py --moodle-url http://moodle.example.com --token YOUR_TOKEN

# Upload from custom JSON directory
python upload_data_enhanced.py --json-dir ./my_dataset --token YOUR_TOKEN

# Specify custom log directory
python upload_data_enhanced.py --token YOUR_TOKEN --log-dir ./upload_logs
```

#### Command-Line Options
```
--moodle-url    Moodle URL (default: http://localhost/moodle)
--token         Moodle web service token (required)
--json-dir      JSON data directory (default: json_data)
--log-dir       Log directory (default: logs)
```

#### Upload Process

The uploader processes data in this order:

1. **Users** (batch size: 100)
   - Creates all student and teacher accounts
   - Generates unique usernames and secure passwords

2. **Courses** (batch size: 20)
   - Creates all course definitions
   - Sets course categories and summaries

3. **Enrollments** (batch size: 500)
   - Enrolls students in courses (role 5)
   - Assigns teachers to courses (role 3)

4. **CLO Frameworks**
   - Creates competency frameworks for each course

5. **CLOs**
   - Creates learning outcomes within frameworks

#### Example Output
```
======================================================================
MOODLE DATA UPLOADER - ENHANCED
======================================================================
[*] Configuration:
    Moodle URL: http://localhost/moodle
    JSON Directory: /path/to/json_data
    Log Directory: /path/to/logs

======================================================================
UPLOADING USERS
======================================================================
[*] Uploading 615 users (batch size: 100)...
    Creating users 1-100/615...
    Creating users 101-200/615...
    Creating users 201-300/615...
    Creating users 301-400/615...
    Creating users 401-500/615...
    Creating users 501-600/615...
    Creating users 601-615/615...
[✓] Successfully uploaded 615 users

======================================================================
UPLOADING COURSES
======================================================================
[*] Uploading 15 courses (batch size: 20)...
    Creating courses 1-15/15...
[✓] Successfully uploaded 15 courses

======================================================================
UPLOADING ENROLLMENTS
======================================================================
[*] Uploading 615 enrollments (batch size: 500)...
    Enrolling users 1-500/615...
    Enrolling users 501-615/615...
[✓] Successfully uploaded 615 enrollments

======================================================================
UPLOADING CLO FRAMEWORKS
======================================================================
[*] Uploading 15 CLO frameworks...
    Created 5/15 frameworks...
    Created 10/15 frameworks...
    Created 15/15 frameworks...
[✓] Successfully uploaded 15/15 CLO frameworks

======================================================================
UPLOADING CLOs
======================================================================
[*] Uploading 60 CLOs...
    Created 10/60 CLOs...
    Created 20/60 CLOs...
    Created 30/60 CLOs...
    Created 40/60 CLOs...
    Created 50/60 CLOs...
    Created 60/60 CLOs...
[✓] Successfully uploaded 60/60 CLOs

======================================================================
UPLOAD COMPLETE
======================================================================
[✓] Overall status: SUCCESS
[*] Check logs for details: /path/to/logs
======================================================================
```

#### Upload Logs

Session logs are saved to `logs/upload_session_YYYYMMDD_HHMMSS.json` with:
- Timestamp of each operation
- Success/error status
- Details of what was uploaded
- Error messages if any

---

## Common Scenarios

### Scenario 1: Generate 20 Courses with 50 Students Each

```bash
# Generate dataset
python synthetic_data_as_json.py --num-courses 20 --students-per-course 50 --output-dir ./large_dataset

# Validate
python validate_dataset.py --json-dir ./large_dataset

# Upload
python upload_data_enhanced.py --json-dir ./large_dataset --token YOUR_TOKEN
```

**Expected Results:**
- 1000 students + 20 teachers = 1020 users
- 20 courses
- 1000 enrollments
- 80 CLOs (4 per course)
- 40 assignments (2 per course)
- 2000 assignment grades
- 4000 CLO grades

### Scenario 2: Generate Multiple Datasets with Different Seeds

```bash
# Dataset 1 (seed 42)
python synthetic_data_as_json.py --num-courses 15 --students-per-course 40 --seed 42 --output-dir ./dataset_v1

# Dataset 2 (seed 123)
python synthetic_data_as_json.py --num-courses 15 --students-per-course 40 --seed 123 --output-dir ./dataset_v2

# Dataset 3 (seed 456)
python synthetic_data_as_json.py --num-courses 15 --students-per-course 40 --seed 456 --output-dir ./dataset_v3

# Validate all
python validate_dataset.py --json-dir ./dataset_v1
python validate_dataset.py --json-dir ./dataset_v2
python validate_dataset.py --json-dir ./dataset_v3
```

### Scenario 3: Use Existing CSV File

```bash
# Generate with your own CSV
python synthetic_data_as_json.py --csv-path ./my_data.csv --output-dir ./custom_dataset

# Validate
python validate_dataset.py --json-dir ./custom_dataset

# Upload
python upload_data_enhanced.py --json-dir ./custom_dataset --token YOUR_TOKEN
```

---

## Performance Metrics

### Generation Time
- 15 courses × 40 students: ~30 seconds
- 20 courses × 50 students: ~45 seconds
- 10 courses × 30 students: ~20 seconds

### Upload Time (with batching)
- 615 users: ~10 seconds
- 15 courses: ~5 seconds
- 615 enrollments: ~8 seconds
- 15 frameworks: ~15 seconds
- 60 CLOs: ~30 seconds
- **Total: ~70 seconds**

### File Sizes
- 15 courses × 40 students: ~2-3 MB total
- 20 courses × 50 students: ~3-4 MB total

---

## Troubleshooting

### Issue: "No CSV provided, generating synthetic data..."

**Solution:** This is normal. The script automatically generates synthetic data if no CSV is provided.

### Issue: "Duplicate usernames found"

**Solution:** This shouldn't happen with the expanded name pools. If it does, use a different seed:
```bash
python synthetic_data_as_json.py --seed 999
```

### Issue: Upload fails with "Invalid token"

**Solution:** 
1. Verify your Moodle token is correct
2. Check that web services are enabled in Moodle
3. Ensure the token has appropriate permissions

### Issue: "Connection refused" when uploading

**Solution:**
1. Verify Moodle URL is correct
2. Check that Moodle instance is running
3. Verify network connectivity

### Issue: Validation fails with grade errors

**Solution:** This shouldn't happen with the enhanced generator. If it does, regenerate with a different seed.

---

## File Structure

```
project_root/
├── synthetic_data_as_json.py      # Main generator (ENHANCED)
├── upload_data_enhanced.py        # Optimized uploader (NEW)
├── validate_dataset.py            # Dataset validator (NEW)
├── manager.py                     # Moodle API client (UPDATED with batch methods)
├── json_data/                     # Generated JSON files
│   ├── users.json
│   ├── courses.json
│   ├── enrollments.json
│   ├── clo_frameworks.json
│   ├── clos.json
│   ├── clo_assignments.json
│   ├── assignments.json
│   ├── grades.json
│   ├── clo_grades.json
│   ├── moodle_like_export.json
│   └── synthetic_data.csv         # Generated CSV
└── logs/                          # Upload logs
    └── upload_session_*.json
```

---

## Key Improvements Over Original

| Feature | Original | Enhanced |
|---------|----------|----------|
| CSV Required | Yes | No (generates synthetic) |
| Name Pools | 20+20 (400 combos) | 50+50 (2500+ combos) |
| Parameterization | Hard-coded | CLI arguments |
| Batch Upload | Sequential | Batched (100/20/500) |
| Validation | None | Comprehensive |
| Progress Reporting | Minimal | Detailed |
| Error Handling | Basic | Robust with logging |
| Scalability | 4 courses | 10-20+ courses |
| Students/Course | 5-10 | 30-50+ |

---

## Next Steps

After uploading your dataset:

1. **Verify in Moodle**: Log in and check courses, users, enrollments
2. **Test CLO Extraction**: Upload a syllabus PDF to test CLO extraction
3. **Test CLO Mapping**: Upload course materials to test activity-to-CLO mapping
4. **Generate Engagement Data**: Use engagement event endpoints to seed test data
5. **Test Dashboard**: View faculty dashboard with engagement metrics

---

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review upload logs in `logs/` directory
3. Verify dataset with `validate_dataset.py`
4. Check Moodle web service logs

---

**Last Updated:** 2026-02-12
**Version:** 2.0 (Enhanced)
