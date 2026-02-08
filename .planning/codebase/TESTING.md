# Testing Patterns

**Analysis Date:** 2026-02-08

## Test Framework

**Runner:** Not detected
- No pytest.ini, setup.cfg, or tox.ini configuration
- No unittest discovery configuration
- No test runner currently configured in project

**Assertion Library:** Not detected
- No pytest or unittest imports found in codebase
- No assertion framework installed or configured

**Test Status:** **NO TESTS FOUND**
- Directory scan found zero `.test.py` or `.spec.py` files
- No `tests/` directory exists
- No `test_` prefixed modules detected
- Production code only, no test coverage

**Run Commands:**
```bash
# No testing framework configured
# Recommended (if using pytest):
pytest                 # Run all tests
pytest -v              # Verbose output
pytest --cov          # Coverage report
pytest -k "<pattern>" # Run specific tests
```

## Test File Organization

**Current Status:** **CRITICAL GAP - NO TESTS**

**Recommended Location:**
- Co-located with source code or separate `tests/` directory
- Pattern: `test_<module_name>.py` or `<module_name>_test.py`

**If implemented, structure would be:**
```
/Users/arnavarun/PycharmProjects/SIU-Funded/
├── app.py
├── tests/
│   ├── __init__.py
│   ├── test_app.py
│   ├── test_clo_extractor.py
│   ├── test_clo_mapper.py
│   ├── test_manager.py
│   └── test_users_mgmt.py
├── clo_extractor.py
├── clo_mapper.py
└── ...
```

## Test Structure

**Current Code:** No test files exist

**Manual Testing Observed:**
The codebase uses `if __name__ == "__main__":` blocks in several modules for manual testing:

**Example from `clo_mgmt.py` (lines 221-254):**
```python
if __name__ == "__main__":
    load_dotenv()
    MOODLE_URL = "http://localhost"
    TOKEN = os.getenv('TestUploadData')
    FRAMEWORK_ID = 1
    COURSE_ID = 8

    manager = MoodleCompetencyManager(MOODLE_URL, TOKEN)

    # Cleanup
    competency_ids = [7, 8, 9, 10, 11, 12]
    print("\nCleaning up competencies...")
    manager.cleanup_competencies(competency_ids)
```

**Example from `users_mgmt.py` (lines 87-127):**
```python
if __name__ == "__main__":
    load_dotenv()
    token = os.getenv("TestUploadData")
    print(token)
    moodle = MoodleUserManager(
        moodle_url='http://localhost/',
        token=token
    )

    deleted_users = moodle.delete_users([846])
    print("Deleted users: ", deleted_users)

    users = moodle.get_users(criteria=[{'key': 'id', 'value': 846}])
    print("Found users:", users)
```

**Issues with Manual Testing:**
- Hardcoded test data and credentials in source code
- Tests require running script directly (not isolated)
- No assertions or result verification
- Cannot be automated in CI/CD pipeline
- Creates operational risk with hardcoded IDs

## Mocking

**Framework:** Not configured
- No mock library imports detected (`unittest.mock`, `pytest-mock`, `responses`)
- No fixtures defined in codebase

**Current Pattern:** No mocking used

**If Mocking Were Implemented:**
- External API calls (Moodle) should be mocked
- File system operations should be mocked
- Pre-loaded NLP models should be injected/mocked

**Example of what needs mocking (from `app.py`):**
```python
# These require real Moodle instance currently:
course = Course.query.get(course_id)
db.session.add(course)

# These require real NLP models:
extracted_data = clo_extractor(pdf_path=temp_pdf_path, nlp=NLP_SPACY, classifier=CLASSIFIER_PIPELINE)

# This uses real file system:
with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_pdf:
    pdf_file.save(temp_pdf.name)
```

**What Should Be Mocked:**
- Moodle API calls (requests.post to external service)
- Database queries (SQLAlchemy models)
- NLP models (spacy, transformers)
- File system operations (tempfile creation, PDF reads)

**What Should NOT Be Mocked:**
- Business logic for mapping/extraction
- Data transformation logic
- Database models themselves (in integration tests)

## Fixtures and Factories

**Test Data:** Not implemented

**Current Data Patterns Observed:**
- Hardcoded in `__main__` blocks
- No factory patterns for test data generation
- No fixtures for reusable test setup

**Example data structures (from `manager.py`):**
```python
users = [
    {
        'username': 'student1',
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john@example.com',
        'password': 'Password123!'
    }
]

courses = [
    {
        'fullname': 'Introduction to Computer Science',
        'shortname': 'CS101',
        'categoryid': 1,
        'summary': 'Basic CS course'
    }
]
```

**Recommended Location for Fixtures:**
- `tests/conftest.py` for shared fixtures
- `tests/fixtures.py` or `tests/factories.py` for factories

## Coverage

**Requirements:** None enforced
- No coverage thresholds set
- No coverage configuration file exists
- 0% coverage (no tests)

**View Coverage (if implemented):**
```bash
pytest --cov=. --cov-report=html    # Generate HTML report
pytest --cov=. --cov-report=term    # Terminal summary
coverage report                       # View coverage after pytest
```

## Test Types

**Unit Tests:** Not implemented
- Scope: Individual functions and methods
- Should test in isolation with mocks
- Examples to write:
  - `test_extract_clos_from_doc()` in `tests/test_clo_extractor.py`
  - `test_identify_blooms_levels()` in `tests/test_clo_extractor.py`
  - `test_create_competency()` in `tests/test_clo_mgmt.py`
  - `test_get_or_create_course()` in `tests/test_app.py`

**Integration Tests:** Not implemented
- Scope: Multiple components together (with mocked external APIs)
- Should test database operations with SQLAlchemy
- Should test API endpoints with Flask test client
- Examples to write:
  - Test CLOExtractorResource.post() with mocked PDF/models
  - Test CLOMapperResource.post() with test database
  - Test MoodleUserManager with mocked API responses

**E2E Tests:** Not implemented
- Framework: Not used
- Current system requires manual testing against real Moodle instance
- Could be implemented with fixtures for test environment setup

## Common Patterns

**Async Testing:** Not applicable (no async code in codebase)

**Database Testing:**
Not implemented, but would require:
```python
# Recommended pattern using Flask testing
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

@pytest.fixture
def app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    db.init_app(app)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_create_course(client, app):
    with app.app_context():
        response = client.post('/api/courses', json={'name': 'Test Course'})
        assert response.status_code == 201
```

**Error Testing:**
Current implementation uses try-except with print statements.

From `clo_mapper.py` (lines 49-70):
```python
try:
    result = classifier(item, clos, multi_label=True)
    # ... processing ...
except Exception as e:
    print(f"Could not map item: '{item}'. Error: {e}")
    continue
```

**Recommended test pattern:**
```python
def test_map_items_with_invalid_item():
    """Test that invalid items are skipped gracefully"""
    result = map_items_against_clos(
        clos=['Outcome 1'],
        items_to_map=['', None, 'valid item'],
        classifier=mock_classifier
    )
    assert len(result) == 1
    assert result[0]['item'] == 'valid item'

def test_map_items_with_api_error():
    """Test that API errors are caught and logged"""
    mock_classifier = Mock(side_effect=Exception("API Error"))
    result = map_items_against_clos(
        clos=['Outcome 1'],
        items_to_map=['test item'],
        classifier=mock_classifier
    )
    assert result == []  # Should return empty on error
```

## Critical Testing Gaps

**SEVERE GAPS IDENTIFIED:**

| Area | Status | Impact | Priority |
|------|--------|--------|----------|
| Unit Tests | None | Cannot verify individual functions work | CRITICAL |
| Integration Tests | None | Cannot verify components work together | CRITICAL |
| Database Tests | None | Cannot test SQLAlchemy models, migrations | CRITICAL |
| API Tests | None | Cannot verify Flask endpoints work | HIGH |
| Error Handling Tests | None | Cannot verify error recovery | HIGH |
| Manual Testing Code | In source | Hardcoded credentials, test data in production | CRITICAL |
| Test Framework | None | No automated testing possible | CRITICAL |

---

*Testing analysis: 2026-02-08*
