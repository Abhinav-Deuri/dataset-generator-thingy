# Plan 01-02 Summary: Flask API Security Hardening

**Status:** Complete
**Date:** 2026-02-09

## What was changed

### app.py
1. **Token authentication** - Added `require_api_token` decorator using `hmac.compare_digest` for timing-safe token comparison. Applied to all API Resource classes via `method_decorators` and to `demo_extract` route. Health check at `/` left unprotected.
2. **File upload limit** - Set `MAX_CONTENT_LENGTH = 16MB` to prevent DOS via oversized uploads.
3. **JSON error handlers** - Registered handlers for 400, 401, 404, 409, 413, 500, 503. All return structured `{error, message}` JSON.
4. **Health check** - Changed from HTML to JSON response: `{status: 'ok', service: '...'}`.

### manager.py, users_mgmt.py, course_mgmt.py, clo_mgmt.py
- Removed all `verify=False` instances (was in users_mgmt.py and clo_mgmt.py)
- Added explicit `verify=_TLS_VERIFY` to all `requests.post()` calls across all 4 files
- Added `_TLS_VERIFY` environment variable (`MOODLE_TLS_VERIFY`) for development override with self-signed certs
- Fixed duplicate `import requests` in manager.py

## Security verification

- Zero `verify=False` in codebase
- 7 error handlers returning JSON
- All data endpoints require Bearer token authentication
- Token comparison is timing-safe (hmac.compare_digest)
- All Python files pass syntax validation
