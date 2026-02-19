"""
Test Script: Verify Dataset Generation & CSV Conversion
Tests the complete pipeline with a small dataset.

Usage:
    python test_generation.py
"""

import subprocess
import sys
import json
import csv
from pathlib import Path
import shutil


def print_header(text: str):
    """Print formatted header"""
    print(f"\n{'='*70}")
    print(f"  {text}")
    print(f"{'='*70}\n")


def run_test(name: str, cmd: list) -> bool:
    """Run a test command"""
    print(f"▶ {name}...", end=" ", flush=True)
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print("✓")
        return True
    except subprocess.CalledProcessError as e:
        print("✗")
        print(f"  Error: {e.stderr}")
        return False
    except FileNotFoundError:
        print("✗")
        print(f"  Error: Command not found")
        return False


def check_file_exists(filepath: str) -> bool:
    """Check if file exists"""
    exists = Path(filepath).exists()
    status = "✓" if exists else "✗"
    print(f"  {status} {filepath}")
    return exists


def count_csv_records(filepath: str) -> int:
    """Count records in CSV file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            return sum(1 for _ in reader) - 1  # Subtract header
    except:
        return 0


def count_json_records(filepath: str) -> int:
    """Count records in JSON file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if isinstance(data, list):
                return len(data)
            return 0
    except:
        return 0


def main():
    print_header("DATASET GENERATION TEST")
    
    # Configuration
    test_json_dir = "./test_json"
    test_csv_dir = "./test_csv"
    num_courses = 3
    num_students = 50
    
    print(f"Configuration:")
    print(f"  Courses:     {num_courses}")
    print(f"  Students:    {num_students}")
    print(f"  JSON dir:    {test_json_dir}")
    print(f"  CSV dir:     {test_csv_dir}")
    
    # Clean up old test data
    print_header("CLEANUP")
    for dir_path in [test_json_dir, test_csv_dir]:
        if Path(dir_path).exists():
            print(f"▶ Removing {dir_path}...", end=" ", flush=True)
            shutil.rmtree(dir_path)
            print("✓")
    
    # Test 1: Generate JSON
    print_header("TEST 1: JSON GENERATION")
    json_cmd = [
        sys.executable,
        "synthetic_data_as_json.py",
        "--num-courses", str(num_courses),
        "--students", str(num_students),
        "--seed", "42",
        "--output-dir", test_json_dir
    ]
    
    if not run_test("Generating JSON dataset", json_cmd):
        print("\n❌ JSON generation failed!")
        return 1
    
    # Test 2: Verify JSON files exist
    print_header("TEST 2: VERIFY JSON FILES")
    json_files = [
        "students.json",
        "courses.json",
        "enrollments.json",
        "clo_frameworks.json",
        "assignments.json",
        "clo_assignments.json",
        "student_attempts.json",
        "engagement_events.json"
    ]
    
    all_json_exist = True
    for filename in json_files:
        filepath = f"{test_json_dir}/{filename}"
        if not check_file_exists(filepath):
            all_json_exist = False
    
    if not all_json_exist:
        print("\n❌ Some JSON files are missing!")
        return 1
    
    # Test 3: Count JSON records
    print_header("TEST 3: JSON RECORD COUNTS")
    json_counts = {}
    for filename in json_files:
        filepath = f"{test_json_dir}/{filename}"
        count = count_json_records(filepath)
        json_counts[filename] = count
        print(f"  {filename:30s}: {count:6d} records")
    
    # Test 4: Convert to CSV
    print_header("TEST 4: CSV CONVERSION")
    csv_cmd = [
        sys.executable,
        "json_to_csv_converter.py",
        "--input-dir", test_json_dir,
        "--output-dir", test_csv_dir
    ]
    
    if not run_test("Converting JSON to CSV", csv_cmd):
        print("\n❌ CSV conversion failed!")
        return 1
    
    # Test 5: Verify CSV files exist
    print_header("TEST 5: VERIFY CSV FILES")
    csv_files = [
        "students.csv",
        "courses.csv",
        "enrollments.csv",
        "clo_frameworks.csv",
        "assignments.csv",
        "clo_assignments.csv",
        "student_attempts.csv",
        "engagement_events.csv",
        "master_dataset.csv"
    ]
    
    all_csv_exist = True
    for filename in csv_files:
        filepath = f"{test_csv_dir}/{filename}"
        if not check_file_exists(filepath):
            all_csv_exist = False
    
    if not all_csv_exist:
        print("\n❌ Some CSV files are missing!")
        return 1
    
    # Test 6: Count CSV records
    print_header("TEST 6: CSV RECORD COUNTS")
    csv_counts = {}
    for filename in csv_files:
        filepath = f"{test_csv_dir}/{filename}"
        count = count_csv_records(filepath)
        csv_counts[filename] = count
        print(f"  {filename:30s}: {count:6d} records")
    
    # Test 7: Validate data consistency
    print_header("TEST 7: DATA CONSISTENCY CHECKS")
    
    checks_passed = 0
    checks_total = 0
    
    # Check 1: Students count
    checks_total += 1
    if json_counts.get("students.json", 0) == num_students:
        print(f"  ✓ Student count matches ({num_students})")
        checks_passed += 1
    else:
        print(f"  ✗ Student count mismatch (expected {num_students}, got {json_counts.get('students.json', 0)})")
    
    # Check 2: Courses count
    checks_total += 1
    if json_counts.get("courses.json", 0) == num_courses:
        print(f"  ✓ Course count matches ({num_courses})")
        checks_passed += 1
    else:
        print(f"  ✗ Course count mismatch (expected {num_courses}, got {json_counts.get('courses.json', 0)})")
    
    # Check 3: Enrollments exist
    checks_total += 1
    if json_counts.get("enrollments.json", 0) > 0:
        print(f"  ✓ Enrollments exist ({json_counts.get('enrollments.json', 0)} records)")
        checks_passed += 1
    else:
        print(f"  ✗ No enrollments found")
    
    # Check 4: CLO frameworks exist
    checks_total += 1
    if json_counts.get("clo_frameworks.json", 0) == num_courses:
        print(f"  ✓ CLO frameworks match courses ({num_courses})")
        checks_passed += 1
    else:
        print(f"  ✗ CLO framework count mismatch")
    
    # Check 5: Assignments exist
    checks_total += 1
    if json_counts.get("assignments.json", 0) > 0:
        print(f"  ✓ Assignments exist ({json_counts.get('assignments.json', 0)} records)")
        checks_passed += 1
    else:
        print(f"  ✗ No assignments found")
    
    # Check 6: Student attempts exist
    checks_total += 1
    if json_counts.get("student_attempts.json", 0) > 0:
        print(f"  ✓ Student attempts exist ({json_counts.get('student_attempts.json', 0)} records)")
        checks_passed += 1
    else:
        print(f"  ✗ No student attempts found")
    
    # Check 7: Engagement events exist
    checks_total += 1
    if json_counts.get("engagement_events.json", 0) > 0:
        print(f"  ✓ Engagement events exist ({json_counts.get('engagement_events.json', 0)} records)")
        checks_passed += 1
    else:
        print(f"  ✗ No engagement events found")
    
    # Check 8: Master dataset has correct count
    checks_total += 1
    master_count = csv_counts.get("master_dataset.csv", 0)
    if master_count > 0:
        print(f"  ✓ Master dataset created ({master_count} records)")
        checks_passed += 1
    else:
        print(f"  ✗ Master dataset is empty")
    
    # Summary
    print_header("TEST SUMMARY")
    print(f"Consistency checks: {checks_passed}/{checks_total} passed")
    
    if checks_passed == checks_total:
        print("\n✓ ALL TESTS PASSED!")
        print(f"\nGenerated data:")
        print(f"  JSON files: {test_json_dir}/")
        print(f"  CSV files:  {test_csv_dir}/")
        print(f"\nNext steps:")
        print(f"  1. Review CSV files: ls -lh {test_csv_dir}/")
        print(f"  2. Analyze data: head -5 {test_csv_dir}/master_dataset.csv")
        print(f"  3. Generate full dataset: python generate_and_convert.py --num-courses 15 --students 600")
        return 0
    else:
        print("\n❌ SOME TESTS FAILED!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
