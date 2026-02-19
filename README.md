# Educational Dataset Generator

Generate realistic educational datasets with students, courses, CLOs, quizzes, and engagement data. Convert to CSV format for analysis and import.

## Features

✓ **Complete Dataset Generation** - 600 students, 15 courses, 1000+ questions  
✓ **Realistic Data** - Uses Faker library for authentic names and emails  
✓ **JSON & CSV Output** - 8 JSON files + 9 CSV files including master dataset  
✓ **Reproducible** - Same seed = same data every time  
✓ **Fast** - 15 courses + 600 students in ~13 seconds  
✓ **Well-Documented** - Comprehensive guides and examples  

## Quick Start

### 1. Install Dependencies
```bash
pip install faker pandas
```

### 2. Generate Dataset
```bash
python generate_and_convert.py --num-courses 15 --students 600
```

### 3. Check Results
```bash
ls -lh csv_data/
head -5 csv_data/master_dataset.csv
```

## Usage Examples

### Generate with defaults (15 courses, 600 students)
```bash
python generate_and_convert.py
```

### Generate 20 courses with 1000 students
```bash
python generate_and_convert.py --num-courses 20 --students 1000
```

### Generate with reproducible seed
```bash
python generate_and_convert.py --num-courses 15 --students 600 --seed 42
```

### Test with small dataset
```bash
python test_generation.py
```

## Output Files

### JSON Files (8 files in `json_data/`)
- `students.json` - Student records
- `courses.json` - Course information
- `enrollments.json` - Student-course enrollments
- `clo_frameworks.json` - Learning outcomes
- `assignments.json` - Quizzes and questions
- `clo_assignments.json` - Question-to-CLO mappings
- `student_attempts.json` - Quiz attempt records
- `engagement_events.json` - Engagement tracking

### CSV Files (9 files in `csv_data/`)
- `students.csv` - Student demographics
- `courses.csv` - Course information
- `enrollments.csv` - Enrollments
- `clo_frameworks.csv` - Learning outcomes
- `assignments.csv` - Quizzes and questions
- `clo_assignments.csv` - Question-to-CLO mappings
- `student_attempts.csv` - Quiz attempts
- `engagement_events.csv` - Engagement events
- **`master_dataset.csv`** ⭐ - Aggregated student performance (use this for analysis!)

## Scripts

| Script | Purpose |
|--------|---------|
| `generate_and_convert.py` | One-command generator (recommended) |
| `synthetic_data_as_json.py` | Generate JSON dataset |
| `json_to_csv_converter.py` | Convert JSON to CSV |
| `test_generation.py` | Test the pipeline |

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

## Performance

| Courses | Students | Time |
|---------|----------|------|
| 5       | 100      | 3 sec |
| 10      | 300      | 7 sec |
| 15      | 600      | 13 sec |
| 20      | 1000     | 20 sec |

## Documentation

- **[QUICK_START_GUIDE.md](docs/QUICK_START_GUIDE.md)** - Quick reference
- **[DATASET_GENERATION_README.md](docs/DATASET_GENERATION_README.md)** - Complete guide
- **[FAKER_USAGE_GUIDE.md](docs/FAKER_USAGE_GUIDE.md)** - Faker library usage
- **[FAKER_CONCEPT_EXPLAINED.md](docs/FAKER_CONCEPT_EXPLAINED.md)** - How Faker works

## Installation

### From Source
```bash
git clone https://github.com/yourusername/educational-dataset-generator.git
cd educational-dataset-generator
pip install -r requirements.txt
```

## Requirements

- Python 3.7+
- faker
- pandas

## Usage

### Basic Usage
```bash
python generate_and_convert.py --num-courses 15 --students 600
```

### Advanced Usage
```bash
python generate_and_convert.py \
  --num-courses 20 \
  --students 1000 \
  --seed 12345 \
  --json-dir ./my_json \
  --csv-dir ./my_csv
```

### Parameters
- `--num-courses` - Number of courses (default: 15)
- `--students` - Number of students (default: 600)
- `--seed` - Random seed for reproducibility (default: 42)
- `--json-dir` - JSON output directory (default: json_data)
- `--csv-dir` - CSV output directory (default: csv_data)
- `--skip-csv` - Skip CSV conversion (only generate JSON)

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

## Next Steps

1. **Analyze in Excel** - Open `csv_data/master_dataset.csv`
2. **Import to Database** - Use CSV import tools
3. **Upload to Moodle** - Use JSON files with Moodle API
4. **Analyze with Python** - Use pandas for statistical analysis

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

## License

MIT License - see LICENSE file for details

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

**Ready to generate your dataset?**

```bash
python generate_and_convert.py --num-courses 15 --students 600
```

Your CSV files will be in `./csv_data/` ready for analysis!
