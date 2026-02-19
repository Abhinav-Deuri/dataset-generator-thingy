# Quick Start Guide

## 3-Step Setup

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Generate Dataset
```bash
python generate_and_convert.py --num-courses 15 --students 600
```

### Step 3: Check Results
```bash
ls -lh csv_data/
head -5 csv_data/master_dataset.csv
```

## Common Commands

### Generate with defaults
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

### Test the pipeline
```bash
python test_generation.py
```

## Output Files

**JSON Files:** `json_data/` (8 files)
**CSV Files:** `csv_data/` (9 files)

**Most Important:** `csv_data/master_dataset.csv` - Use this for analysis!

## Next Steps

1. Open `csv_data/master_dataset.csv` in Excel
2. Create pivot tables and charts
3. Import to your database
4. Upload to Moodle

## Troubleshooting

**Error: "No module named 'faker'"**
```bash
pip install faker
```

**CSV files are empty**
```bash
ls -lh json_data/
```

**Want to regenerate**
```bash
rm -rf json_data csv_data
python generate_and_convert.py
```

See [DATASET_GENERATION_README.md](DATASET_GENERATION_README.md) for detailed documentation.
