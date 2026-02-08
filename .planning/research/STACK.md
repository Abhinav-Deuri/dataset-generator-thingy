# Technology Stack

**Project:** Moodle Adaptive Learning Plugin with Engagement Tracking
**Researched:** 2026-02-08
**Scope:** Milestone - Engagement pipeline, assessment generation, faculty dashboard

## Executive Summary

This stack extends the existing Flask + spaCy + HuggingFace system with a Moodle local plugin for UI/event capture, engagement data collection via Moodle Web Services, and faculty analytics. The architecture keeps Python ML/NLP in Flask while adding a PHP local plugin for Moodle-side functionality.

## Recommended Stack

### Moodle Plugin Layer

| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| **local_* plugin** | Moodle 5.0+ | Plugin type for engagement tracking | Local plugins provide site-wide functionality without sidebar UI constraints. Can add custom pages, observers, and admin settings. Preferred over block plugins for analytics/admin features. |
| **PHP** | 8.2-8.4 | Plugin implementation language | Moodle 5.0/5.1 requires PHP 8.2+ (8.3 recommended). Only 64-bit PHP supported. |
| **Moodle Events API** | Core API | Event observers for completion tracking | Observer pattern via `db/events.php` allows listening to `\core\event\course_module_completed`, `\core\event\user_loggedin`, etc. without modifying core. |
| **Mustache** | Core (Moodle) | Template engine for UI | Moodle's built-in templating (since 3.x). Use for faculty dashboard pages. Templates in `templates/*.mustache`, rendered via `render_from_template()`. |
| **Chart.js** | 3.8.0 (Moodle core) | Dashboard visualizations | Bundled with Moodle core. Use via Moodle's Charts API for pie/bar/line charts. Available at Site admin > Development > Third party libraries. |

### Backend Extension (Python/Flask)

| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| **Flask** | (existing) | REST API backend | Already in place for CLO extraction/mapping. Extend with new endpoints for engagement data ingestion and assessment generation. |
| **SQLAlchemy + SQLite** | (existing) | ORM and database | Already configured. Add tables: `Engagement`, `Assessment`, `Question`. SQLite sufficient for prototype; migrate to PostgreSQL for production scale. |
| **requests** | 2.31+ | Moodle API client | Already used in `manager.py`. Extend MoodleActivityManager for engagement data polling. |

### Moodle Integration APIs

| API Function | Version | Purpose | When to Use |
|--------------|---------|---------|-------------|
| **core_completion_get_activities_completion_status** | Core WS | Activity completion data | Fetch completion status for all activities in a course. Primary engagement metric. |
| **core_course_get_courses** | Core WS | Course metadata | Get course details for dashboard context. Already in use. |
| **core_enrol_get_enrolled_users** | Core WS | Student enrollment data | Get list of enrolled students per course for engagement tracking. |
| **gradereport_user_get_grade_items** | Core WS | Grade data | Fetch performance metrics for adaptive recommendations. |
| **logstore_standard (via report_log_get_log_records)** | Core WS | Raw log data | Access to mdl_logstore_standard_log table for detailed engagement (views, clicks). Use sparingly due to size. |
| **core_competency_list_course_competencies** | Core WS | CLO (competency) assignments | Already in use via MoodleCLOManager. Link assessments to competencies. |

### Assessment Generation

| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| **HuggingFace Transformers** | (existing) | Question generation models | Extend existing pipeline with question generation models (e.g., `valhalla/t5-base-qg-hl`, `potsawee/t5-large-generation-squad-QuestionAnswer`). |
| **quiz_add_instance** | Moodle lib | Quiz creation function | PHP function in `mod/quiz/lib.php`. Call from Moodle plugin to create quiz instances. NOT available via web service—requires plugin-side implementation. |
| **quiz_add_quiz_question** | Moodle lib | Question-to-quiz linking | PHP function in `mod/quiz/locallib.php`. Links questions from question bank to quiz. |
| **Question XML format** | Moodle standard | Question import format | Generate Moodle XML from Flask, POST to plugin, import via `question_format_xml`. Standard approach for bulk question creation. |

### Dashboard & Frontend

| Technology | Version | Purpose | Why |
|------------|---------|---------|-----|
| **Moodle Mustache templates** | Core | Faculty dashboard pages | Use `templates/dashboard.mustache`, `templates/engagement_table.mustache` for UI. Rendered server-side in plugin. |
| **Moodle AMD/ESM modules** | Core (ESM preferred) | Interactive JavaScript | For chart interactivity, AJAX data refresh. Place in `amd/src/*.js`, build with `grunt`. ESM format required for Moodle 3.10+. |
| **Bootstrap 5** | Core (via Boost theme) | Responsive layout | Moodle Boost theme provides Bootstrap 5. Use standard classes for responsive tables, cards, modals. |
| **Moodle Charts API** | Core | Data visualization wrapper | Use `core/chart_builder` interface for Chart.js charts. Supports pie, bar, line, doughnut. |

### Development Tools

| Tool | Version | Purpose | When to Use |
|------|---------|---------|-------------|
| **moodle-plugin-ci** | Latest | CI/CD for plugin | Runs Behat, PHPUnit, lints PHP/JS/Mustache. Essential for quality assurance. |
| **grunt** | Core tool | JavaScript builder | Minifies AMD/ESM modules from `amd/src/` to `amd/build/`. Required for JS changes. |
| **Composer** | 2.x | PHP dependency management | If plugin needs external PHP libraries, vendor them in plugin dir (not Moodle root). Ship `vendor/` with plugin. |
| **phpunit** | Moodle bundled | Unit testing | Test plugin functions. Place tests in `tests/*.php`. |

## Alternatives Considered

| Category | Recommended | Alternative | Why Not |
|----------|-------------|-------------|---------|
| **Plugin type** | local_* | block_* | Blocks are sidebar widgets. Local plugins provide site-wide pages, observers, and admin tools without UI constraints. |
| **Dashboard location** | Local plugin custom page | Separate React SPA | External SPA requires separate auth, deployment. Moodle-native approach uses existing auth, permissions, theme. Simpler for faculty users. |
| **Engagement data source** | Web service APIs (core_completion_*, logstore) | Direct DB queries | Direct DB access breaks Moodle's API contract, risks SQL injection, bypasses permissions. Web services enforce security. |
| **Assessment creation** | Generate XML, import via plugin | External quiz tool | External tool requires LTI integration, separate user management. Native Moodle quizzes integrate with gradebook, competencies, completion. |
| **Template engine** | Mustache (core) | Twig, Blade | Mustache is Moodle standard. Using alternatives requires bundling, breaks theme compatibility. |
| **Charting** | Chart.js (bundled) | D3.js, Plotly | Chart.js is already in Moodle core (3.8.0). No additional dependencies. D3 requires bundling, increases plugin size. |

## Plugin Structure

Standard Moodle local plugin structure for `local_adaptivelearning`:

```
local/adaptivelearning/
├── version.php                    # Plugin version, dependencies
├── lang/
│   └── en/
│       └── local_adaptivelearning.php  # Language strings
├── db/
│   ├── events.php                 # Event observers (completion, login)
│   ├── access.php                 # Capabilities
│   ├── install.xml                # Database schema
│   └── upgrade.php                # Upgrade scripts
├── classes/
│   ├── event/
│   │   └── observer.php           # Event handler class
│   ├── external/                  # Web service definitions (if exposing APIs)
│   ├── output/
│   │   ├── dashboard.php          # Renderable for dashboard
│   │   └── renderer.php           # Renderer class
│   └── task/
│       └── sync_engagement.php    # Scheduled task for data sync
├── templates/
│   ├── dashboard.mustache         # Faculty dashboard UI
│   └── engagement_table.mustache  # Engagement data table
├── amd/
│   └── src/
│       └── dashboard.js           # Dashboard interactivity (ESM)
├── settings.php                   # Admin settings page
├── lib.php                        # Core functions (keep minimal)
├── index.php                      # Dashboard entry point
└── styles.css                     # Custom CSS
```

## Moodle Web Service Setup

**Required web service functions to enable:**

```
# Completion & Engagement
core_completion_get_activities_completion_status
core_completion_get_course_completion_status
report_log_get_log_records

# Course & User Data
core_course_get_courses
core_enrol_get_enrolled_users
core_user_get_users

# Grades & Performance
gradereport_user_get_grade_items
core_grades_get_grades

# Competencies (CLOs)
core_competency_list_course_competencies
core_competency_read_competency

# Activities
mod_assign_get_assignments
mod_quiz_get_quizzes_by_courses
```

**Configuration steps:**
1. Site admin > Plugins > Web services > Overview
2. Enable web services, REST protocol
3. Create custom service "Adaptive Learning API"
4. Add functions above to service
5. Create role "Adaptive Learning System" with capabilities
6. Generate token for Flask backend

## Flask Backend Extensions

**New endpoints needed:**

```python
# Engagement data collection
POST /api/courses/<course_id>/sync-engagement
  - Calls Moodle web services
  - Stores in Engagement table
  - Returns summary stats

# Assessment generation
POST /api/courses/<course_id>/generate-assessment
  - Input: CLO IDs, difficulty, count
  - Calls HuggingFace question generation
  - Returns Moodle XML or JSON

# Dashboard data
GET /api/courses/<course_id>/engagement-summary
  - Aggregates engagement data
  - Returns JSON for dashboard charts
```

**New SQLAlchemy models:**

```python
class Engagement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    user_id = db.Column(db.Integer)  # Moodle user ID
    activity_id = db.Column(db.Integer)  # Moodle activity ID
    completion_status = db.Column(db.Integer)  # 0=not completed, 1=completed
    time_spent = db.Column(db.Integer)  # seconds
    last_access = db.Column(db.DateTime)

class Assessment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    title = db.Column(db.String(200))
    clo_ids = db.Column(db.JSON)  # List of CLO IDs
    created_at = db.Column(db.DateTime)

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    assessment_id = db.Column(db.Integer, db.ForeignKey('assessment.id'))
    text = db.Column(db.Text)
    options = db.Column(db.JSON)  # For MCQ
    correct_answer = db.Column(db.String(200))
    difficulty = db.Column(db.String(50))
```

## Event Observer Implementation

**In `db/events.php`:**

```php
$observers = [
    [
        'eventname' => '\core\event\course_module_completed',
        'callback' => '\local_adaptivelearning\event\observer::activity_completed',
        'priority' => 0,
    ],
    [
        'eventname' => '\core\event\user_loggedin',
        'callback' => '\local_adaptivelearning\event\observer::user_loggedin',
        'priority' => 0,
    ],
];
```

**In `classes/event/observer.php`:**

```php
namespace local_adaptivelearning\event;

class observer {
    public static function activity_completed(\core\event\course_module_completed $event) {
        // Extract event data
        $userid = $event->userid;
        $courseid = $event->courseid;
        $cmid = $event->contextinstanceid;

        // Send to Flask API
        $data = [
            'user_id' => $userid,
            'course_id' => $courseid,
            'activity_id' => $cmid,
            'completion_status' => 1,
            'timestamp' => $event->timecreated,
        ];

        // POST to Flask: /api/courses/{$courseid}/sync-engagement
        self::send_to_flask($data);
    }

    private static function send_to_flask($data) {
        // Use curl or Moodle's curl wrapper
        $curl = new \curl();
        $flaskurl = get_config('local_adaptivelearning', 'flask_api_url');
        $curl->post($flaskurl . '/api/courses/' . $data['course_id'] . '/sync-engagement', $data);
    }
}
```

## Question Generation Approach

**Option 1: XML Generation in Flask (Recommended)**

1. Flask generates questions using HuggingFace
2. Formats as Moodle XML:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<quiz>
  <question type="multichoice">
    <name><text>Question 1</text></name>
    <questiontext format="html">
      <text><![CDATA[What is...?]]></text>
    </questiontext>
    <answer fraction="100">
      <text>Correct answer</text>
    </answer>
    <!-- More answers -->
  </question>
</quiz>
```
3. Moodle plugin receives XML via endpoint
4. Imports using `question_format_xml->import_questions()`

**Option 2: Direct Question Creation (More complex)**

1. Flask returns JSON question data
2. Moodle plugin creates questions via:
```php
$question = new stdClass();
$question->category = $categoryid;
$question->qtype = 'multichoice';
// ... populate fields
$DB->insert_record('question', $question);
```
3. Requires deeper Moodle Question API knowledge

**Recommendation:** Use Option 1 (XML) for standard compatibility.

## Dashboard Implementation

**Route in `index.php`:**

```php
require_once('../../config.php');
require_login();
require_capability('local/adaptivelearning:viewdashboard', context_system::instance());

$courseid = optional_param('courseid', 0, PARAM_INT);

// Fetch engagement data from Flask
$flaskurl = get_config('local_adaptivelearning', 'flask_api_url');
$curl = new curl();
$response = $curl->get($flaskurl . '/api/courses/' . $courseid . '/engagement-summary');
$data = json_decode($response);

// Prepare renderable
$output = $PAGE->get_renderer('local_adaptivelearning');
$renderable = new \local_adaptivelearning\output\dashboard($data);
echo $output->render($renderable);
```

**Template `templates/dashboard.mustache`:**

```mustache
<div class="dashboard-container">
    <h2>{{course_name}} - Engagement Dashboard</h2>

    <div class="row">
        <div class="col-md-6">
            <div class="card">
                <div class="card-body">
                    <h5>Completion Rate</h5>
                    <canvas id="completion-chart"></canvas>
                </div>
            </div>
        </div>
        <div class="col-md-6">
            <div class="card">
                <div class="card-body">
                    <h5>Activity Breakdown</h5>
                    <canvas id="activity-chart"></canvas>
                </div>
            </div>
        </div>
    </div>

    {{> local_adaptivelearning/engagement_table }}
</div>

{{#js}}
require(['local_adaptivelearning/dashboard'], function(Dashboard) {
    Dashboard.init({{{engagement_data}}});
});
{{/js}}
```

**JavaScript `amd/src/dashboard.js` (ESM format):**

```javascript
export const init = (data) => {
    // Initialize Chart.js charts
    const ctx = document.getElementById('completion-chart').getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: data.completionData,
        options: { responsive: true }
    });
};
```

## Confidence Assessment

| Component | Confidence | Reasoning |
|-----------|-----------|-----------|
| **Moodle plugin structure** | HIGH | Official documentation verified. Local plugin pattern standard for site-wide tools. |
| **Event observers** | HIGH | Events API is stable core feature. Multiple production examples found. |
| **Web service APIs** | HIGH | Functions verified in official docs. Already in use in existing `manager.py`. |
| **Mustache + Chart.js** | HIGH | Core Moodle technologies. Chart.js 3.8.0 bundled, Mustache standard since 3.x. |
| **Question XML generation** | MEDIUM | Standard approach but requires careful XML formatting. Test with imports. |
| **Quiz creation via plugin** | MEDIUM | `quiz_add_instance` is internal PHP API. Not web service exposed. Requires plugin-side implementation. Unit tests in Moodle core provide examples. |
| **HuggingFace question generation** | LOW | Models exist (`valhalla/t5-base-qg-hl`) but untested for Moodle context. May need fine-tuning or prompt engineering. |

## Installation & Dependencies

**Moodle plugin installation:**

```bash
# Copy plugin to Moodle
cp -r local_adaptivelearning /path/to/moodle/local/

# Visit Moodle admin to trigger install
# Site admin > Notifications

# Or via CLI
php admin/cli/upgrade.php
```

**Flask backend (extends existing):**

```bash
# No new Python packages needed
# Uses existing: Flask, SQLAlchemy, spaCy, transformers, requests

# Add question generation model (optional)
# pip install transformers[torch]
# Model will download on first use
```

**Moodle web service configuration:**

1. Enable web services (Site admin > Advanced features)
2. Create external service "Adaptive Learning"
3. Add required functions (see Web Service Setup above)
4. Create token, add to Flask environment:
   ```bash
   export MOODLE_URL=https://moodle.example.com
   export MOODLE_TOKEN=abc123...
   ```

## PHP Standards & Compatibility

| Standard | Requirement | Verification |
|----------|-------------|--------------|
| **PHP version** | 8.2-8.4 (64-bit only) | Moodle 5.0/5.1 requirement. Test on 8.3. |
| **Coding style** | Moodle coding style | Run `php admin/tool/phpcs/cli/check_file.php` |
| **Autoloading** | PSR-4 via classes/ | Classes in `classes/` namespace `local_adaptivelearning` |
| **Security** | `defined('MOODLE_INTERNAL') \|\| die();` | Add to all PHP files except entry points |
| **Capabilities** | Define in db/access.php | `local/adaptivelearning:viewdashboard`, `local/adaptivelearning:managesettings` |

## Performance Considerations

| Concern | Recommendation |
|---------|---------------|
| **Event observer overhead** | Keep observer functions lightweight. Queue data to Flask asynchronously. Don't block event processing. |
| **Web service calls from plugin** | Use Moodle's scheduled tasks (`classes/task/sync_engagement.php`) for bulk data sync. Don't sync on every page load. |
| **Flask API response time** | Cache engagement summaries. Regenerate on scheduled task, not on dashboard request. |
| **Question generation latency** | Generate questions asynchronously (background task). HuggingFace inference can take 5-30s per question. |
| **Chart rendering** | Use Chart.js progressive rendering. Load data via AJAX after page render for large datasets. |

## Security Considerations

| Risk | Mitigation |
|------|------------|
| **Flask API exposure** | Use HTTPS. Add API key authentication. Validate Moodle token on each request. |
| **Moodle capabilities** | Enforce `local/adaptivelearning:viewdashboard` capability on dashboard page. Check course-level permissions. |
| **Event data privacy** | Strip PII before sending to Flask. Store user IDs only, not names/emails. |
| **SQL injection (plugin)** | Use Moodle's `$DB->` methods, never raw SQL. All params via `PARAM_*` constants. |
| **XSS in templates** | Mustache auto-escapes. Use `{{{variable}}}` only for trusted HTML. |

## Known Limitations

| Limitation | Workaround |
|------------|------------|
| **No web service for quiz creation** | Implement quiz creation in plugin PHP code. Flask generates data, plugin creates quiz. |
| **Logstore table size** | Use completion API as primary source. Query logstore only for detailed analytics, with pagination. |
| **Composer dependencies** | Ship `vendor/` with plugin. Moodle doesn't support global Composer. |
| **External API dependency** | Plugin won't work without Flask backend. Add graceful degradation or offline mode. |
| **Question generation quality** | Fine-tune HuggingFace models on educational content. Start with manual review workflow. |

## Migration Path (Future)

| Component | Current | Future Production |
|-----------|---------|-------------------|
| **Database** | SQLite | PostgreSQL or MySQL (Moodle DB can share instance) |
| **Flask hosting** | Dev server | Gunicorn + Nginx, Docker container |
| **Moodle version** | 5.0/5.1 | Track LTS releases (4.5 LTS until 2028) |
| **ML predictions** | N/A (future milestone) | Azure ML integration (not in current scope) |
| **Authentication** | Moodle token | OAuth2 or JWT for better security |

## Development Workflow

```mermaid
graph LR
    A[Faculty uploads syllabus] --> B[CLO extraction Flask]
    B --> C[Store in SQLite]
    C --> D[Display in Moodle for verification]
    D --> E[Student activity in Moodle]
    E --> F[Event observer fires]
    F --> G[Send to Flask API]
    G --> H[Store engagement data]
    H --> I[Faculty views dashboard]
    I --> J[Dashboard fetches from Flask]
    J --> K[Render with Chart.js]
```

## Sources

- [Moodle Developer Resources - Local Plugins](https://docs.moodle.org/dev/Local_plugins) (HIGH confidence)
- [Moodle Developer Resources - Activity Completion API](https://moodledev.io/docs/5.2/apis/core/activitycompletion) (HIGH confidence)
- [Moodle Developer Resources - Events API](https://docs.moodle.org/dev/Events_API) (HIGH confidence)
- [Moodle Developer Resources - Web Service API Functions](https://docs.moodle.org/dev/Web_service_API_functions) (HIGH confidence)
- [Moodle Developer Resources - Templates](https://docs.moodle.org/dev/Templates) (HIGH confidence)
- [Moodle Developer Resources - PHP Standards](https://moodledev.io/general/development/policies/php) (HIGH confidence)
- [Moodle Developer Resources - Moodle 5.0 Release](https://moodledev.io/general/releases/5.0) (HIGH confidence)
- [Moodle Developer Resources - Moodle 5.1 Release](https://moodledev.io/general/releases/5.1) (HIGH confidence)
- [Moodle Developer Resources - JavaScript Modules](https://moodledev.io/docs/4.4/guides/javascript/modules) (HIGH confidence)
- [Moodle Tracker - Chart.js Upgrade](https://tracker.moodle.org/browse/MDL-71708) (MEDIUM confidence)
- [GitHub - mrcinv/moodle_api.py](https://github.com/mrcinv/moodle_api.py) (MEDIUM confidence - community library)
- [GitHub - Ogbuchi-Ikechukwu/MoodleFlaskAPI](https://github.com/Ogbuchi-Ikechukwu/MoodleFlaskAPI) (MEDIUM confidence - reference implementation)
- [Moodle Forums - Quiz Creation Programmatically](https://developerck.com/moodle-php-code-to-create-quiz-dynamically/) (LOW confidence - blog post, requires verification)
- [Moodle Plugins - Generative AI Question Bank](https://moodle.org/plugins/qbank_genai) (MEDIUM confidence - demonstrates feasibility)
- [Moodle Forums - Event Listener Tutorial](https://blog.ldtalentwork.com/2021/11/08/how-to-create-a-moodle-event-listener-as-a-local-plug-in/) (MEDIUM confidence - tutorial)
