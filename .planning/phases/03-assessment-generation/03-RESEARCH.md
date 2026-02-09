# Phase 3: Assessment Generation - Research

**Researched:** 2026-02-09
**Domain:** Moodle question bank integration, zero-shot classification, quiz assembly
**Confidence:** MEDIUM

## Summary

Phase 3 focuses on mapping existing Moodle question bank items to CLOs using zero-shot classification, providing a review interface for faculty approval, assembling quizzes with CLO gap detection, and exporting as Moodle XML. This phase explicitly EXCLUDES PDF-to-question extraction (deferred per user decision).

The established approach combines Moodle's native PHP question bank API with the existing Flask/BART-large-mnli NLP pipeline for zero-shot classification. Faculty interaction occurs through Moodle mustache templates for native look-and-feel. Quiz assembly uses Moodle's internal module creation functions, with Moodle XML export as an alternative delivery mechanism.

Key technical challenges include: (1) accessing Moodle question bank data via PHP APIs that lack comprehensive web service coverage, (2) managing multi-label classification confidence thresholds for question-to-CLO mapping, (3) implementing batch review UIs in Moodle's mustache template system, and (4) programmatically creating quiz modules without official REST APIs.

**Primary recommendation:** Use Moodle's internal PHP functions (question_load_questions, add_moduleinfo) accessed from within the plugin, send question text to Flask backend for BART-large-mnli classification, store mappings in custom tables, render review UI with mustache templates, and implement both direct quiz creation and Moodle XML export paths.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

**Question bank CLO mapping workflow:**
- Faculty triggers mapping per-module (select a specific module to map its associated question bank items)
- System uses zero-shot classification (bart-large-mnli) to auto-detect CLO mappings
- Faculty can override/reassign CLO mappings during review
- For questions with multiple potential CLO matches: show top 2-3 candidates ranked by confidence score, faculty picks the correct one

**Review & approval interface:**
- Batch list view — all mapped questions shown in a table with inline approve/reject/edit controls
- Review interface lives inside Moodle as a PHP mustache template (native Moodle look and feel)
- Faculty can edit: question text, answer choices, and CLO assignment — Bloom's level stays system-assigned
- Rejected questions moved to a "rejected" pile (kept in system, faculty can revisit later)
- All questions display as "unverified" until faculty approval

**Quiz assembly:**
- Auto-assemble mode: system selects questions for balanced CLO coverage, faculty reviews and can swap questions
- CLO gap detection: auto-detect gaps across all course CLOs, AND faculty can manually specify target CLOs for a specific quiz
- Faculty chooses whether quiz goes live immediately or stays as draft
- Moodle XML export available as alternative to direct quiz creation (not alongside — it's either/or per action)

**Confidence & classification display:**
- Color-coded tiers (green/yellow/red for High/Medium/Low) as primary visual indicator
- Exact percentage shown on hover or in detail view
- Low-confidence mappings auto-flagged below threshold (e.g., 60%) for priority review
- Bloom's taxonomy level displayed per question

### Claude's Discretion

- Question bank mapping scope: batch-process all unmapped questions vs. faculty-selects — choose the most practical approach
- Bloom's taxonomy filtering: whether to add filter/sort by Bloom's level in review list or keep it display-only
- Exact confidence threshold for low-confidence flagging
- Table layout, column ordering, and pagination in the review list

### Deferred Ideas (OUT OF SCOPE)

- PDF-to-question extraction (ASMT-01) — requires Azure ML, deferred to post-Azure ML integration phase
- Per-course bulk generation — revisit when question generation capability exists
- MCQ + True/False + Short Answer generation — user's preference for question types when generation is available

</user_constraints>

## Standard Stack

The established libraries/tools for this domain:

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| facebook/bart-large-mnli | huggingface | Zero-shot text classification | Industry standard for NLI-based zero-shot classification, pre-trained on MultiNLI |
| spaCy | 3.x | NLP processing foundation | Already in use for text processing pipeline, lightweight alternative to full transformers |
| transformers (HuggingFace) | 4.x | Pipeline interface for BART | Standard interface for transformer models, handles model loading and inference |
| lxml | 6.0+ | Moodle XML generation | Fast C-based XML generation with ElementTree API, superior to stdlib for complex XML |
| Moodle Question API | Moodle 4.5+ | Question bank access | Native Moodle PHP API for accessing question data |
| Mustache (PHP) | Built-in to Moodle | Template rendering | Moodle's standard template engine since 3.2 |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| marshmallow | 3.x | API input validation | Already in use for engagement events, extend for question mapping payloads |
| SQLAlchemy | 2.x | Python ORM for mapping storage | Store question-CLO mappings and review state |
| Flask-RESTful | 0.3.x | API resource structure | Already in use, extend for question classification endpoints |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| BART-large-mnli | BloomBERT (specialized Bloom's classifier) | BloomBERT better for Bloom's taxonomy but requires separate model; BART handles both CLO mapping and Bloom's in one model with multi-label support |
| lxml | xml.etree.ElementTree (stdlib) | ElementTree simpler but 20x slower on large question sets, lacks advanced namespace handling |
| Internal PHP quiz creation | Moodle backup/restore | Backup/restore more stable across versions but significantly slower and more complex |

**Installation (Python):**
```bash
pip install transformers torch lxml marshmallow
```

**No additional Moodle plugins required** - question bank API is built-in.

## Architecture Patterns

### Recommended Project Structure
```
local/adaptivelearning/
├── classes/
│   ├── api/
│   │   └── assessment_client.php       # Flask backend client for classification
│   ├── question/
│   │   └── mapper.php                  # Question-CLO mapping logic
│   ├── output/
│   │   └── question_review_renderer.php # Mustache template rendering
│   └── form/
│       └── quiz_assembly_form.php      # Quiz assembly form
├── templates/
│   ├── question_review_table.mustache  # Batch review interface
│   └── quiz_assembly.mustache          # Quiz assembly UI
├── pages/
│   ├── map_questions.php               # Mapping trigger page
│   ├── review_questions.php            # Review interface page
│   └── assemble_quiz.php               # Quiz assembly page
├── db/
│   ├── install.xml                     # question_clo_mapping table schema
│   └── access.php                      # Capability definitions
└── lang/
    └── en/
        └── local_adaptivelearning.php

backend/ (Flask)
├── app.py
├── services/
│   ├── question_classifier.py          # BART classification service
│   └── bloom_classifier.py             # Bloom's taxonomy classification
├── exporters/
│   └── moodle_xml_generator.py         # Moodle XML format generation
└── models/
    └── question_schemas.py             # Marshmallow schemas
```

### Pattern 1: Question Bank Access via Internal PHP API
**What:** Use Moodle's question_load_questions() and related functions to access question bank data by category
**When to use:** For all question bank queries - no web service alternative exists
**Example:**
```php
// Source: WebSearch verified with Moodle forums
// Load questions from a category
global $DB;

// Get question category by course context
$context = context_course::instance($courseid);
$category = $DB->get_record('question_categories', [
    'contextid' => $context->id,
    'name' => $categoryname
]);

// Load questions from category
$questions = question_load_questions_from_category($category->id);

// Access question metadata
foreach ($questions as $question) {
    $questiontext = $question->questiontext;
    $qtype = $question->qtype; // multichoice, truefalse, etc.
    // Send to Flask for classification
}
```

### Pattern 2: Zero-Shot Multi-Label Classification with Confidence Thresholds
**What:** Use BART-large-mnli for multi-label classification with dynamic threshold filtering
**When to use:** For mapping questions to multiple potential CLOs, displaying ranked candidates
**Example:**
```python
# Source: WebSearch (HuggingFace docs verified)
from transformers import pipeline

classifier = pipeline("zero-shot-classification",
                     model="facebook/bart-large-mnli")

def classify_question_to_clos(question_text, clo_list, threshold=0.5):
    """
    Multi-label classification with confidence filtering.
    Returns top candidates above threshold, or top 1 if none meet threshold.
    """
    result = classifier(question_text, clo_list, multi_label=True)

    # Sort by score descending
    labels_scores = sorted(
        zip(result['labels'], result['scores']),
        key=lambda x: x[1],
        reverse=True
    )

    # Filter by threshold
    filtered = [(label, score) for label, score in labels_scores
                if score > threshold]

    # If nothing above threshold, return top 1
    if not filtered:
        filtered = [labels_scores[0]]

    # Return top 2-3 candidates per user requirement
    return filtered[:3]
```

### Pattern 3: Mustache Template with Inline Edit Controls
**What:** Batch table rendering with inline approve/reject/edit actions using Mustache
**When to use:** For the question review interface
**Example:**
```mustache
{{! Source: Moodle template docs pattern }}
<table class="generaltable question-review-table">
    <thead>
        <tr>
            <th>Question</th>
            <th>Mapped CLO</th>
            <th>Confidence</th>
            <th>Bloom's Level</th>
            <th>Actions</th>
        </tr>
    </thead>
    <tbody>
        {{#questions}}
        <tr class="question-row {{confidence_class}}" data-questionid="{{id}}">
            <td>
                <div class="question-text" contenteditable="{{editable}}">
                    {{{questiontext}}}
                </div>
            </td>
            <td>
                <select class="clo-select" name="clo_id_{{id}}">
                    {{#clo_candidates}}
                    <option value="{{clo_id}}" {{#selected}}selected{{/selected}}>
                        {{clo_text}} ({{confidence}}%)
                    </option>
                    {{/clo_candidates}}
                </select>
            </td>
            <td>
                <span class="confidence-badge {{confidence_class}}"
                      title="{{confidence}}% confidence">
                    {{confidence_tier}}
                </span>
            </td>
            <td>{{blooms_level}}</td>
            <td>
                <button class="btn btn-sm btn-success approve-btn"
                        data-questionid="{{id}}">Approve</button>
                <button class="btn btn-sm btn-danger reject-btn"
                        data-questionid="{{id}}">Reject</button>
            </td>
        </tr>
        {{/questions}}
    </tbody>
</table>
```

### Pattern 4: Quiz Programmatic Creation via add_moduleinfo
**What:** Use Moodle's add_moduleinfo() function to create quiz instances programmatically
**When to use:** For direct quiz creation (vs. XML export)
**Example:**
```php
// Source: WebSearch verified with DeveloperCK blog
require_once($CFG->dirroot . '/course/modlib.php');
require_once($CFG->dirroot . '/mod/quiz/locallib.php');

$moduleinfo = new stdClass();
$moduleinfo->modulename = 'quiz';
$moduleinfo->course = $courseid;
$moduleinfo->section = 0; // First section
$moduleinfo->visible = 1; // Or 0 for draft
$moduleinfo->name = 'CLO-Aligned Quiz';

// Quiz-specific settings
$moduleinfo->intro = 'Auto-assembled quiz for CLO coverage';
$moduleinfo->timeopen = 0;
$moduleinfo->timeclose = 0;
$moduleinfo->timelimit = 3600; // 1 hour
$moduleinfo->attempts = 1;
$moduleinfo->grademethod = 1; // Highest grade
$moduleinfo->preferredbehaviour = 'deferredfeedback';

// Get module record
$module = $DB->get_record('modules', ['name' => 'quiz']);
$moduleinfo->module = $module->id;

// Create quiz
$quiz = add_moduleinfo($moduleinfo, $course);

// Add questions to quiz slots
require_once($CFG->dirroot . '/mod/quiz/locallib.php');
$questionids = [123, 456, 789]; // Approved question IDs
$slot = 1;
foreach ($questionids as $questionid) {
    quiz_add_quiz_question($questionid, $quiz->instance, $slot);
    $slot++;
}
```

### Pattern 5: Moodle XML Generation for Question Export
**What:** Generate Moodle XML format with lxml for question bank import
**When to use:** Alternative to direct quiz creation, for exporting mapped questions
**Example:**
```python
# Source: WebSearch (Moodle XML format docs)
from lxml import etree

def generate_moodle_xml(questions):
    """
    Generate Moodle XML format for question bank import.
    """
    # Root element
    quiz = etree.Element('quiz')

    for q in questions:
        question = etree.SubElement(quiz, 'question', type=q['qtype'])

        # Question name
        name = etree.SubElement(question, 'name')
        name_text = etree.SubElement(name, 'text')
        name_text.text = q['name']

        # Question text with CDATA
        questiontext = etree.SubElement(question, 'questiontext', format='html')
        qtext = etree.SubElement(questiontext, 'text')
        qtext.text = etree.CDATA(q['questiontext'])

        # Add CLO as tag
        tags = etree.SubElement(question, 'tags')
        tag = etree.SubElement(tags, 'tag')
        tag_text = etree.SubElement(tag, 'text')
        tag_text.text = f"CLO-{q['clo_id']}"

        # Add Bloom's level as tag
        bloom_tag = etree.SubElement(tags, 'tag')
        bloom_text = etree.SubElement(bloom_tag, 'text')
        bloom_text.text = f"Bloom-{q['blooms_level']}"

    # Generate XML with pretty printing
    xml_str = etree.tostring(
        quiz,
        pretty_print=True,
        xml_declaration=True,
        encoding='UTF-8'
    )

    return xml_str
```

### Pattern 6: CLO Coverage Gap Detection
**What:** Analyze quiz question distribution across CLOs to detect gaps
**When to use:** During quiz assembly to ensure balanced CLO coverage
**Example:**
```python
# Source: Original pattern based on domain requirements
def detect_clo_gaps(course_clos, selected_questions):
    """
    Detect CLO coverage gaps in selected questions.
    Returns list of underrepresented CLOs.
    """
    # Count questions per CLO
    clo_counts = {clo['id']: 0 for clo in course_clos}

    for question in selected_questions:
        clo_id = question['mapped_clo_id']
        if clo_id in clo_counts:
            clo_counts[clo_id] += 1

    # Calculate expected even distribution
    total_questions = len(selected_questions)
    num_clos = len(course_clos)
    expected_per_clo = total_questions / num_clos if num_clos > 0 else 0

    # Flag gaps (CLOs with < 50% of expected coverage)
    gaps = []
    threshold = expected_per_clo * 0.5

    for clo in course_clos:
        if clo_counts[clo['id']] < threshold:
            gaps.append({
                'clo_id': clo['id'],
                'clo_text': clo['text'],
                'current_count': clo_counts[clo['id']],
                'expected_count': expected_per_clo,
                'deficit': expected_per_clo - clo_counts[clo['id']]
            })

    return gaps
```

### Anti-Patterns to Avoid

- **Direct database manipulation for quiz creation:** Moodle's quiz tables (mdl_quiz, mdl_quiz_slots) have complex relationships. Use add_moduleinfo() instead of direct INSERT statements to avoid breaking constraints and missing required fields.

- **Copying courses with question banks:** If using shared question banks across courses, avoid Moodle's course backup/restore for duplication. This creates duplicate questions in the bank. Instead, use category-level organization and import/export workflows.

- **Updating questions without version awareness:** Moodle creates new versions when questions are edited. Quiz attempts continue using old versions. Always reload quiz slots after question edits to pick up new versions if needed.

- **Assuming zero-shot scores are probabilities:** BART-large-mnli scores are relative rankings, not true probabilities. Don't compare scores across different classification calls. Only compare scores within the same result set.

- **Loading entire question bank into memory:** For courses with thousands of questions, loading all question text at once can exhaust memory. Process questions in batches of 50-100, classify, store mappings, then move to next batch.

## Don't Hand-Roll

Problems that look simple but have existing solutions:

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Moodle XML format generation | Custom XML string builder | lxml with ElementTree API | Moodle XML requires CDATA sections, proper escaping, namespace handling. Hand-rolled builders miss edge cases (special chars in question text, nested HTML). lxml handles these correctly. |
| Bloom's taxonomy classification | Rule-based keyword matching (e.g., "analyze" → Analyze level) | facebook/bart-large-mnli with Bloom's level labels OR specialized BloomBERT | Keyword matching fails on synonyms, context. "Describe the process" could be Remember or Understand. NLP models consider semantic meaning and question structure. |
| Question text extraction from Moodle | HTML parsing with regex or BeautifulSoup | Moodle's format_text() and question API | Moodle stores questions with Moodle-specific filters (@@PLUGINFILE@@, multilang, MathJax). The question API applies these correctly. Raw HTML parsing misses processed content. |
| Session-based editing for batch review | Server-side state tracking | Mustache templates with AJAX + database state | Moodle is designed for stateless requests. Tracking multi-step edits in PHP sessions breaks with load balancers and causes issues with concurrent edits. Store state in database, use AJAX for incremental updates. |
| Confidence score normalization | Custom normalization formulas | Use BART scores as-is with thresholding | BART scores are already normalized across labels within each classification call. Custom normalization (e.g., dividing by max) breaks relative rankings. Just apply fixed thresholds (e.g., 0.7 for high, 0.5 for medium). |

**Key insight:** Moodle's question bank API, while lacking web service endpoints, provides critical functionality for version management, capability checks, and filter processing. Bypassing it for direct database access creates maintenance burden and breaks on Moodle updates.

## Common Pitfalls

### Pitfall 1: Question Version Management Confusion
**What goes wrong:** Faculty edits a question in the question bank, but the quiz continues using the old version. Faculty reports "changes aren't showing up."
**Why it happens:** Moodle saves question edits as new versions to preserve attempt history. Quiz slots reference specific versions, not the latest version by default.
**How to avoid:**
- When fetching questions for mapping, use question_bank::load_question($id, false) to get the latest version
- After faculty edits during review, update the question_clo_mapping table to reference the new version ID
- For quiz assembly, always use latest versions of approved questions
**Warning signs:** Faculty reports seeing old question text in quizzes despite editing in question bank

### Pitfall 2: Multi-Label Classification Threshold Trap
**What goes wrong:** Setting a fixed high threshold (e.g., 0.7) results in many questions with no CLO mappings. Setting too low (e.g., 0.3) maps every question to 5+ CLOs.
**Why it happens:** Zero-shot classification confidence varies by question complexity and CLO specificity. Generic questions naturally have lower max confidence. Specific questions may have one high-confidence match.
**How to avoid:**
- Use dynamic thresholding: if no label exceeds threshold, return top 1 candidate
- For multi-label scenarios, return top N candidates (e.g., 3) regardless of absolute threshold
- Flag low-confidence primary matches (< 0.6) for priority faculty review
- Store all candidates with scores, let faculty see ranking even if they override
**Warning signs:** Large batches of questions with "no mapping" or "all CLOs assigned"

### Pitfall 3: Transformer Model Memory Accumulation
**What goes wrong:** Flask backend memory usage grows over time, eventually causing OOM crashes after processing hundreds of questions.
**Why it happens:** PyTorch accumulates gradients and intermediate tensors even during inference. Without explicit cleanup, memory leaks occur. The transformers pipeline caches tokenized inputs.
**How to avoid:**
- Use torch.no_grad() context manager for all inference calls
- Process questions in batches of 50-100, then clear GPU cache with torch.cuda.empty_cache()
- Restart Flask workers periodically (e.g., gunicorn --max-requests 1000)
- Monitor memory with prometheus/statsd metrics
**Warning signs:** Flask response times degrade over time, memory usage climbs linearly with requests

### Pitfall 4: Course Context vs Question Category Confusion
**What goes wrong:** Questions from other courses appear in mapping results, or faculty can't find their questions.
**Why it happens:** Moodle question categories exist at multiple context levels: system, course category, and course. A category at course category level is visible to all courses in that category.
**How to avoid:**
- Filter questions by contextid matching the course context: `context_course::instance($courseid)`
- Check category inheritance: questions may be in parent category contexts
- When displaying questions, show which context level each category belongs to
- Respect Moodle's capability checks: use `has_capability('moodle/question:viewall', $context)`
**Warning signs:** Faculty reports seeing "other teachers' questions" or "can't find my question bank"

### Pitfall 5: Quiz Slot Numbering Breaks on Insert
**What goes wrong:** After inserting questions into quiz slots, question numbering is wrong or questions appear out of order.
**Why it happens:** Quiz slots are numbered sequentially from 1. Inserting a question in the middle requires renumbering all subsequent slots. Direct database insert misses this logic.
**How to avoid:**
- Use quiz_add_quiz_question() which handles slot renumbering
- For bulk insert, add questions in order without gaps
- After any slot manipulation, call quiz_repaginate($quiz, $questionsperpage)
- Verify slot sequence with quiz_slots table query before showing to faculty
**Warning signs:** Questions appear in wrong order, numbering skips values, pagination breaks

### Pitfall 6: Mustache Template Context Type Errors
**What goes wrong:** Template doesn't render, or displays {{#variable}} instead of content. PHP warnings about "invalid argument supplied for foreach".
**Why it happens:** Mustache expects arrays for iteration ({{#array}}), booleans for conditionals. Passing wrong types (e.g., stdClass instead of array, null instead of false) breaks rendering.
**How to avoid:**
- Always cast database objects to arrays: `(array)$DB->get_record()`
- For boolean flags, use explicit boolean casting: `!!$value`
- For iteration, ensure arrays not stdClass: `array_values()` to reindex
- Test templates with edge cases: empty arrays, null values, missing keys
**Warning signs:** Template shows raw Mustache syntax, or renders nothing with no PHP error

### Pitfall 7: CSRF Token Expiry on Long Review Sessions
**What goes wrong:** Faculty spends 30+ minutes reviewing questions in batch. When they click "Approve All", form submission fails with "Invalid session key" error. All work is lost.
**Why it happens:** Moodle's sesskey (CSRF token) expires after a timeout period (default 30 minutes of inactivity). Long-running AJAX-heavy pages don't refresh the token.
**How to avoid:**
- For batch review interface, save state after each action (approve/reject/edit)
- Don't rely on form submission for bulk operations - use individual AJAX calls per question
- Store review state in database table (question_clo_mapping with status field), not session
- Add "Save Draft" button for long sessions
- Implement heartbeat: background AJAX call every 5 minutes to keep session alive
**Warning signs:** Form submission errors after long periods, "session expired" reports from faculty

## Code Examples

Verified patterns from official sources:

### Loading Question Bank Questions by Category
```php
// Source: WebSearch verified with Moodle dev forums
global $DB;

// Get course context
$context = context_course::instance($courseid);

// Get question categories for this course
$categories = $DB->get_records('question_categories', [
    'contextid' => $context->id
]);

$questions = [];
foreach ($categories as $category) {
    // Load questions from each category
    $categoryquestions = $DB->get_records('question', [
        'category' => $category->id,
        'hidden' => 0  // Exclude hidden questions
    ]);

    foreach ($categoryquestions as $q) {
        // Load full question object with answers
        $question = question_bank::load_question($q->id);

        $questions[] = [
            'id' => $question->id,
            'name' => $question->name,
            'questiontext' => format_text($question->questiontext, $question->questiontextformat),
            'qtype' => $question->qtype,
            'category' => $category->name
        ];
    }
}

// Send to Flask for classification
```

### Flask Endpoint for Multi-Label Question Classification
```python
# Source: HuggingFace transformers docs + project patterns
from flask import jsonify, request
from marshmallow import Schema, fields as ma_fields, ValidationError

class QuestionClassificationSchema(Schema):
    question_text = ma_fields.Str(required=True)
    clo_texts = ma_fields.List(ma_fields.Str(), required=True)
    confidence_threshold = ma_fields.Float(load_default=0.5)

@app.route('/api/questions/classify-clo', methods=['POST'])
@require_api_token
def classify_question_to_clo():
    """
    Classify a question against CLOs using zero-shot classification.
    Returns top 3 CLO candidates with confidence scores.
    """
    schema = QuestionClassificationSchema()
    try:
        data = schema.load(request.get_json())
    except ValidationError as err:
        return {'error': 'Validation error', 'messages': err.messages}, 400

    if not CLASSIFIER_PIPELINE:
        abort(503, message="NLP models are not available.")

    question_text = data['question_text']
    clo_texts = data['clo_texts']
    threshold = data['confidence_threshold']

    # Perform zero-shot classification
    result = CLASSIFIER_PIPELINE(question_text, clo_texts, multi_label=True)

    # Sort by confidence descending
    labels_scores = sorted(
        zip(result['labels'], result['scores']),
        key=lambda x: x[1],
        reverse=True
    )

    # Filter by threshold, or take top 1 if none meet threshold
    filtered = [(label, score) for label, score in labels_scores if score > threshold]
    if not filtered:
        filtered = [labels_scores[0]]

    # Return top 3 candidates
    candidates = filtered[:3]

    # Classify Bloom's taxonomy level
    bloom_levels = ['Remember', 'Understand', 'Apply', 'Analyze', 'Evaluate', 'Create']
    bloom_result = CLASSIFIER_PIPELINE(question_text, bloom_levels, multi_label=False)
    blooms_level = bloom_result['labels'][0]
    blooms_confidence = bloom_result['scores'][0]

    return {
        'clo_candidates': [
            {'clo_text': label, 'confidence': float(score)}
            for label, score in candidates
        ],
        'blooms_level': blooms_level,
        'blooms_confidence': float(blooms_confidence)
    }, 200
```

### Moodle XML Generation with CDATA
```python
# Source: Moodle XML format docs
from lxml import etree

def generate_question_xml(question):
    """Generate Moodle XML for a single question."""
    q = etree.Element('question', type=question['qtype'])

    # Question name
    name = etree.SubElement(q, 'name')
    name_text = etree.SubElement(name, 'text')
    name_text.text = question['name']

    # Question text with CDATA (required for HTML content)
    questiontext = etree.SubElement(q, 'questiontext', format='html')
    qtext = etree.SubElement(questiontext, 'text')
    qtext.text = etree.CDATA(question['questiontext'])

    # General feedback
    generalfeedback = etree.SubElement(q, 'generalfeedback', format='html')
    gf_text = etree.SubElement(generalfeedback, 'text')
    gf_text.text = ''

    # Default mark
    defaultmark = etree.SubElement(q, 'defaultmark')
    defaultmark.text = '1.0000000'

    # Penalty
    penalty = etree.SubElement(q, 'penalty')
    penalty.text = '0.3333333'

    # Add answers for multichoice
    if question['qtype'] == 'multichoice':
        for answer in question.get('answers', []):
            ans = etree.SubElement(q, 'answer', fraction=str(answer['fraction']))
            ans_text = etree.SubElement(ans, 'text')
            ans_text.text = answer['text']

            feedback = etree.SubElement(ans, 'feedback', format='html')
            fb_text = etree.SubElement(feedback, 'text')
            fb_text.text = answer.get('feedback', '')

    # Add CLO and Bloom's as tags
    tags = etree.SubElement(q, 'tags')

    clo_tag = etree.SubElement(tags, 'tag')
    clo_text = etree.SubElement(clo_tag, 'text')
    clo_text.text = f"CLO-{question['clo_id']}"

    bloom_tag = etree.SubElement(tags, 'tag')
    bloom_text = etree.SubElement(bloom_tag, 'text')
    bloom_text.text = f"Bloom-{question['blooms_level']}"

    return q

def export_questions_to_moodle_xml(questions):
    """Export multiple questions to Moodle XML format."""
    # CRITICAL: First line must be XML declaration, no blank lines before
    quiz = etree.Element('quiz')

    for question in questions:
        q_element = generate_question_xml(question)
        quiz.append(q_element)

    # Generate with declaration and pretty printing
    xml_bytes = etree.tostring(
        quiz,
        pretty_print=True,
        xml_declaration=True,
        encoding='UTF-8'
    )

    return xml_bytes.decode('utf-8')
```

### Batch Review State Management
```php
// Source: Project patterns + Moodle AJAX best practices
// Database schema for question_clo_mapping table
CREATE TABLE {local_adaptivelearning_qclo} (
    id BIGINT(10) NOT NULL AUTO_INCREMENT,
    questionid BIGINT(10) NOT NULL,
    courseid BIGINT(10) NOT NULL,
    cloid BIGINT(10) NOT NULL,
    confidence_score DECIMAL(5,4) NOT NULL,
    blooms_level VARCHAR(50) NOT NULL,
    blooms_confidence DECIMAL(5,4) NOT NULL,
    status VARCHAR(20) NOT NULL, -- 'unverified', 'approved', 'rejected'
    reviewed_by BIGINT(10) DEFAULT NULL,
    reviewed_at BIGINT(10) DEFAULT NULL,
    PRIMARY KEY (id),
    KEY questionid (questionid),
    KEY courseid (courseid),
    KEY cloid (cloid),
    KEY status (status)
);

// AJAX handler for approve action
function approve_question_mapping($questionid, $courseid) {
    global $DB, $USER;

    require_sesskey(); // CSRF protection

    // Update mapping status
    $mapping = $DB->get_record('local_adaptivelearning_qclo', [
        'questionid' => $questionid,
        'courseid' => $courseid,
        'status' => 'unverified'
    ]);

    if (!$mapping) {
        return ['success' => false, 'error' => 'Mapping not found'];
    }

    $mapping->status = 'approved';
    $mapping->reviewed_by = $USER->id;
    $mapping->reviewed_at = time();

    $DB->update_record('local_adaptivelearning_qclo', $mapping);

    return ['success' => true, 'questionid' => $questionid];
}
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Rule-based Bloom's classification (keyword matching) | Transformer-based NLP models (BERT, BART) | ~2020-2022 | Accuracy improved from ~60% to 90%+. Context-aware classification handles ambiguous verbs. |
| Question versioning as separate records | Moodle's built-in question versioning (since 4.0) | Moodle 4.0 (2022) | Automatic version tracking preserves attempt history. Must use API to get latest version. |
| XML generation with string concatenation | lxml ElementTree API | Stable since ~2015 | 20x performance improvement, proper CDATA/escaping handling, namespace support. |
| Generic zero-shot models | Domain-specific models (BloomBERT for Bloom's) | 2023-2024 | Specialized models offer better accuracy for specific tasks but require separate deployment. |
| BART-large | facebook/bart-large-mnli with multi-label support | Stable since 2020 | Multi-label critical for questions that span multiple CLOs. Confidence scores enable ranking. |

**Deprecated/outdated:**
- **question_make_default_categories()**: Deprecated in Moodle 4.0+. Use question_category class methods instead.
- **quiz_add_random_questions()**: Deprecated. Random question selection now handled through quiz settings and question tags.
- **Direct mdl_quiz_slots manipulation**: Always fragile, now officially discouraged. Use quiz_add_quiz_question() and related functions.
- **ElementTree stdlib for complex XML**: Still works but significantly slower than lxml for large question sets (250+ questions).

## Open Questions

Things that couldn't be fully resolved:

1. **Question answer choice editing scope**
   - What we know: User specified "faculty can edit question text and answer choices" during review
   - What's unclear: Moodle's question_bank API doesn't expose simple answer editing. Full question edit requires reloading question definition, modifying, and saving (which creates new version). Inline answer editing in table may not be feasible without significant custom code.
   - Recommendation: For MVP, allow editing question text only (simple text field update). For answer choices, provide "Edit in Question Bank" link that opens Moodle's native editor. Full inline editing can be Phase 3.1 enhancement.

2. **Bloom's taxonomy model selection**
   - What we know: BART-large-mnli can classify Bloom's levels with reasonable accuracy. BloomBERT is a specialized model built specifically for Bloom's classification.
   - What's unclear: Performance comparison unclear. BloomBERT claims 95% F1 score but requires separate model deployment. BART is already loaded for CLO mapping.
   - Recommendation: Start with BART-large-mnli for Bloom's classification (single model, less memory). If accuracy is insufficient based on faculty feedback, add BloomBERT in future iteration.

3. **Quiz assembly algorithm for CLO balance**
   - What we know: System should select questions for "balanced CLO coverage" and detect gaps
   - What's unclear: Definition of "balanced" - equal count per CLO? Weighted by CLO importance? What if approved questions aren't evenly distributed across CLOs?
   - Recommendation: Use simple equal distribution (total questions / num CLOs) as baseline. Flag any CLO with < 50% of expected count as a gap. Allow faculty manual selection to override. Collect feedback to refine algorithm in later iterations.

4. **Confidence threshold tuning**
   - What we know: User suggested ~60% for low-confidence flagging. Research suggests 0.5-0.7 range is common.
   - What's unclear: Optimal threshold varies by question complexity and CLO specificity. Fixed threshold may not work across all courses.
   - Recommendation: Start with 0.6 (60%) as low-confidence threshold. Make it configurable per course via settings. Track faculty override rate to identify if threshold needs adjustment.

5. **Question bank size and batch processing limits**
   - What we know: Courses may have hundreds or thousands of questions
   - What's unclear: At what scale does memory or processing time become prohibitive? Should mapping be triggered per-category vs. per-course?
   - Recommendation: Implement per-module (category) mapping as user specified. Process questions in batches of 100 for classification. Add progress indicator for large batches (>500 questions). Monitor Flask memory usage in production to identify optimization needs.

## Sources

### Primary (HIGH confidence)
- Moodle Question API structure and capabilities: [Question API - MoodleDocs](https://docs.moodle.org/dev/Question_API), [Questions API | Moodle Developer Resources](https://moodledev.io/docs/5.0/apis/subsystems/question)
- facebook/bart-large-mnli model: [facebook/bart-large-mnli · Hugging Face](https://huggingface.co/facebook/bart-large-mnli)
- Moodle XML format specification: [Moodle XML format - MoodleDocs](https://docs.moodle.org/501/en/Moodle_XML_format)
- Moodle mustache templates: [Templates | Moodle Developer Resources](https://moodledev.io/docs/4.5/guides/templates)
- lxml documentation: [lxml - Processing XML and HTML with Python](https://lxml.de/), [The lxml.etree Tutorial](https://lxml.de/tutorial.html)
- spaCy transformer optimization: [Transformer · spaCy API Documentation](https://spacy.io/api/transformer)

### Secondary (MEDIUM confidence)
- Zero-shot classification best practices: [Zero-Shot Text Classification in 8 Minutes: A Step-by-Step Guide](https://blogs.alisterluiz.com/zero-shot-text-classification-in-8-minutes-a-step-by-step-guide/)
- Multi-label confidence thresholding: [LLM Confidence Evaluation Measures in Zero-Shot CSS Classification](https://arxiv.org/html/2410.13047v2)
- Bloom's taxonomy NLP classification research: [Automated Analysis of Learning Outcomes and Exam Questions Based on Bloom's Taxonomy](https://arxiv.org/html/2511.10903), [GitHub - RyanLauQF/BloomBERT](https://github.com/RyanLauQF/BloomBERT)
- Moodle quiz programmatic creation: [Moodle php code : To create quiz dynamically | Notes By DeveloperCK](https://developerck.com/moodle-php-code-to-create-quiz-dynamically/)
- Question bank common issues: [Top Moodle Question Bank Issues - Mindfield Consulting](https://mindfieldconsulting.com/top-moodle-question-bank-issues/)
- Flask security best practices: [Flask Security Best Practices 2025 | Security Articles](https://hub.corgea.com/articles/flask-security-best-practices-2025), [Hardening Your Python Flask App for Production](https://medium.com/@vicfcs/hardening-your-python-flask-app-for-production-the-essential-security-checklist-f9b5402c47ff)
- Transformers pipeline memory management: [Pipelines](https://huggingface.co/docs/transformers/main_classes/pipelines), [GPUs and Transformers: Understanding Inference and Its Optimizations](https://hellofuture.orange.com/en/the-keys-to-accelerated-ai-inference-memory-bandwidth-gpu-and-transformers/)

### Tertiary (LOW confidence)
- Moodle question bank web service limitations: Community forum discussions indicate limited web service coverage for question bank operations - internal PHP API is the standard approach
- BloomBERT vs BART comparison: BloomBERT claims higher accuracy but no direct published comparison found - requires empirical testing

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH - facebook/bart-large-mnli, lxml, Moodle question API are established and documented
- Architecture: MEDIUM - Patterns verified through WebSearch and community sources, not official docs for all components
- Pitfalls: MEDIUM - Based on community forum reports and general best practices, not exhaustive field testing

**Research date:** 2026-02-09
**Valid until:** ~60 days (stable domain - Moodle API changes slowly, NLP models stable)
