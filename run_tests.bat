@echo off
REM Educational Dataset Generation - Test Runner (Windows)
REM This script runs all tests to verify the dataset generation system

setlocal enabledelayedexpansion

echo ========================================================================
echo EDUCATIONAL DATASET GENERATION - TEST RUNNER (Windows)
echo ========================================================================
echo.

REM Test counter
set TESTS_PASSED=0
set TESTS_FAILED=0

REM ========================================================================
REM TEST 1: Check Python and dependencies
REM ========================================================================
echo ========================================================================
echo TEST 1: Checking Python and Dependencies
echo ========================================================================
echo.

echo [TEST] Python 3 installed
python --version >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASSED] Python 3 installed
    set /a TESTS_PASSED+=1
) else (
    echo [FAILED] Python 3 installed
    set /a TESTS_FAILED+=1
)

echo [TEST] Faker library installed
python -c "import faker; print(faker.__version__)" >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASSED] Faker library installed
    set /a TESTS_PASSED+=1
) else (
    echo [FAILED] Faker library installed
    set /a TESTS_FAILED+=1
)
echo.

REM ========================================================================
REM TEST 2: Generate default dataset
REM ========================================================================
echo ========================================================================
echo TEST 2: Generating Default Dataset
echo ========================================================================
echo.

echo [TEST] Generate dataset
python synthetic_data_as_json.py --num-courses 5 --students 100 --output-dir test_output >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASSED] Generate dataset
    set /a TESTS_PASSED+=1
) else (
    echo [FAILED] Generate dataset
    set /a TESTS_FAILED+=1
)
echo.

REM ========================================================================
REM TEST 3: Verify generated files
REM ========================================================================
echo ========================================================================
echo TEST 3: Verifying Generated Files
echo ========================================================================
echo.

for %%F in (students.json courses.json clo_frameworks.json assignments.json clo_assignments.json enrollments.json student_attempts.json engagement_events.json) do (
    if exist "test_output\%%F" (
        echo [PASSED] %%F exists
        set /a TESTS_PASSED+=1
    ) else (
        echo [FAILED] %%F exists
        set /a TESTS_FAILED+=1
    )
)
echo.

REM ========================================================================
REM TEST 4: Validate JSON structure
REM ========================================================================
echo ========================================================================
echo TEST 4: Validating JSON Structure
echo ========================================================================
echo.

for %%F in (students.json courses.json clo_frameworks.json assignments.json clo_assignments.json enrollments.json student_attempts.json engagement_events.json) do (
    python -c "import json; json.load(open('test_output\%%F'))" >nul 2>&1
    if !errorlevel! equ 0 (
        echo [PASSED] %%F is valid JSON
        set /a TESTS_PASSED+=1
    ) else (
        echo [FAILED] %%F is valid JSON
        set /a TESTS_FAILED+=1
    )
)
echo.

REM ========================================================================
REM TEST 5: Validate data integrity
REM ========================================================================
echo ========================================================================
echo TEST 5: Validating Data Integrity
echo ========================================================================
echo.

echo [TEST] Run full validation
python validate_dataset.py test_output >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASSED] Run full validation
    set /a TESTS_PASSED+=1
) else (
    echo [FAILED] Run full validation
    set /a TESTS_FAILED+=1
)
echo.

REM ========================================================================
REM TEST 6: Test custom configurations
REM ========================================================================
echo ========================================================================
echo TEST 6: Testing Custom Configurations
echo ========================================================================
echo.

echo [TEST] Generate with custom seed
python synthetic_data_as_json.py --num-courses 3 --students 50 --seed 999 --output-dir test_seed999 >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASSED] Generate with custom seed
    set /a TESTS_PASSED+=1
) else (
    echo [FAILED] Generate with custom seed
    set /a TESTS_FAILED+=1
)

echo [TEST] Validate custom seed dataset
python validate_dataset.py test_seed999 >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASSED] Validate custom seed dataset
    set /a TESTS_PASSED+=1
) else (
    echo [FAILED] Validate custom seed dataset
    set /a TESTS_FAILED+=1
)
echo.

REM ========================================================================
REM TEST 7: Test reproducibility
REM ========================================================================
echo ========================================================================
echo TEST 7: Testing Reproducibility
echo ========================================================================
echo.

echo [TEST] Generate dataset 1 with seed 123
python synthetic_data_as_json.py --num-courses 3 --students 50 --seed 123 --output-dir test_repro1 >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASSED] Generate dataset 1 with seed 123
    set /a TESTS_PASSED+=1
) else (
    echo [FAILED] Generate dataset 1 with seed 123
    set /a TESTS_FAILED+=1
)

echo [TEST] Generate dataset 2 with seed 123
python synthetic_data_as_json.py --num-courses 3 --students 50 --seed 123 --output-dir test_repro2 >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASSED] Generate dataset 2 with seed 123
    set /a TESTS_PASSED+=1
) else (
    echo [FAILED] Generate dataset 2 with seed 123
    set /a TESTS_FAILED+=1
)

echo [TEST] Datasets are identical
fc test_repro1\students.json test_repro2\students.json >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASSED] Datasets are identical
    set /a TESTS_PASSED+=1
) else (
    echo [FAILED] Datasets are identical
    set /a TESTS_FAILED+=1
)
echo.

REM ========================================================================
REM TEST 8: Data statistics
REM ========================================================================
echo ========================================================================
echo TEST 8: Verifying Data Statistics
echo ========================================================================
echo.

for /f %%i in ('python -c "import json; print(len(json.load(open('test_output/students.json'))))"') do set STUDENT_COUNT=%%i
for /f %%i in ('python -c "import json; print(len(json.load(open('test_output/courses.json'))))"') do set COURSE_COUNT=%%i
for /f %%i in ('python -c "import json; print(len(json.load(open('test_output/enrollments.json'))))"') do set ENROLLMENT_COUNT=%%i
for /f %%i in ('python -c "import json; print(len(json.load(open('test_output/student_attempts.json'))))"') do set ATTEMPT_COUNT=%%i
for /f %%i in ('python -c "import json; print(len(json.load(open('test_output/engagement_events.json'))))"') do set EVENT_COUNT=%%i

echo Generated Statistics:
echo   Students: %STUDENT_COUNT%
echo   Courses: %COURSE_COUNT%
echo   Enrollments: %ENROLLMENT_COUNT%
echo   Attempts: %ATTEMPT_COUNT%
echo   Events: %EVENT_COUNT%
echo.

if %STUDENT_COUNT% equ 100 (
    echo [PASSED] Student count correct (100)
    set /a TESTS_PASSED+=1
) else (
    echo [FAILED] Student count incorrect (expected 100, got %STUDENT_COUNT%)
    set /a TESTS_FAILED+=1
)

if %COURSE_COUNT% equ 5 (
    echo [PASSED] Course count correct (5)
    set /a TESTS_PASSED+=1
) else (
    echo [FAILED] Course count incorrect (expected 5, got %COURSE_COUNT%)
    set /a TESTS_FAILED+=1
)

if %ENROLLMENT_COUNT% gtr 0 (
    echo [PASSED] Enrollments generated (%ENROLLMENT_COUNT%)
    set /a TESTS_PASSED+=1
) else (
    echo [FAILED] No enrollments generated
    set /a TESTS_FAILED+=1
)

if %ATTEMPT_COUNT% gtr 0 (
    echo [PASSED] Attempts generated (%ATTEMPT_COUNT%)
    set /a TESTS_PASSED+=1
) else (
    echo [FAILED] No attempts generated
    set /a TESTS_FAILED+=1
)

if %EVENT_COUNT% gtr 0 (
    echo [PASSED] Events generated (%EVENT_COUNT%)
    set /a TESTS_PASSED+=1
) else (
    echo [FAILED] No events generated
    set /a TESTS_FAILED+=1
)

echo.

REM ========================================================================
REM CLEANUP
REM ========================================================================
echo ========================================================================
echo Cleaning up test directories...
echo ========================================================================
echo.

rmdir /s /q test_output >nul 2>&1
rmdir /s /q test_seed999 >nul 2>&1
rmdir /s /q test_repro1 >nul 2>&1
rmdir /s /q test_repro2 >nul 2>&1
echo [OK] Cleanup complete
echo.

REM ========================================================================
REM SUMMARY
REM ========================================================================
echo ========================================================================
echo TEST SUMMARY
echo ========================================================================
echo.
echo Tests Passed: %TESTS_PASSED%
echo Tests Failed: %TESTS_FAILED%
echo.

if %TESTS_FAILED% equ 0 (
    echo ALL TESTS PASSED
    exit /b 0
) else (
    echo SOME TESTS FAILED
    exit /b 1
)
