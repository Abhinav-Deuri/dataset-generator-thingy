# Architecture

**Analysis Date:** 2026-02-08

## Pattern Overview

**Overall:** Layered REST API architecture with NLP processing pipeline

**Key Characteristics:**
- Flask-based RESTful web service with SQLAlchemy ORM
- Modular extraction and mapping pipeline using spaCy and Hugging Face transformers
- Pre-loaded NLP models to optimize performance
- Separate concerns for CLO extraction, mapping, and course/user management
- Direct integration with Moodle LMS via web service API

## Layers

**API Layer:**
- Purpose: HTTP endpoints handling CLO extraction, mapping, and verification
- Location: `app.py` (lines 126-229)
- Contains: Flask-RESTful Resources, request/response marshalling, endpoint registration
- Depends on: Database models, extraction/mapping functions, NLP models
- Used by: HTTP clients (Moodle frontend, external applications)

**Database Layer:**
- Purpose: Persistent storage of courses, CLOs, and activities
- Location: `app.py` (lines 36-66)
- Contains: SQLAlchemy models (Course, CLO, Activity)
- Depends on: Flask-SQLAlchemy, SQLite database
- Used by: API resources, database queries for verification/filtering

**NLP Processing Layer:**
- Purpose: Extract CLOs from PDFs and map activities to CLOs
- Location: `clo_extractor.py`, `clo_mapper.py`
- Contains: Document processing with spaCyLayout, Bloom's level classification, content matching
- Depends on: spaCy, Hugging Face transformers, pre-loaded models
- Used by: API resources to process uploaded PDFs

**Moodle Integration Layer:**
- Purpose: Interface with Moodle LMS for user, course, and competency management
- Location: `manager.py`, `users_mgmt.py`, `course_mgmt.py`, `clo_mgmt.py`
- Contains: Manager classes for courses, users, activities, grades, competencies
- Depends on: Moodle web service API, requests library
- Used by: Admin/scripting operations to sync with Moodle

## Data Flow

**CLO Extraction Flow:**

1. Client uploads PDF to `/api/courses/<course_id>/extract-clos` endpoint
2. `CLOExtractorResource.post()` receives request with course name and PDF file
3. PDF is temporarily saved to disk
4. `clo_extractor()` function is called with pre-loaded spaCy NLP model
5. `extract_clos_from_doc()` uses spaCyLayout to parse PDF structure
6. Pattern matching identifies sections containing CLO keywords
7. `identify_blooms_levels()` classifies each CLO using zero-shot classifier
8. Extracted CLOs stored as unverified records in database
9. Temporary PDF file is deleted
10. CLO list returned to client for verification

**CLO Mapping Flow:**

1. Client uploads PDF to `/api/courses/<course_id>/map-activities` endpoint
2. `CLOMapperResource.post()` retrieves verified CLOs for course
3. PDF is temporarily saved to disk
4. `clo_mapper()` function is called with pre-loaded models
5. `extract_matching_content_from_doc()` extracts activity items (assignments, questions, etc.)
6. `map_items_against_clos()` uses zero-shot classifier to match activities to CLOs
7. Mapping scores above threshold (0.5) are filtered
8. Activity records with CLO mappings stored in database
9. Temporary PDF file is deleted
10. Activity mappings returned to client

**Verification and Persistence:**

- Extracted CLOs default to `verified=False` until explicitly confirmed
- `CLOResource.patch()` updates verification status
- Only verified CLOs can be used for activity mapping
- Activities are immediately stored with mappings

**State Management:**
- Course: Created on-demand if not exists; reference point for CLOs and activities
- CLO: Stored with extraction metadata (Bloom's level, confidence score, verified status)
- Activity: Linked to course and includes mapped CLOs with confidence scores
- Moodle sync: Manual operations via manager classes to push data to Moodle competency framework

## Key Abstractions

**CLO Extractor:**
- Purpose: Extract Course Learning Outcomes from PDF documents using NLP
- Examples: `clo_extractor.py`
- Pattern: Function accepts pre-loaded models, PDF path; returns structured CLO data with metadata

**CLO Mapper:**
- Purpose: Map educational activities (assignments, quizzes) to CLOs using semantic similarity
- Examples: `clo_mapper.py`
- Pattern: Function accepts pre-loaded models, CLO list, PDF path; returns activity-to-CLO mappings

**Moodle Manager Classes:**
- Purpose: Provide high-level interface to Moodle competency and course management
- Examples: `MoodleCompetencyManager`, `MoodleCourseManager`, `MoodleUserManager` in `manager.py`, `clo_mgmt.py`, `course_mgmt.py`, `users_mgmt.py`
- Pattern: Each manager encapsulates API calls to Moodle web service, uses common `_call_api()` method

**Database Models:**
- Purpose: ORM representation of courses, CLOs, and activities
- Examples: `Course`, `CLO`, `Activity` in `app.py` (lines 37-66)
- Pattern: SQLAlchemy models with relationships; cascading deletes for orphaned records

## Entry Points

**Flask Application:**
- Location: `app.py` (line 281-284)
- Triggers: `python app.py` or web server startup
- Responsibilities: Initialize database, pre-load NLP models, register API routes, start development server on port 8000

**API Endpoints:**

1. **POST `/api/courses/<int:course_id>/extract-clos`**
   - Handler: `CLOExtractorResource.post()`
   - Triggers: File upload with course name
   - Responsibilities: Parse PDF, extract CLOs, classify Bloom's levels, persist to database

2. **POST `/api/courses/<int:course_id>/map-activities`**
   - Handler: `CLOMapperResource.post()`
   - Triggers: File upload with verified CLOs in database
   - Responsibilities: Parse PDF, extract activities, match to CLOs, persist mappings

3. **PATCH `/api/clos/<int:clo_id>`**
   - Handler: `CLOResource.patch()`
   - Triggers: Update request with verification status
   - Responsibilities: Mark CLO as verified or unverified

4. **POST `/api/demo-extract`**
   - Handler: `demo_extract()` route
   - Triggers: JSON request with base64-encoded PDF, course ID, course name
   - Responsibilities: Alternative extraction endpoint for testing without file upload

5. **GET `/`**
   - Handler: `index()`
   - Triggers: Root path access
   - Responsibilities: Return health check message

## Error Handling

**Strategy:** HTTP status codes with descriptive error messages

**Patterns:**
- `abort(404)`: Resource not found (CLO, Course)
- `abort(400)`: Bad request (missing verified CLOs, invalid parameters)
- `abort(409)`: Conflict (duplicate course name)
- `abort(503)`: Service unavailable (NLP models not loaded)
- Try/except in extraction/mapping: Logs errors and continues processing remaining items
- Re-fetch after commit: Ensures database objects are properly attached to session

## Cross-Cutting Concerns

**Logging:**
- Console output for model loading status and errors during extraction/mapping
- Located in: `clo_extractor.py` (line 59), `clo_mapper.py` (line 69), `app.py` (lines 25-33)

**Validation:**
- PDF file required and validated at resource level
- Parsed arguments via Flask-RESTful RequestParser with type checking
- Extracted CLOs validated before classification (non-empty strings, no duplicates)
- Activity items validated before mapping (non-empty strings)

**Authentication:**
- Moodle integration: Token-based authentication via web service tokens
- Direct Flask API: No authentication layer (assumes internal/trusted network)
- Tokens stored in environment variables (see tokens.txt reference)

---

*Architecture analysis: 2026-02-08*
