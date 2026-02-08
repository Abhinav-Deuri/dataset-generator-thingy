# Technology Stack

**Analysis Date:** 2026-02-08

## Languages

**Primary:**
- Python 3.12.4 - Core application language for CLO extraction, mapping, and API services

**Secondary:**
- JSON - Data serialization and configuration
- SQL - Database queries through SQLAlchemy ORM

## Runtime

**Environment:**
- Python 3.12.4 (verified via `python3 --version`)
- macOS (development environment)

**Package Manager:**
- pip - Python package manager (standard)
- Lockfile: Not detected (no requirements.txt or poetry.lock found)

## Frameworks

**Core:**
- Flask 3.x (implied) - Web framework for REST API
- Flask-RESTful - REST API extension for resource-based routing
- Flask-SQLAlchemy - ORM and database abstraction layer

**NLP & ML:**
- spacy - Natural Language Processing (blank English model loaded at startup: `spacy.blank("en")`)
- transformers (Hugging Face) - Zero-shot classification pipeline (`facebook/bart-large-mnli` model)
- spacy-layout - PDF layout analysis and extraction

**Data Processing:**
- pandas - Data manipulation and DataFrame operations (used in `clo_mapper.py` for table processing)

## Key Dependencies

**Critical:**
- Flask - Web framework for REST API endpoints (`/api/courses/<course_id>/extract-clos`, `/api/courses/<course_id>/map-activities`, `/api/clos/<clo_id>`)
- Flask-RESTful - Request parsing and response marshalling
- Flask-SQLAlchemy - ORM for database operations
- spacy - NLP pipeline for document analysis
- transformers - Machine learning for Bloom's level classification and activity-to-CLO mapping
- pandas - Table extraction and processing from PDFs
- requests - HTTP client for Moodle API integration
- werkzeug - File upload handling via `FileStorage`
- python-dotenv - Environment variable loading (used in `clo_mgmt.py`, `course_mgmt.py`, `users_mgmt.py`)

**Infrastructure:**
- SQLAlchemy - Database abstraction (supports SQLite and other backends)

## Configuration

**Environment:**
- Uses `.env` file pattern (detected via `dotenv.load_dotenv()` calls in management scripts)
- Environment variables expected: Moodle URL and authentication token (no other config files detected)

**Build:**
- No build configuration files found
- Direct Python execution: `app.run(debug=True, port=8000)`

## Database

**Type:** SQLite (default in development)
- Database file: `cloi_api.db` (configured in `app.py` line 19)
- URI: `sqlite:///cloi_api.db`
- ORM: SQLAlchemy with Flask-SQLAlchemy

**Tables:**
- `Course` - Course metadata with relationships to CLOs and Activities
- `CLO` - Course Learning Outcomes with Bloom's levels and confidence scores
- `Activity` - Course activities/assessments mapped to CLOs with similarity scores

## Platform Requirements

**Development:**
- Python 3.12.4
- pip package manager
- Moodle instance (for API integration)
- PDF input files for extraction and mapping

**Production:**
- Python 3.12.4
- SQLite (or alternative SQLAlchemy-compatible database)
- Network access to Moodle instance (for manager scripts)
- Memory for NLP models: Large transformer models (facebook/bart-large-mnli) loaded at startup

## Model Dependencies

**Pre-loaded at App Startup:**
- `spacy.blank("en")` - English language model (no trained components, lightweight)
- `facebook/bart-large-mnli` from Hugging Face - Zero-shot classification (~1.6GB memory impact)
- These are cached globally and reused across API requests (see `app.py` lines 25-33)

---

*Stack analysis: 2026-02-08*
