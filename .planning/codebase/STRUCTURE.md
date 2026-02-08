# Codebase Structure

**Analysis Date:** 2026-02-08

## Directory Layout

```
SIU-Funded/
├── app.py                      # Flask REST API, database models, endpoints
├── clo_extractor.py            # CLO extraction functions from PDFs
├── clo_mapper.py               # Activity-to-CLO mapping functions
├── manager.py                  # Moodle manager classes (users, courses, activities, grades, CLOs)
├── clo_mgmt.py                 # Moodle competency/CLO management
├── course_mgmt.py              # Moodle course management
├── users_mgmt.py               # Moodle user management
├── get_course_users.py         # Script to retrieve course user data
├── upload_data.py              # Script for data upload operations
├── synthetic_data_as_json.py   # Test data generation
├── temp.py                     # Temporary/experimental code
├── temp2.py                    # Temporary/experimental code
├── tokens.txt                  # Moodle API tokens (contains secrets)
├── details.txt                 # Configuration or metadata
├── users.json                  # Sample user data
├── json_data/                  # JSON export/import data directory
├── logs/                       # Application logs
├── moodle_exports/             # Exported Moodle course data
└── .planning/                  # Planning documents (created by GSD)
    └── codebase/               # Codebase analysis documents
```

## Directory Purposes

**Root Directory:**
- Purpose: Main application files and entry points
- Contains: Flask app, core processing modules, Moodle integration classes
- Key files: `app.py` (main API), management classes (clo_mgmt, course_mgmt, users_mgmt)

**json_data/:**
- Purpose: Storage for JSON-formatted course and CLO data
- Contains: Exported course definitions, CLO structures, activity data
- Key files: Course/CLO JSON exports for backup/transfer

**logs/:**
- Purpose: Application logging and debug output
- Contains: Runtime logs, error traces, processing reports
- Generated: Yes
- Committed: No (typically .gitignored)

**moodle_exports/:**
- Purpose: Exported data from Moodle LMS
- Contains: Course backups, user lists, grade data
- Generated: Yes (from Moodle export)
- Committed: No

**.planning/codebase/:**
- Purpose: GSD-generated codebase analysis documents
- Contains: ARCHITECTURE.md, STRUCTURE.md, CONVENTIONS.md, TESTING.md, CONCERNS.md
- Generated: Yes (by `/gsd:map-codebase` command)
- Committed: Yes (for team reference)

## Key File Locations

**Entry Points:**
- `app.py`: Main Flask application (lines 281-284) - starts development server on port 8000
- `manager.py`: Moodle manager classes - used via script/CLI for synchronization
- `clo_mgmt.py`: Competency management - example usage at lines 221-254

**Configuration:**
- `tokens.txt`: Moodle API authentication tokens (file exists, contains secrets)
- `.env`: Environment variables (loaded by `load_dotenv()` in management modules)
- Moodle URL: Hardcoded as 'http://localhost' in manager classes; use environment variable for production

**Core Logic:**
- `clo_extractor.py`: CLO extraction (lines 40-62) - main `clo_extractor()` function
- `clo_mapper.py`: Activity mapping (lines 75-90) - main `clo_mapper()` function
- `app.py` (lines 126-229): API Resources - CLOResource, CLOExtractorResource, CLOMapperResource

**Testing:**
- `synthetic_data_as_json.py`: Generates test data in JSON format
- `temp.py`, `temp2.py`: Experimental/test code
- Manual testing via `/api/demo-extract` endpoint

**Supporting Scripts:**
- `get_course_users.py`: Retrieve enrolled users from Moodle course
- `upload_data.py`: Batch data upload operations to Moodle
- `users.json`: Sample user data for testing

## Naming Conventions

**Files:**
- Lowercase with underscores: `clo_extractor.py`, `users_mgmt.py` (Python style)
- Management modules: `*_mgmt.py` pattern (clo_mgmt, course_mgmt, users_mgmt)
- Script files: Purpose-driven names (get_course_users.py, upload_data.py, synthetic_data_as_json.py)
- Data files: JSON extension for structured data, TXT for simple text

**Directories:**
- Lowercase with descriptive names: `json_data/`, `moodle_exports/`, `logs/`
- Functional grouping: `json_data/` for data formats, `moodle_exports/` for LMS integration

**Functions:**
- Snake_case throughout: `clo_extractor()`, `extract_clos_from_doc()`, `identify_blooms_levels()`, `map_items_against_clos()`
- Verb-based naming: `extract_`, `identify_`, `map_`, `create_`, `get_`, `delete_`

**Classes:**
- PascalCase for manager classes: `MoodleUserManager`, `MoodleCourseManager`, `MoodleCompetencyManager`, `MoodleActivityManager`, `MoodleGradeManager`
- PascalCase for database models: `Course`, `CLO`, `Activity`
- PascalCase for Flask resources: `CLOResource`, `CLOExtractorResource`, `CLOMapperResource`

**Variables:**
- Snake_case for local variables: `pdf_file`, `extracted_data`, `clo_texts`, `mapped_content`
- UPPERCASE for constants: `NLP_SPACY`, `CLASSIFIER_PIPELINE`
- Prefixed with underscore for private methods: `_call_api()` (in manager classes)

**Database Columns:**
- Snake_case: `course_id`, `blooms_level`, `confidence_score`, `created_at`, `mapped_clos`

## Where to Add New Code

**New Feature - CLO Processing Enhancement:**
- Primary code: `clo_extractor.py` or `clo_mapper.py`
- API endpoint: Add new Resource class in `app.py` (after line 225)
- Register endpoint: Add `api.add_resource()` call (around line 227)
- Database changes: Extend models in `app.py` (lines 37-66)

**New Component - Moodle Integration:**
- Implementation: Create new manager class in appropriate file (`manager.py` for activity/grade extensions, or new file for new entity type)
- Pattern: Follow `MoodleUserManager` pattern (init with url/token, `_call_api()` helper, public methods for operations)
- Integration: Import and instantiate in scripts or expose via Flask route

**Utilities and Helpers:**
- Shared helper functions: Add to `app.py` (like `get_or_create_course()` at lines 107-124)
- Extraction helpers: Add to `clo_extractor.py` (like `extract_clos_from_doc()`)
- Mapping helpers: Add to `clo_mapper.py` (like `extract_matching_content_from_doc()`)
- General utilities: Consider creating `utils.py` for cross-cutting helpers

**New Database Models:**
- Location: `app.py` (after Activity model, line 66)
- Pattern: SQLAlchemy ORM with relationships and cascades
- Add to `db.create_all()` call (automatic via Flask-SQLAlchemy)

**Scripts and CLI Tools:**
- Location: Root directory, named descriptively (get_*.py, upload_*.py, cleanup_*.py)
- Pattern: Load environment variables, instantiate managers, execute operations
- Example: See `clo_mgmt.py` main block (lines 220-254)

## Special Directories

**json_data/:**
- Purpose: Store JSON exports of courses, CLOs, and activities
- Generated: Yes (via export operations in scripts)
- Committed: No (should be in .gitignore)
- Structure: Could contain subdirectories by course ID or type

**logs/:**
- Purpose: Runtime and error logs
- Generated: Yes (by Flask logging and print statements)
- Committed: No (should be in .gitignore)
- View logs: Check for Flask development server output and error traces

**.planning/codebase/:**
- Purpose: GSD analysis documents for architecture, conventions, testing, concerns
- Generated: Yes (by `/gsd:map-codebase` command)
- Committed: Yes (version controlled for team reference)
- Use case: Referenced by `/gsd:plan-phase` and `/gsd:execute-phase` for implementation guidance

**__pycache__/ and .idea/:**
- Purpose: Python bytecode cache and IDE project files
- Generated: Yes
- Committed: No (in .gitignore)

---

*Structure analysis: 2026-02-08*
