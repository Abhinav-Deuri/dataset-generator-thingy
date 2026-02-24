# Getting Started with CLOTool-PRISM Dataset Generator

## What is This?

This is a unified dataset generator for CLOTool-PRISM that creates realistic educational LMS data with students, courses, CLOs, assignments, grades, and engagement events.

## Quick Start (2 minutes)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Generate Dataset
```bash
python generate_complete_dataset.py
```

### Step 3: Check Output
```bash
ls -lh json_data/
```

You should see 11 files:
- 10 JSON files (users, courses, enrollments, CLOs, assignments, grades, engagement events, etc.)
- 1 CSV file (input_students.csv)

## What Gets Generated?

### Default Dataset (200 students, 5 courses, 2000 events)
- **200 users** with realistic Faker-generated names, emails, passwords
- **5 courses** with proper structure
- **~600 enrollments** linking users to courses
- **20 CLOs** (4 per course) for competency tracking
- **20 assignments** with CLO mappings
- **~2400 grades** for assignments and CLOs
- **2000 engagement events** (login, quiz_attempted, module_viewed, etc.)
- **598 rows** in CSV with 15 performance columns

### CSV Columns (for Excel analysis)
```
Student_ID, Course_ID, Attendance_Percentage, Assignment_Score, Quiz_Score,
Midterm_Score, Final_Exam_Score, Forum_Participation, Video_Engagement_Hours,
Content_Access_Count, Login_Frequency_Per_Week, CLO1_Score, CLO2_Score,
CLO3_Score, CLO4_Score
```

## Customization

### Generate More Data
```bash
# 500 students, 10 courses, 5000 events
python generate_complete_dataset.py --num-students 500 --num-courses 10 --num-events 5000

# 1000 students (large dataset)
python generate_complete_dataset.py --num-students 1000
```

## Next Steps

### 1. Analyze in Excel
```bash
# Open this file in Excel
json_data/input_students.csv
```

### 2. Upload to API
```bash
# Upload engagement events to CLOTool-PRISM
curl -X POST http://localhost:5000/api/engagement/batch \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d @json_data/engagement_events.json
```

### 3. View Dashboard
Open CLOTool-PRISM dashboard to see engagement metrics and student performance.

## Documentation

- **[UNIFIED_DATASET_GENERATOR_GUIDE.md](UNIFIED_DATASET_GENERATOR_GUIDE.md)** - Complete reference
- **[QUICK_START_UNIFIED_GENERATOR.md](QUICK_START_UNIFIED_GENERATOR.md)** - Quick reference
- **[README.md](README.md)** - Main documentation

## Troubleshooting

### Missing dependencies?
```bash
pip install pandas numpy faker
```

### Permission denied?
```bash
mkdir -p json_data
```

### Need help?
Check the documentation files or review the generated data in `json_data/`.

## File Structure

```
.
├── generate_complete_dataset.py    # Main generator (run this!)
├── app.py                          # CLOTool-PRISM Flask app
├── requirements.txt                # Python dependencies
├── README.md                       # Main documentation
├── UNIFIED_DATASET_GENERATOR_GUIDE.md
├── QUICK_START_UNIFIED_GENERATOR.md
└── json_data/                      # Generated files
    ├── users.json
    ├── courses.json
    ├── enrollments.json
    ├── clo_frameworks.json
    ├── clos.json
    ├── assignments.json
    ├── clo_assignments.json
    ├── grades.json
    ├── clo_grades.json
    ├── engagement_events.json
    └── input_students.csv
```

## Performance

| Students | Courses | Events | Time |
|----------|---------|--------|------|
| 200      | 5       | 2000   | 5-10 sec |
| 500      | 10      | 5000   | 15-20 sec |
| 1000     | 20      | 10000  | 30-45 sec |

## Key Features

✓ **Complete Dataset** - All components for CLOTool-PRISM  
✓ **Realistic Data** - Faker-generated names, emails, passwords  
✓ **Dual Output** - JSON for API, CSV for Excel  
✓ **API-Ready** - Matches app.py models exactly  
✓ **Data Integrity** - Unique constraints and proper relationships  
✓ **Fast** - Generates 200 students in ~5-10 seconds  

## Ready?

```bash
python generate_complete_dataset.py
```

Your dataset will be in `./json_data/` ready for analysis and API upload!
