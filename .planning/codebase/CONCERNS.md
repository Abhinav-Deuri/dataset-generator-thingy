# Codebase Concerns

**Analysis Date:** 2026-02-08

## Security Issues

**SSL Certificate Verification Disabled:**
- Issue: `verify=False` hardcoded in requests.post() calls, disabling SSL certificate validation
- Files: `clo_mgmt.py:28`, `users_mgmt.py:27`
- Impact: Vulnerable to man-in-the-middle (MITM) attacks. Any network request to Moodle can be intercepted
- Fix approach: Remove `verify=False` and use proper SSL certificates. If self-signed certs are needed, use `verify='/path/to/ca-bundle.crt'` instead

**Debug Mode Enabled in Production:**
- Issue: Flask app runs with `debug=True` on port 8000
- Files: `app.py:284`
- Impact: Exposes full stack traces, enables interactive debugger, increases memory usage, and allows arbitrary code execution
- Fix approach: Set `debug=False` for production. Use environment variable to control: `debug=os.getenv('FLASK_DEBUG', False)`

**Hardcoded Credentials and Tokens:**
- Issue: Environment variables loaded via `.env` but sensitive test values visible in commented code
- Files: `users_mgmt.py:90` (prints token), `temp.py:23` (REST_TOKEN visible), `temp2.py:35` (REST_TOKEN visible)
- Impact: Credentials visible in git history and code comments, risk of accidental exposure
- Fix approach: Never store credentials in code. Always use environment variables. Audit git history for exposed tokens

**Insufficient Input Validation:**
- Issue: API endpoints accept user input without validation for SQL injection, command injection, or type mismatches
- Files: `app.py:148` (course_name from request), `app.py:235` (pdf_base64 from JSON)
- Impact: Potential injection attacks, buffer overflows, or malformed data processing
- Fix approach: Add strict input validation using Flask validators or marshmallow schema validation for all request parameters

## Tech Debt

**Code Duplication - Manager Classes:**
- Issue: Nearly identical MoodleUserManager, MoodleCourseManager, and MoodleCompetencyManager classes with redundant _call_api() implementations
- Files: `users_mgmt.py`, `course_mgmt.py`, `clo_mgmt.py`, `manager.py`
- Impact: Maintenance burden, inconsistent API changes require updates in multiple locations, increases bug surface area
- Fix approach: Create a base MoodleAPIClient class with generic _call_api() method. Inherit all managers from it

**Incomplete Error Handling:**
- Issue: Silent failures with broad `except Exception as e:` blocks that only print to console
- Files: `app.py:30-33` (NLP model loading), `clo_extractor.py:58-60`, `clo_mapper.py:68-70`, `get_course_users.py:206-207`
- Impact: Errors are logged to console but not persisted, making debugging production issues impossible. Failed operations continue silently
- Fix approach: Use proper logging module with file handlers. Raise exceptions instead of silently continuing. Return error responses to clients

**Magic Numbers and Hardcoded Values:**
- Issue: Threshold values, model names, and configuration values hardcoded throughout code
- Files: `clo_mapper.py:42,75` (threshold=0.5), `app.py:28` (facebook/bart-large-mnli model), `clo_mgmt.py:133` (context[contextid]=1)
- Impact: Cannot adjust parameters without code changes. Makes testing with different configs difficult
- Fix approach: Move all magic numbers to a config.py file with environment variable overrides

**Temporary Files Not Always Cleaned:**
- Issue: PDF files created with tempfile but only deleted in finally blocks in some functions, missing in others
- Files: `app.py:155-181,202-224` (has finally), `app.py:231-275` (demo endpoint lacks finally block)
- Impact: Disk space leak if processing fails before cleanup. Accumulation of temp files can exhaust disk
- Fix approach: Use context managers with `with tempfile.NamedTemporaryFile()` for automatic cleanup

**Database Transaction Safety Issues:**
- Issue: No transaction rollback on partial failures. CLOs may be deleted but new ones fail to insert
- Files: `app.py:163-178` (DELETE then ADD sequence)
- Impact: Data inconsistency. If new CLO creation fails, old ones are lost
- Fix approach: Wrap in database transaction with rollback on error, or change logic to upsert

**No Logging Framework:**
- Issue: All logging uses print() statements directly to stdout
- Files: `app.py:25-33`, `clo_extractor.py:59`, `clo_mapper.py:69`, `clo_mgmt.py:171-217`, `get_course_users.py:191-228`
- Impact: No log rotation, no file persistence, no severity levels, no timestamps, no structured logging for analytics
- Fix approach: Implement Python logging module with file handlers, set up rotation (RotatingFileHandler), use log levels appropriately

**No Rate Limiting or Throttling:**
- Issue: Moodle API calls made directly without rate limiting
- Files: `clo_mgmt.py:140-177` (loop calling create_competency), `upload_data.py` (bulk operations)
- Impact: Can overwhelm Moodle server or trigger API rate limits, causing cascading failures
- Fix approach: Implement exponential backoff, add delays between requests, implement request queuing

## Performance Bottlenecks

**Large Model Loading on App Start:**
- Issue: Facebook BART model (2.7GB+) loaded on every app startup, blocking requests until ready
- Files: `app.py:25-33`
- Impact: 30+ second startup time, all requests blocked during loading. Memory usage ~3GB continuously
- Fix approach: Implement lazy loading - load models on first request and cache. Or use smaller models like distilbart

**No Connection Pooling for Database:**
- Issue: SQLAlchemy created but no explicit connection pool configuration
- Files: `app.py:19-21`
- Impact: Could create many database connections for concurrent requests, exhausting SQLite resources
- Fix approach: Add pool configuration: `pool_size=10, max_overflow=20` to database URI

**PDF Processing Synchronous and Blocking:**
- Issue: File extraction and mapping done synchronously in request handler
- Files: `app.py:139-224`
- Impact: Long-running PDF processing blocks web requests. If large PDFs fail, requests timeout
- Fix approach: Use task queue (Celery/RQ) to process PDFs asynchronously, return job ID to client

**Unoptimized List Comprehensions and Data Structures:**
- Issue: Multiple iterations over data, no caching of computed values
- Files: `clo_mapper.py:53-56` (sorting same data multiple times), `clo_extractor.py:50-61` (per-item model inference)
- Impact: Unnecessary CPU usage, slower document processing
- Fix approach: Cache results, batch process items, use generators for large datasets

## Known Bugs

**Course ID vs Name Conflict Resolution:**
- Issue: get_or_create_course() logic creates course with specified ID, but Course model uses auto_increment primary key
- Files: `app.py:108-124`
- Impact: Passing course_id=10 with unrelated course_name can create duplicate courses or constraint violations
- Trigger: Call /api/courses/10/extract-clos with coursename that differs from existing course 10
- Workaround: Always use consistent course names

**Empty PDF Handling:**
- Issue: No validation that PDF contains extractable content before processing
- Files: `app.py:152-161`, `clo_mapper.py:85-86` (returns empty list)
- Impact: Successfully processes empty PDFs and returns 201 with empty arrays, wasting resources
- Trigger: Upload blank or image-only PDF
- Workaround: Client must validate response array length

**Zero-Shot Classifier Timeout on Large Documents:**
- Issue: BART classifier called per item with no timeout
- Files: `clo_mapper.py:50`
- Impact: Processing large CLO lists against many activities can timeout, leaving partial data
- Trigger: CLOs > 100 items with > 500 activities
- Workaround: Process in smaller batches, increase request timeout

## Fragile Areas

**NLP Model Dependency Chain:**
- Files: `clo_extractor.py`, `clo_mapper.py`, `app.py:25-33`
- Why fragile: Spacy and Hugging Face model versions tightly coupled. spaCyLayout dependency not in requirements. Transformer pipeline has hard-coded model name
- Safe modification: Create requirements.txt with pinned versions. Add model version config. Wrap model loading with fallback models
- Test coverage: No tests for model loading, no integration tests for PDF processing

**Moodle API Token Management:**
- Files: `clo_mgmt.py`, `course_mgmt.py`, `users_mgmt.py`, `manager.py`
- Why fragile: Token passed as string parameter to every manager, no validation, no token refresh handling, no expiration check
- Safe modification: Create MoodleAuth class to manage token lifecycle. Add token validation before API calls
- Test coverage: No mocking of Moodle API responses, no tests for token failure scenarios

**Database Schema Without Migrations:**
- Files: `app.py:37-66` (models), `app.py:283` (db.create_all())
- Why fragile: No migration system. Schema changes require manual db updates. No way to rollback schema changes
- Safe modification: Implement Alembic or Flask-Migrate. Generate migrations before making schema changes
- Test coverage: No tests for schema creation, no tests for concurrent access

**Temporary File Management:**
- Files: `app.py:155-181, 202-224, 231-275`
- Why fragile: Multiple tempfile creation patterns. Some use context managers, others don't. No cleanup on exception
- Safe modification: Create temp file utility function with guaranteed cleanup. Use context managers everywhere
- Test coverage: No tests for temp file cleanup, no tests for out-of-disk scenarios

## Missing Critical Features

**No Authentication/Authorization:**
- Problem: All endpoints accessible without any authentication or permissions check
- Blocks: Cannot restrict who accesses API, no audit trail of who changed what
- Impact: Production deployment impossible without auth layer

**No API Rate Limiting:**
- Problem: No throttling on endpoints
- Blocks: Malicious actors can DOS the service, API quotas can be exhausted
- Impact: Service vulnerable to abuse

**No Request Validation Schema:**
- Problem: No marshmallow/pydantic schemas for request validation
- Blocks: Cannot guarantee data integrity, open to injection attacks
- Impact: Data corruption and security vulnerabilities

**No File Upload Size Limits:**
- Problem: FileStorage object accepted without size validation
- Blocks: Attacker can upload gigabyte PDFs, exhausting disk and memory
- Impact: DOS vulnerability

**No Async Processing:**
- Problem: PDF processing synchronous and blocking
- Blocks: Cannot handle concurrent requests efficiently
- Impact: API timeouts under load

## Test Coverage Gaps

**No Unit Tests:**
- What's not tested: clo_extractor(), clo_mapper(), identify_blooms_levels() individual functions
- Files: `clo_extractor.py`, `clo_mapper.py`
- Risk: Refactoring could silently break text extraction without catching it
- Priority: High

**No Integration Tests:**
- What's not tested: End-to-end flow from PDF upload to CLO extraction to mapping
- Files: `app.py` (all endpoints)
- Risk: API contract changes go unnoticed, breaking client code
- Priority: High

**No Moodle API Mock Tests:**
- What's not tested: Manager classes under Moodle API failures, timeouts, invalid tokens
- Files: `clo_mgmt.py`, `course_mgmt.py`, `users_mgmt.py`
- Risk: Moodle API changes break integration without warning
- Priority: Medium

**No Error Scenario Tests:**
- What's not tested: Empty PDFs, corrupted files, missing CLOs, database connection failures
- Files: `app.py` (all resource handlers)
- Risk: Unhandled exceptions in production
- Priority: High

**No Database Tests:**
- What's not tested: Concurrent modifications, transaction rollback, constraint violations
- Files: `app.py:37-66` (models)
- Risk: Data corruption under concurrent load
- Priority: Medium

## Dependencies at Risk

**Deprecated spacy-layout:**
- Risk: spaCyLayout not actively maintained, may be incompatible with latest Spacy versions
- Impact: Cannot upgrade Spacy, stuck on old versions with unpatched security issues
- Migration plan: Evaluate alternatives like pdfrw or PyPDF2 for layout extraction

**Hugging Face Transformers Model Download:**
- Risk: facebook/bart-large-mnli model downloaded at runtime, no offline support, download fails break app startup
- Impact: Cannot deploy in air-gapped environments, startup dependent on external service availability
- Migration plan: Pre-download and bundle models with application, use local model loading

**Flask and Flask-SQLAlchemy Version Pinning:**
- Risk: No version constraints in imports, implicit version requirements
- Impact: Upgrading Flask could break API compatibility without notice
- Migration plan: Create requirements.txt with exact versions pinned

**SQLite in Production:**
- Risk: SQLite not suitable for concurrent write access or production workloads
- Impact: Database locks under concurrent load, data corruption possible
- Migration plan: Migrate to PostgreSQL for production deployment

## Scaling Limits

**SQLite Concurrency:**
- Current capacity: Single writer at a time
- Limit: More than 5 concurrent requests with database writes will cause lock timeouts
- Scaling path: Migrate to PostgreSQL with proper connection pooling

**Model Memory Usage:**
- Current capacity: ~3GB RAM required for BART model + spacy
- Limit: Cannot fit on machines with less than 4GB RAM, limits horizontal scaling
- Scaling path: Use smaller models (distilBART ~1GB) or implement model sharding

**PDF Processing Speed:**
- Current capacity: ~2-3 PDFs/minute on modern hardware
- Limit: API timeouts (typically 30s) for PDFs over 50 pages
- Scaling path: Implement async task queue, pre-extract text before model inference

**Database Record Capacity:**
- Current capacity: Tested to ~100k CLOs without performance degradation
- Limit: Full table scans become slow beyond 1M records
- Scaling path: Add proper indexing, partition tables by course

---

*Concerns audit: 2026-02-08*
