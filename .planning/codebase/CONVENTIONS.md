# Coding Conventions

**Analysis Date:** 2026-02-08

## Naming Patterns

**Files:**
- `snake_case.py` for all Python modules
- Examples: `clo_extractor.py`, `clo_mapper.py`, `users_mgmt.py`, `get_course_users.py`
- Temporary/experimental files use prefixes: `temp.py`, `temp2.py`

**Classes:**
- `PascalCase` for all class names
- Examples: `MoodleUserManager`, `MoodleCourseManager`, `MoodleCompetencyManager`, `CLO`, `Activity`, `Course`
- Manager classes follow pattern: `Moodle<Entity>Manager`

**Functions:**
- `snake_case` for all function names
- Private methods prefixed with `_`: `_call_api()`, `_call_api()`
- Helper functions use descriptive verbs: `get_or_create_course()`, `extract_clos_from_doc()`, `identify_blooms_levels()`

**Variables:**
- `snake_case` for all local and instance variables
- Examples: `base_url`, `token`, `course_id`, `clo_texts`, `new_activities`
- Database column names use `snake_case`: `created_at`, `blooms_level`, `confidence_score`
- Configuration constants use `UPPER_SNAKE_CASE`: `NLP_SPACY`, `CLASSIFIER_PIPELINE`, `MOODLE_URL`, `TOKEN`, `FRAMEWORK_ID`

**Types:**
- When using type hints, follow Python standard conventions
- Examples from `manager.py`: `List[Dict]`, `Optional[List[int]]`, `Dict`
- Type hints present in some files (`get_course_users.py`, `manager.py`) but inconsistently applied across codebase

## Code Style

**Formatting:**
- No linting tool detected (no .flake8, .pylintrc, or pyproject.toml)
- Manual formatting observed with inconsistent spacing
- Indentation: 4 spaces (Python standard)

**Linting:**
- No linting tool configured
- No auto-formatting tool (Black, autopep8) detected
- Code style varies between files

**Docstring Format:**
- Uses triple-quoted docstring format
- Found in: `MoodleCompetencyManager.__init__()`, `MoodleUserManager._call_api()`, `get_or_create_course()`
- Example from `clo_mgmt.py`:
```python
def __init__(self, moodle_url, token):
    """
    Initialize the Moodle Competency Manager

    Args:
        moodle_url: Base URL of your Moodle instance
        token: Web service token for authentication
    """
```

**Comment Style:**
- Comments use `#` with space: `# Initialize manager`
- Descriptive comments for configuration sections: `# --- Database Models ---`, `# --- API Resources ---`
- Not extensively commented; code structure relies on function names for clarity

## Import Organization

**Order:**
1. Standard library imports: `os`, `sys`, `json`, `tempfile`, `datetime`
2. Third-party imports: `flask`, `flask_sqlalchemy`, `requests`, `spacy`, `transformers`, `pandas`
3. Local imports: relative imports from project modules

**Examples:**
From `app.py`:
```python
import os
import tempfile
from flask import Flask, request
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Resource, Api, reqparse, fields, marshal_with, abort
from werkzeug.datastructures import FileStorage
from datetime import datetime
import spacy
from transformers import pipeline

from clo_extractor import clo_extractor
from clo_mapper import clo_mapper
```

From `manager.py`:
```python
import requests
import json
from typing import List, Dict, Optional
```

**Path Aliases:**
- Not used; relative imports from project root
- All imports use direct module names: `from clo_extractor import clo_extractor`

## Error Handling

**Patterns:**
- Try-except blocks used for external API calls and model loading
- Generic exception catching with broad `Exception` type
- Error messages printed to console using `print()` statements

**Examples from `clo_extractor.py`:**
```python
try:
    identified_blooms = identify_blooms_levels(clo=clo, classifier=classifier)
    structured_clos.append({...})
except Exception as e:
    print(f"Could not classify CLO: '{clo}'. Error: {e}")
    continue
```

**Examples from `app.py`:**
```python
try:
    NLP_SPACY = spacy.blank("en")
    CLASSIFIER_PIPELINE = pipeline("zero-shot-classification", ...)
    print("NLP models loaded successfully.")
except Exception as e:
    print(f"Error loading NLP models: {e}")
    NLP_SPACY = None
    CLASSIFIER_PIPELINE = None
```

**Flask-RESTful HTTP Error Handling:**
- Uses `abort()` from flask_restful for HTTP errors
- Examples: `abort(503, message="...")`, `abort(409, message="...")`
- Found in `app.py` CLOExtractorResource and CLOMapperResource

**Database Error Handling:**
- Uses `.get_or_404()` for automatic 404 responses
- Explicit `query.get_or_404(clo_id, description="...")` with custom descriptions

## Logging

**Framework:** `print()` statements (console only, no logging module)

**Patterns:**
- Direct `print()` calls for status messages
- Used for monitoring: `print(f"Retrieved {len(result['users'])} users")`
- Used for debugging: `print(params)` in `users_mgmt.py`
- Used for progress tracking: `print(f"Created competency: {shortname} (ID: {competency_id})")`

**Examples from `get_course_users.py`:**
```python
print("Fetching all users...")
print(f"✓ Retrieved {len(result['users'])} users")
print(f"Fetching users with {len(criteria)} criteria...")
print(f"✓ Found {len(result['users'])} matching users")
```

**No structured logging:** No use of Python's `logging` module, `loggers`, or log levels (DEBUG, INFO, WARNING, ERROR)

## Comments

**When to Comment:**
- Code structure uses section comments to group related functionality
- Examples: `# --- Database Models ---`, `# --- API Resources ---`, `# --- Helper Function to Get or Create Course ---`
- Inline comments explain non-obvious logic

**JSDoc/TSDoc:**
Not applicable (Python project, not TypeScript/JavaScript)

**Docstring Usage:**
- Used for public class methods
- Includes Args, Returns, and description sections
- Example from `clo_mgmt.py`:
```python
def create_competency(self, framework_id, shortname, idnumber, description=""):
    """
    Create a new competency

    Args:
        framework_id: ID of the competency framework
        shortname: Short name for the competency
        idnumber: Unique identifier for the competency
        description: Description of the competency

    Returns:
        Created competency object
    """
```

## Function Design

**Size:** Functions range from 3-20 lines typical
- Small utility functions: `extract_clos_from_doc()` (18 lines)
- Manager methods: `create_competency()` (10 lines)
- Main functions: `clo_extractor()` (24 lines)

**Parameters:**
- Use keyword arguments for clarity in API calls
- Examples: `clo_mapper(pdf_path=temp_pdf_path, clos=clo_texts, nlp=NLP_SPACY, classifier=CLASSIFIER_PIPELINE)`
- Type hints used inconsistently across codebase

**Return Values:**
- Return dictionaries for structured data
- Return lists for collections
- Return raw API responses from Moodle calls
- Early returns for error conditions or empty checks

**Example from `clo_mapper.py`:**
```python
def map_items_against_clos(clos, items_to_map, classifier, threshold=0.5):
    mapping = []
    for item in items_to_map:
        if not isinstance(item, str) or not item.strip():
            continue
        try:
            ...
        except Exception as e:
            print(f"Could not map item: '{item}'. Error: {e}")
            continue
    return mapping
```

## Module Design

**Exports:**
- Modules export functions and classes directly
- Example: `clo_extractor.py` exports `clo_extractor()` function
- Example: `app.py` exports Flask app and database models

**Barrel Files:**
- Not used; imports are direct from modules
- Example: `from clo_extractor import clo_extractor`

**Organization Pattern:**
- Manager classes encapsulate API interactions
- Utility functions encapsulate business logic
- Database models defined at module level with Flask-SQLAlchemy

---

*Convention analysis: 2026-02-08*
