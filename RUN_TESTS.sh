#!/bin/bash

# Educational Dataset Generation - Test Runner
# This script runs all tests to verify the dataset generation system

set -e  # Exit on error

echo "========================================================================"
echo "EDUCATIONAL DATASET GENERATION - TEST RUNNER"
echo "========================================================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test counter
TESTS_PASSED=0
TESTS_FAILED=0

# Function to run a test
run_test() {
    local test_name=$1
    local test_cmd=$2
    
    echo -e "${YELLOW}[TEST]${NC} $test_name"
    
    if eval "$test_cmd" > /dev/null 2>&1; then
        echo -e "${GREEN}✓ PASSED${NC}: $test_name"
        ((TESTS_PASSED++))
    else
        echo -e "${RED}✗ FAILED${NC}: $test_name"
        ((TESTS_FAILED++))
    fi
    echo ""
}

# ========================================================================
# TEST 1: Check Python and dependencies
# ========================================================================
echo "========================================================================"
echo "TEST 1: Checking Python and Dependencies"
echo "========================================================================"
echo ""

run_test "Python 3 installed" "python3 --version"
run_test "Faker library installed" "python3 -c 'import faker; print(faker.__version__)'"

# ========================================================================
# TEST 2: Generate default dataset
# ========================================================================
echo "========================================================================"
echo "TEST 2: Generating Default Dataset"
echo "========================================================================"
echo ""

run_test "Generate dataset" "python3 synthetic_data_as_json.py --num-courses 5 --students 100 --output-dir test_output"

# ========================================================================
# TEST 3: Verify generated files
# ========================================================================
echo "========================================================================"
echo "TEST 3: Verifying Generated Files"
echo "========================================================================"
echo ""

run_test "students.json exists" "test -f test_output/students.json"
run_test "courses.json exists" "test -f test_output/courses.json"
run_test "clo_frameworks.json exists" "test -f test_output/clo_frameworks.json"
run_test "assignments.json exists" "test -f test_output/assignments.json"
run_test "clo_assignments.json exists" "test -f test_output/clo_assignments.json"
run_test "enrollments.json exists" "test -f test_output/enrollments.json"
run_test "student_attempts.json exists" "test -f test_output/student_attempts.json"
run_test "engagement_events.json exists" "test -f test_output/engagement_events.json"

# ========================================================================
# TEST 4: Validate JSON structure
# ========================================================================
echo "========================================================================"
echo "TEST 4: Validating JSON Structure"
echo "========================================================================"
echo ""

run_test "students.json is valid JSON" "python3 -c 'import json; json.load(open(\"test_output/students.json\"))'"
run_test "courses.json is valid JSON" "python3 -c 'import json; json.load(open(\"test_output/courses.json\"))'"
run_test "clo_frameworks.json is valid JSON" "python3 -c 'import json; json.load(open(\"test_output/clo_frameworks.json\"))'"
run_test "assignments.json is valid JSON" "python3 -c 'import json; json.load(open(\"test_output/assignments.json\"))'"
run_test "clo_assignments.json is valid JSON" "python3 -c 'import json; json.load(open(\"test_output/clo_assignments.json\"))'"
run_test "enrollments.json is valid JSON" "python3 -c 'import json; json.load(open(\"test_output/enrollments.json\"))'"
run_test "student_attempts.json is valid JSON" "python3 -c 'import json; json.load(open(\"test_output/student_attempts.json\"))'"
run_test "engagement_events.json is valid JSON" "python3 -c 'import json; json.load(open(\"test_output/engagement_events.json\"))'"

# ========================================================================
# TEST 5: Validate data integrity
# ========================================================================
echo "========================================================================"
echo "TEST 5: Validating Data Integrity"
echo "========================================================================"
echo ""

run_test "Run full validation" "python3 validate_dataset.py test_output"

# ========================================================================
# TEST 6: Test custom configurations
# ========================================================================
echo "========================================================================"
echo "TEST 6: Testing Custom Configurations"
echo "========================================================================"
echo ""

run_test "Generate with custom seed" "python3 synthetic_data_as_json.py --num-courses 3 --students 50 --seed 999 --output-dir test_seed999"
run_test "Validate custom seed dataset" "python3 validate_dataset.py test_seed999"

# ========================================================================
# TEST 7: Test reproducibility
# ========================================================================
echo "========================================================================"
echo "TEST 7: Testing Reproducibility"
echo "========================================================================"
echo ""

run_test "Generate dataset 1 with seed 123" "python3 synthetic_data_as_json.py --num-courses 3 --students 50 --seed 123 --output-dir test_repro1"
run_test "Generate dataset 2 with seed 123" "python3 synthetic_data_as_json.py --num-courses 3 --students 50 --seed 123 --output-dir test_repro2"
run_test "Datasets are identical" "diff test_repro1/students.json test_repro2/students.json"

# ========================================================================
# TEST 8: Data statistics
# ========================================================================
echo "========================================================================"
echo "TEST 8: Verifying Data Statistics"
echo "========================================================================"
echo ""

# Count records
STUDENT_COUNT=$(python3 -c "import json; print(len(json.load(open('test_output/students.json'))))")
COURSE_COUNT=$(python3 -c "import json; print(len(json.load(open('test_output/courses.json'))))")
ENROLLMENT_COUNT=$(python3 -c "import json; print(len(json.load(open('test_output/enrollments.json'))))")
ATTEMPT_COUNT=$(python3 -c "import json; print(len(json.load(open('test_output/student_attempts.json'))))")
EVENT_COUNT=$(python3 -c "import json; print(len(json.load(open('test_output/engagement_events.json'))))")

echo "Generated Statistics:"
echo "  Students: $STUDENT_COUNT"
echo "  Courses: $COURSE_COUNT"
echo "  Enrollments: $ENROLLMENT_COUNT"
echo "  Attempts: $ATTEMPT_COUNT"
echo "  Events: $EVENT_COUNT"
echo ""

# Verify counts
if [ "$STUDENT_COUNT" -eq 100 ]; then
    echo -e "${GREEN}✓ PASSED${NC}: Student count correct (100)"
    ((TESTS_PASSED++))
else
    echo -e "${RED}✗ FAILED${NC}: Student count incorrect (expected 100, got $STUDENT_COUNT)"
    ((TESTS_FAILED++))
fi

if [ "$COURSE_COUNT" -eq 5 ]; then
    echo -e "${GREEN}✓ PASSED${NC}: Course count correct (5)"
    ((TESTS_PASSED++))
else
    echo -e "${RED}✗ FAILED${NC}: Course count incorrect (expected 5, got $COURSE_COUNT)"
    ((TESTS_FAILED++))
fi

if [ "$ENROLLMENT_COUNT" -gt 0 ]; then
    echo -e "${GREEN}✓ PASSED${NC}: Enrollments generated ($ENROLLMENT_COUNT)"
    ((TESTS_PASSED++))
else
    echo -e "${RED}✗ FAILED${NC}: No enrollments generated"
    ((TESTS_FAILED++))
fi

if [ "$ATTEMPT_COUNT" -gt 0 ]; then
    echo -e "${GREEN}✓ PASSED${NC}: Attempts generated ($ATTEMPT_COUNT)"
    ((TESTS_PASSED++))
else
    echo -e "${RED}✗ FAILED${NC}: No attempts generated"
    ((TESTS_FAILED++))
fi

if [ "$EVENT_COUNT" -gt 0 ]; then
    echo -e "${GREEN}✓ PASSED${NC}: Events generated ($EVENT_COUNT)"
    ((TESTS_PASSED++))
else
    echo -e "${RED}✗ FAILED${NC}: No events generated"
    ((TESTS_FAILED++))
fi

echo ""

# ========================================================================
# CLEANUP
# ========================================================================
echo "========================================================================"
echo "Cleaning up test directories..."
echo "========================================================================"
echo ""

rm -rf test_output test_seed999 test_repro1 test_repro2
echo "✓ Cleanup complete"
echo ""

# ========================================================================
# SUMMARY
# ========================================================================
echo "========================================================================"
echo "TEST SUMMARY"
echo "========================================================================"
echo ""
echo -e "Tests Passed: ${GREEN}$TESTS_PASSED${NC}"
echo -e "Tests Failed: ${RED}$TESTS_FAILED${NC}"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}ALL TESTS PASSED ✓${NC}"
    echo ""
    exit 0
else
    echo -e "${RED}SOME TESTS FAILED ✗${NC}"
    echo ""
    exit 1
fi
