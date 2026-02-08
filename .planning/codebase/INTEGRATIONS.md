# External Integrations

**Analysis Date:** 2026-02-08

## APIs & External Services

**Moodle Learning Management System:**
- Core LMS integration for course management, user management, and activity tracking
  - SDK/Client: requests library (HTTP client)
  - Auth: Web service token (stored in environment/tokens.txt)
  - Connection pattern: Custom Python manager classes in `manager.py`

## Moodle Integration Details

**User Management (`MoodleUserManager`):**
- Endpoint: `{moodle_url}/webservice/rest/server.php`
- Functions:
  - `core_user_create_users` - Create users
  - `core_user_get_users` - Retrieve users with criteria
  - `core_user_delete_users` - Delete users
- Auth: Token-based via `wstoken` parameter
- Used by: `users_mgmt.py`, `upload_data.py`, `get_course_users.py`

**Course Management (`MoodleCourseManager`):**
- Endpoint: `{moodle_url}/webservice/rest/server.php`
- Functions:
  - `core_course_create_courses` - Create courses
  - `core_course_get_courses` - Retrieve courses
  - `core_course_delete_courses` - Delete courses
  - `enrol_manual_enrol_users` - Enrol users in courses with roles
- Auth: Token-based via `wstoken` parameter
- Used by: `course_mgmt.py`, `upload_data.py`

**Activity & Content Management (`MoodleActivityManager`):**
- Endpoints:
  - API: `{moodle_url}/webservice/rest/server.php`
  - Upload: `{moodle_url}/webservice/upload.php`
- Functions:
  - File upload for assignments/quizzes
  - `mod_assign_create_assignments` - Create assignments
  - `mod_assign_get_assignments` - Retrieve assignments
  - `mod_quiz_get_quizzes_by_courses` - Get quizzes
- Auth: Token-based authentication
- Used by: `manager.py` (ActivityManager class), `upload_data.py`

**Grade Management (`MoodleGradeManager`):**
- Endpoint: `{moodle_url}/webservice/rest/server.php`
- Functions:
  - `mod_assign_save_grades` - Update grades for assignments
  - `gradereport_user_get_grade_items` - Retrieve grades for courses
- Auth: Token-based via `wstoken` parameter
- Used by: `upload_data.py`

**CLO/Competency Management (`MoodleCLOManager`):**
- Endpoint: `{moodle_url}/webservice/rest/server.php`
- Functions - Competency Framework:
  - `core_competency_create_competency_framework` - Create CLO frameworks
  - `core_competency_list_competency_frameworks` - List frameworks
  - `core_competency_delete_competency_framework` - Delete frameworks
- Functions - CLO (Competency):
  - `core_competency_create_competency` - Create CLO
  - `core_competency_read_competency` - Read CLO
  - `core_competency_update_competency` - Update CLO
  - `core_competency_delete_competency` - Delete CLO
  - `core_competency_list_competencies` - List CLOs with filters
- Functions - Course-CLO Assignment:
  - `core_competency_add_competency_to_course` - Link CLO to course
  - `core_competency_remove_competency_from_course` - Unlink CLO from course
  - `core_competency_list_course_competencies` - Get CLOs for a course
  - `core_competency_count_competencies_in_course` - Count course CLOs
- Functions - CLO Grading:
  - `core_competency_grade_competency_in_course` - Grade student on CLO
  - `core_competency_list_course_competencies` - Get competency grades
- Auth: Token-based via `wstoken` parameter
- Used by: `manager.py` (CLOManager class), `clo_mgmt.py`

## Data Storage

**Databases:**
- SQLite (primary development database)
  - Connection: `sqlite:///cloi_api.db` (local file-based)
  - Client: Flask-SQLAlchemy ORM
  - Location: Root directory (see `app.py` line 19)
  - Tables: Course, CLO, Activity
  - Features: Relationships with cascading deletes, JSON columns for mapped_clos and scores

## File Storage

**Local filesystem only**
- PDF handling: Temporary file creation via `tempfile.NamedTemporaryFile` (deleted after processing)
- Input PDFs: Course syllabuses and activity documents
- Output: JSON data stored in `json_data/` directory and exported to `moodle_exports/`
- Metadata files: `details.txt`, `tokens.txt`, `users.json`

## Machine Learning Models

**Pre-loaded External Models:**
- `facebook/bart-large-mnli` (Hugging Face transformers)
  - Used for: Zero-shot classification of activities to CLOs
  - Loaded at startup in `app.py` (lines 28)
  - Download source: Hugging Face model hub (automatic on first run)
  - Purpose: Multi-label classification with confidence scoring

- `spacy.blank("en")`
  - Used for: NLP tokenization and processing
  - Lightweight English model (no trained components)
  - Used in conjunction with spacy-layout for PDF parsing

## Caching

**None - In-memory only**
- Models loaded once at Flask app startup
- Stored in global variables: `NLP_SPACY`, `CLASSIFIER_PIPELINE`
- Reused across all API requests (see `app.py` lines 25-33)

## Authentication & Identity

**Moodle Web Service Token:**
- Token-based authentication for all Moodle API calls
- Parameter name: `wstoken`
- Format: Standard Moodle API token (alphanumeric string)
- Storage: Environment variables (pattern: `MOODLE_TOKEN`) and `tokens.txt` file
- Configuration: Set via `load_dotenv()` in management scripts

**No OAuth/OpenID Connect:**
- API uses custom REST endpoints without authentication
- Assumes internal deployment or network-restricted access
- No client authentication on `/api/` endpoints

## Monitoring & Observability

**Error Tracking:**
- None detected (no Sentry, DataDog, or similar)

**Logs:**
- Console logging via `print()` statements
  - Model loading status (app.py lines 25, 29)
  - API call failures (clo_extractor.py line 59, clo_mapper.py line 69)
  - Moodle data retrieval (get_course_users.py)
- No structured logging framework

**Debugging:**
- Flask debug mode: `app.run(debug=True, port=8000)` in `app.py` line 284

## CI/CD & Deployment

**Hosting:**
- Not configured (development mode only)
- Flask development server: `app.run(debug=True, port=8000)`
- Port: 8000 (hardcoded)

**CI Pipeline:**
- None detected

## Environment Configuration

**Required env vars:**
- `MOODLE_URL` - Moodle instance URL (e.g., `http://localhost/moodle`)
- `MOODLE_TOKEN` - Moodle web service token
- Any other Moodle connection details (referenced in manager scripts)

**Optional env vars:**
- None documented

**Secrets location:**
- `.env` file (pattern used in `clo_mgmt.py`, `course_mgmt.py`, `users_mgmt.py`)
- `tokens.txt` file (plain text token storage at project root)
- Environment: System environment variables via `os.getenv()`

## Webhooks & Callbacks

**Incoming:**
- None detected

**Outgoing:**
- None detected (read-only from Moodle perspective for CLO management)

## Data Exchange Formats

**JSON:**
- All Moodle API responses: `moodlewsrestformat=json`
- CLO extraction results: JSON objects with clo, blooms_levels, confidence_score
- Activity mapping results: JSON with item, mapped_clos, scores
- Database serialization: JSON columns for mapped_clos and scores (Activity model)

**CSV:**
- Import/export pattern (mentioned in `manager.py` line 338-340 for outcomes)
- Used in data retrieval scripts (csv module imported in get_course_users.py)

**PDF:**
- Input format for CLO extraction and activity mapping
- Processed by spacy-layout for document parsing
- Temporary file handling via werkzeug FileStorage

---

*Integration audit: 2026-02-08*
