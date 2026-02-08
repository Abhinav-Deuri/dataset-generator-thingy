# Domain Pitfalls: Moodle Adaptive Learning Plugin with Engagement Tracking

**Domain:** Moodle plugin development + Learning analytics + External data pipeline
**Researched:** 2026-02-08
**Confidence:** MEDIUM-HIGH

## Critical Pitfalls

Mistakes that cause rewrites or major issues.

### Pitfall 1: Moodle Plugin Version Incompatibility After Core Upgrades

**What goes wrong:** Plugin breaks during Moodle core upgrades because version constraints not properly declared or deprecated APIs used. Moodle 5.0+ introduces breaking changes to core systems, plugin APIs, and legacy feature removal.

**Why it happens:** Developers don't properly declare version compatibility in version.php, use deprecated APIs without checking Moodle version, or don't test against upcoming Moodle releases.

**Consequences:**
- Plugin becomes unusable after university IT upgrades Moodle instance
- Event observers stop firing, breaking engagement data collection
- Web service API calls fail silently
- Faculty dashboard shows stale or missing data

**Prevention:**
1. Declare explicit version constraints in version.php: `$plugin->requires = 2024042200;` (Moodle 4.x minimum)
2. Test plugin against Moodle 5.1 LTS (releasing October 2026) NOW before production deployment
3. Avoid deprecated APIs - check [Moodle Plugin Validation](https://docs.moodle.org/dev/Plugin_validation) for breaking changes
4. Subscribe to Moodle deprecation notices for your target version range
5. Plan migration path: Organizations are skipping Moodle 5.0 and upgrading directly to 5.1 in mid-2026 due to stability concerns

**Detection:**
- Plugin validation CI fails with deprecation warnings
- `core_plugin_manager::get_plugin_info()` returns "incompatible" status
- Error logs show "method does not exist" or "class not found" after upgrade
- Moodle site administration shows red warning icons next to plugin name

**Phase mapping:** Phase 1 (PHP plugin scaffolding) must establish version compatibility strategy early.

**Sources:**
- [Moodle Plugin Version Compatibility](https://moodle.org/mod/forum/discuss.php?d=431201)
- [Moodle 5.0 Upgrade Issues](https://support.openlms.net/hc/en-us/articles/21405723422876-Skipping-Moodle-5-0-and-Preparing-for-a-Direct-Upgrade-to-5-1)
- [Moodle Plugin Validation](https://docs.moodle.org/dev/Plugin_validation)

---

### Pitfall 2: Event Observer Cannot Modify Data or Interrupt Event Flow

**What goes wrong:** Developer writes event observer that tries to modify completion event data, redirect users, or return values to affect the event flow - but Moodle event observers are one-way communication channels that cannot interrupt dispatching.

**Why it happens:** Misunderstanding of Moodle Events API design philosophy. Coming from callback/hook patterns in other frameworks where observers can affect flow.

**Consequences:**
- Observer code executes but changes have no effect
- Cannot prevent completion event from firing
- Cannot enrich event data before it's logged
- Engagement tracking may miss critical context that should've been added

**Prevention:**
1. Treat observers as "background processes" - listen and react, don't modify
2. If you need to change flow, use callbacks instead (where available) or implement logic BEFORE the event fires
3. Store additional context in separate database tables, keyed by event IDs
4. Don't put UI interactions (redirects, page rendering) in observers - they won't work
5. Document clearly: observers are for side effects (logging, notifications, external API calls), not control flow

**Detection:**
- Event data doesn't reflect changes made in observer
- Redirects in observer code have no effect
- Error logs show "Cannot redirect during event processing"
- Return values from observer functions are ignored

**Phase mapping:** Phase 2 (engagement data pipeline) - critical to understand this constraint when designing completion event hooks.

**Sources:**
- [Moodle Events API](https://docs.moodle.org/dev/Events_API)
- [Event Observer Constraints](https://developerck.com/customizing-core-features-in-moodle-through-events-and-callbacks/)

---

### Pitfall 3: No Authentication on Flask API Exposes Engagement Data to Network Attacks

**What goes wrong:** Flask API accepts requests from any source without authentication. In university network environments, this means any student, faculty member, or attacker on the network can read/modify engagement data, CLO mappings, and assessment content.

**Why it happens:** Development pattern of "trusted network" assumption. Existing codebase has no auth layer (`CONCERNS.md` line 152-155), assuming deployment behind firewall. But university networks are not homogeneous trust zones.

**Consequences:**
- FERPA violation: Student engagement data exposed without access control
- Data manipulation: Malicious actors can POST fake engagement events
- Assessment theft: Auto-generated quiz content can be scraped before deployment
- Compliance failure: Cannot certify FERPA/GDPR compliance without authentication
- Production deployment blocked by university IT security review

**Prevention:**
1. Implement token-based authentication using Flask-Security-Too or Flask-JWT-Extended
2. Moodle plugin generates unique API token per Moodle user, stored in Moodle user preferences
3. Flask validates token on every request: `Authorization: Bearer <token>`
4. Use HTTPS with proper TLS certificates (existing code has `verify=False`, fix immediately)
5. Implement role-based access: students see only their own data, faculty see course data, admin sees all
6. Add rate limiting with Flask-Limiter to prevent API abuse
7. Log all API access with user identity for audit trail

**Detection:**
- University IT security review flags lack of authentication
- Penetration testing shows unrestricted access to student data
- Compliance audit fails FERPA requirements
- Network monitoring shows unauthorized API access patterns

**Phase mapping:** Phase 1 (API security hardening) - must be addressed BEFORE any pilot deployment with real student data.

**Sources:**
- [Flask Security Best Practices 2025](https://hub.corgea.com/articles/flask-security-best-practices-2025)
- [RESTful Authentication with Flask](https://blog.miguelgrinberg.com/post/restful-authentication-with-flask)
- [FERPA Compliance for Educational APIs](https://secureprivacy.ai/blog/student-data-privacy-governance)
- [Privacy by Design in Education Analytics 2026](https://medium.com/@caseymillermarketer/privacy-by-design-navigating-ferpa-and-gdpr-in-2026-education-analytics-06f27fcded97)

---

### Pitfall 4: SQLite Write Concurrency Bottleneck Under Engagement Event Load

**What goes wrong:** Engagement events (logins, completions, PDF downloads) fire frequently during class sessions. SQLite uses file-level locks, allowing only ONE write at a time. When 30+ students complete modules simultaneously, database lock timeouts cause lost events.

**Why it happens:** Existing codebase uses SQLite for development convenience (STACK.md). But engagement tracking is write-heavy during peak usage. SQLite's single-writer limitation becomes critical bottleneck.

**Consequences:**
- Lost engagement events during peak load (start of class, exam periods)
- "Database is locked" errors in Flask logs
- Incomplete engagement data undermines analytics accuracy
- Faculty dashboard shows artificially low engagement metrics
- ML training data has gaps that skew predictions

**Prevention:**
1. Migrate to PostgreSQL BEFORE pilot deployment with real classes
2. If SQLite required temporarily: Implement write queue with retry logic
3. Use WAL mode: `PRAGMA journal_mode=WAL;` (allows concurrent reads during writes)
4. Batch write operations: Buffer events for 5-10 seconds, write as transaction
5. Set aggressive timeout: `timeout=30` in database connection string
6. Monitor lock contention: Log slow queries and timeout errors

**When to migrate:**
- Development/testing: SQLite OK for < 5 concurrent users
- Pilot deployment: PostgreSQL required if class size > 20 students
- Production: PostgreSQL mandatory for multi-course deployment

**Detection:**
- Flask logs show "sqlite3.OperationalError: database is locked"
- API responses slow down during peak usage (>500ms for simple writes)
- Event count discrepancies: fewer events logged than Moodle completion logs show
- Database file size grows but event count doesn't match

**Phase mapping:** Phase 2 (engagement data pipeline) - plan migration path. Phase 4 (faculty dashboard) - performance testing will reveal bottleneck if not addressed.

**Sources:**
- [SQLite Production Scaling Limits](https://yyhh.org/blog/2026/01/sqlite-in-production-not-so-fast-for-complex-queries/)
- [SQLite Write Concurrency](https://www.slingacademy.com/article/sqlite-scalability-limitations-and-workarounds/)
- [SQLite vs PostgreSQL for Multi-Writer Workloads](https://lobste.rs/s/fxkk7v/why_does_sqlite_production_have_such_bad)

---

### Pitfall 5: Moodle Web Service API Has No Built-In Rate Limiting

**What goes wrong:** Flask backend makes hundreds of Moodle API calls when syncing engagement data for large courses (200+ students, 50+ activities). Moodle server gets overwhelmed, returns HTTP 503 errors, or university IT throttles the API at infrastructure level, breaking the data pipeline.

**Why it happens:** Moodle core does not implement default rate limits on web service APIs. Rate limiting must be added via third-party plugins or reverse proxy configuration. Most institutions don't configure this until abuse occurs.

**Consequences:**
- Bulk operations fail mid-execution, leaving partial data
- University IT contacts project team about "API abuse"
- Engagement data collection stops until rate limit investigation resolved
- Manual intervention required to resume data sync
- Relationship damage with IT department

**Prevention:**
1. Implement client-side rate limiting: Max 10 requests/second to Moodle API
2. Add exponential backoff on 429/503 responses: Retry after 1s, 2s, 4s, 8s
3. Batch API calls where possible: Use `core_user_get_users_by_field` instead of loop
4. Cache Moodle course structure: Don't refetch activities on every engagement event
5. Implement request queue with priority: Engagement events low priority, dashboard queries high priority
6. Coordinate with university IT: Document expected API usage patterns, get approval for load testing
7. Monitor API response times: Alert if average response time exceeds 200ms

**Rate limit negotiation with IT:**
- Research pilot: 100-500 requests/hour
- Single course (50 students): 1000-5000 requests/hour
- Multi-course deployment: Negotiate dedicated API quota

**Detection:**
- HTTP 429 "Too Many Requests" or 503 "Service Unavailable" from Moodle
- API response times spike above 500ms
- Moodle admin receives alerts about high API usage
- Existing code in CONCERNS.md (line 69-73) already flags lack of rate limiting

**Phase mapping:** Phase 2 (engagement pipeline) - implement rate limiting BEFORE bulk operations. Phase 3 (assessment generation) - content extraction can trigger many API calls.

**Sources:**
- [Moodle API Rate Limits Discussion](https://moodle.org/mod/forum/discuss.php?d=344332)
- [Moodle Web Services FAQ](https://docs.moodle.org/501/en/Web_services_FAQ)
- [API Rate Limiting Best Practices 2026](https://www.levo.ai/resources/blogs/api-rate-limiting-guide-2026)

---

### Pitfall 6: Auto-Generated Assessment Questions Lack Validation for Accuracy and Bias

**What goes wrong:** AI-powered question generation from module content produces plausible-looking questions that are factually incorrect, ambiguous, culturally biased, or test trivial knowledge instead of CLO-aligned learning outcomes.

**Why it happens:** LLMs generate statistically probable text, not verified knowledge. Without human review and validation workflows, bad questions slip into quizzes. Subjective question assessment is particularly challenging for automated systems.

**Consequences:**
- Students confused by incorrect or ambiguous questions
- Faculty credibility damaged when auto-generated quiz contains errors
- Bloom's taxonomy level misalignment: Generated questions are all "remember" level, not "analyze" or "evaluate"
- Bias issues: Generated questions reflect training data biases (cultural, linguistic, demographic)
- FERPA concerns: Generated questions may inadvertently reference specific students or situations

**Prevention:**
1. NEVER deploy auto-generated questions directly to students - require faculty review step
2. Implement question quality scoring: Clarity, difficulty, CLO alignment
3. Use smaller, specialized models OR chain prompts: Extract concepts → Generate question → Validate answer
4. Show confidence scores to faculty during review: Questions with low confidence flagged for manual revision
5. Implement feedback loop: Faculty can mark questions as "poor quality" to improve generation
6. For subjective questions: Use multiple-choice format with distractor validation
7. Limit generation to lower Bloom's levels initially (remember, understand) until validation workflow proven

**OpenAI Assistants API deprecation note:** The existing Moodle plugin for AI question generation uses OpenAI Assistants API, which will be deprecated in August 2026. Migration to Chat Completions API required.

**Detection:**
- Faculty report incorrect or confusing questions during review
- Student complaints about quiz quality
- Generated questions all have same structure/difficulty
- Manual quality audit shows >20% of questions need revision
- Bloom's taxonomy distribution skewed toward lower levels

**Phase mapping:** Phase 3 (assessment generation) - critical to design validation workflow from start. Faculty review is not optional feature, it's required control.

**Sources:**
- [AI Quiz Generation Accuracy Issues](https://www.sciencedirect.com/science/article/abs/pii/S1389041721000826)
- [Automatic Question Generation Challenges](https://link.springer.com/article/10.1186/s41039-021-00151-1)
- [Moodle AI Question Generator Plugin](https://moodle.org/plugins/qbank_genai)
- [OpenAI Assistants API Deprecation](https://moodle.org/plugins/qbank_genai)

---

### Pitfall 7: Engagement Metrics Misrepresent Actual Learning

**What goes wrong:** Dashboard shows "high engagement" based on login counts, time-on-page, and completion rates - but students are gaming metrics (leaving tabs open) or low-quality engagement (clicking through without reading). Faculty makes intervention decisions based on misleading data.

**Why it happens:** Measuring what's easy (logins, clicks) instead of what matters (comprehension, application). Research shows that "login frequency and post counts" are narrow slices of learning activity that can be misleading.

**Consequences:**
- False sense of security: Student marked "engaged" but failing to learn
- Missed interventions: Student struggling but metrics look fine because they're spending time
- Faculty distrust: Metrics don't align with instructor intuition, dashboard abandoned
- Research validity concerns: Published results based on flawed engagement proxies
- ML model trained on wrong features: Predicts clicks, not learning outcomes

**Prevention:**
1. Track quality indicators, not just quantity:
   - PDF scroll depth (not just open/close)
   - Quiz attempt patterns (multiple attempts on hard questions = learning)
   - Time between attempts (spaced practice indicator)
   - Resource access timing (just before deadline = cramming)
2. Provide context in dashboard: "Student A: 20 logins, avg 2 min each - possible gaming"
3. Combine behavioral + performance metrics: Engagement alone is insufficient
4. Implement anomaly detection: Flag suspicious patterns (24-hour sessions, instant completions)
5. Educate faculty on metric limitations: Dashboard includes interpretation guidance
6. Use predictive analytics carefully: Multiple data sources required, not engagement alone

**Dashboard design principles:**
- Show trends over time, not point-in-time snapshots
- Compare to course baseline: "Above/below average engagement"
- Flag low-quality engagement patterns with warning icons
- Provide drill-down to raw event logs for verification

**Detection:**
- Faculty report metric discrepancies: "Dashboard says engaged but student clearly isn't"
- Student completion times impossibly fast (30-page PDF opened for 5 seconds)
- Engagement metrics uncorrelated with grade outcomes in post-analysis
- Research findings don't replicate when validated against external measures

**Phase mapping:** Phase 4 (faculty dashboard) - critical to design metric interpretation guidance. Phase 5+ (ML predictions) - validate features against ground truth outcomes.

**Sources:**
- [Tracking Student Engagement: Complex and Contested](https://www.timeshighereducation.com/news/tracking-student-engagement-data-complex-and-contested)
- [Learning Analytics Methods and Challenges](https://files.eric.ed.gov/fulltext/EJ1105911.pdf)
- [Putting Learning Back Into Learning Analytics](https://link.springer.com/article/10.1007/s11423-020-09909-8)

---

## Moderate Pitfalls

Mistakes that cause delays or technical debt.

### Pitfall 8: Plugin File Permissions Error After Installation

**What goes wrong:** After installing plugin in Moodle, attempting to create plugin instances results in "A file permissions error has occurred." Moodle web server cannot write to plugin directories.

**Why it happens:** Moodle requires specific file ownership and permissions (typically www-data:www-data with 755 for directories, 644 for files). Plugin uploaded with incorrect permissions.

**Prevention:**
1. Document installation instructions with correct permission commands:
   ```bash
   chown -R www-data:www-data /var/www/moodle/local/adaptive_learning
   chmod -R 755 /var/www/moodle/local/adaptive_learning
   ```
2. Provide installation script that sets permissions automatically
3. Test installation on fresh Moodle instance before release
4. Add permission check to plugin's `db/upgrade.php`

**Detection:**
- Error message: "A file permissions error has occurred"
- Moodle logs show "Permission denied" when accessing plugin files
- Plugin visible in admin interface but cannot be instantiated

**Phase mapping:** Phase 1 (PHP plugin scaffolding) - test installation procedure early.

**Sources:**
- [Moodle Plugin Common Mistakes](https://moodle.org/mod/forum/discuss.php?d=371251)

---

### Pitfall 9: Using Wrong Plugin Type (local vs admin tool)

**What goes wrong:** Developer creates plugin as `local` type when it should be `admin tool` type, or vice versa. This limits available API hooks and creates incorrect user expectations.

**Why it happens:** Misunderstanding of Moodle plugin type taxonomy. Local plugins are general-purpose, but specialized types (admin tool, report, quiz type) provide better integration.

**Consequences:**
- Missing API hooks that specialized types provide
- Plugin doesn't appear in expected admin menu location
- Cannot use type-specific capabilities and permissions
- Refactoring to correct type requires migration

**Prevention:**
1. For engagement tracking + dashboard: Use `local` plugin (general functionality) OR `report` plugin (if primarily reporting)
2. For assessment generation: Consider `qbank` (question bank) plugin type
3. Review plugin type decision tree: Does specialized type provide needed APIs?
4. Prototype with correct type from start - migration is painful

**Detection:**
- Plugin functionality limited by type constraints
- Community feedback: "This should be a [other type] plugin"
- Missing API access for features in roadmap

**Phase mapping:** Phase 1 (PHP plugin scaffolding) - choose correct plugin type before implementation.

**Sources:**
- [Moodle Plugin Types](https://docs.moodle.org/dev/Plugin_types)
- [Common Plugin Development Mistakes](https://arbisoft.com/blogs/building-custom-moodle-plugins-a-step-by-step-guide-for-php-developers)

---

### Pitfall 10: Hardcoded Moodle URLs in Plugin Code

**What goes wrong:** Plugin contains hardcoded references to specific Moodle URLs (like `https://siu-moodle.edu/`) instead of using Moodle's URL API functions. Plugin breaks when deployed to different institutions or when Moodle is moved to new domain.

**Why it happens:** Development against single instance, testing with absolute URLs for convenience.

**Consequences:**
- Plugin works in development but breaks in production
- Cannot distribute plugin to other institutions
- URL changes require code modifications

**Prevention:**
1. Always use Moodle's URL API: `new moodle_url('/local/plugin/page.php', ['id' => $id])`
2. Use `$CFG->wwwroot` for absolute URLs when needed
3. Never hardcode domains or paths
4. Code review checklist includes "No hardcoded URLs"

**Detection:**
- Plugin works locally but fails after deployment
- Links in plugin UI point to wrong domain
- Web service callbacks fail to reach Flask API

**Phase mapping:** Phase 1 (PHP plugin scaffolding) - establish URL handling patterns early.

---

### Pitfall 11: Forgetting to Register Event Observers in db/events.php

**What goes wrong:** Event observer class written and tested manually, but not registered in `db/events.php`. Observer never fires in production, engagement events silently missed.

**Why it happens:** Moodle's registration pattern requires explicit declaration. Observer code exists but Moodle doesn't know to call it.

**Consequences:**
- Engagement tracking doesn't work
- No error messages - silent failure
- Manual testing works (calling observer directly) but production fails

**Prevention:**
1. Always define observers in `db/events.php` after creating observer classes:
   ```php
   $observers = array(
       array(
           'eventname' => '\core\event\course_module_completion_updated',
           'callback' => '\local_adaptive_learning\observer\completion_observer::handle',
       ),
   );
   ```
2. After registration, purge all caches: `php admin/cli/purge_caches.php`
3. Test in production-like environment, not just unit tests
4. CI pipeline validates that all observer classes are registered

**Detection:**
- Event observer class exists but never executes
- Engagement events not appearing in database
- Moodle debug logs show no observer registration for target events

**Phase mapping:** Phase 2 (engagement data pipeline) - critical for completion event tracking.

**Sources:**
- [Moodle Events API](https://docs.moodle.org/dev/Events_API)
- [Event Observer Registration](https://developerck.com/customizing-core-features-in-moodle-through-events-and-callbacks/)

---

### Pitfall 12: Large NLP Model Loading Blocks Flask Startup

**What goes wrong:** Flask app loads BART model (2.7GB+) on startup, blocking all requests for 30+ seconds. During this time, Moodle plugin requests fail with connection timeout. Production deployments with process restarts cause extended downtime.

**Why it happens:** Existing codebase loads models in app initialization (CONCERNS.md line 77-82). Pattern works for development but breaks in production with load balancers and health checks.

**Consequences:**
- Health check failures cause container/process to be killed and restarted (restart loop)
- Rolling deployments have downtime windows
- First request after startup hits 30s timeout
- Load balancer marks instance as unhealthy

**Prevention:**
1. Implement lazy loading: Load models on first request, cache in application context
2. Use smaller models: distilBART (~1GB) instead of BART-large (~2.7GB)
3. Pre-load models in container image build step (for containerized deployment)
4. Implement /health endpoint that returns 200 immediately, /ready endpoint that checks model loading
5. Configure health check timeout > model load time (60s minimum)
6. Use gunicorn with preload: Load models once, fork workers with shared memory

**Detection:**
- Container restarts repeatedly ("CrashLoopBackOff" in Kubernetes)
- Load balancer shows unhealthy instances
- First API request after startup times out
- Existing CONCERNS.md already documents this (lines 77-82)

**Phase mapping:** Phase 1 (API hardening) - fix before production deployment. Phase 3 (assessment generation) may add more models, compounding problem.

**Sources:**
- [Flask Production Deployment Best Practices](https://flask.palletsprojects.com/en/stable/deploying/)
- Existing codebase CONCERNS.md (Performance Bottlenecks section)

---

### Pitfall 13: Moodle Competency Framework Creation Requires System-Level Context

**What goes wrong:** Attempting to create competency framework without specifying `context[contextid]=1` fails. Competencies appear to be created but are not visible in course context.

**Why it happens:** Moodle's competency framework operates within context hierarchy (system, course category, course). Creating without explicit context defaults to incorrect scope.

**Consequences:**
- CLOs created but not accessible in courses
- Faculty cannot map competencies to activities
- Silent failure - API returns 200 but competencies unusable

**Prevention:**
1. Always specify system context when creating frameworks: `context[contextid]=1`
2. Document context requirements in API wrapper classes
3. Test competency visibility after creation in course context
4. Validate framework existence with `core_competency_list_frameworks` before creating competencies

**Detection:**
- Competencies created via API but not visible in Moodle UI
- `get_frameworks()` returns data but course UI shows empty
- Existing codebase has this hardcoded (CONCERNS.md line 47: `context[contextid]=1`)

**Phase mapping:** Phase 1 (existing code audit) - verify context handling is correct. Phase 3 (CLO sync to Moodle) - critical for competency framework integration.

**Sources:**
- Existing codebase patterns in `clo_mgmt.py`
- [Moodle Competency Framework API](https://docs.moodle.org/dev/Competency_API)

---

### Pitfall 14: FERPA Compliance Requires Data Governance and Audit Logging

**What goes wrong:** System collects and processes student engagement data without proper data governance policies, consent workflows, or audit logging. University compliance review blocks production deployment.

**Why it happens:** Development focuses on technical functionality, compliance considerations deferred. FERPA/GDPR requirements not fully understood by development team.

**Consequences:**
- Cannot deploy with real student data until compliance review completed
- Retroactive audit logging implementation is expensive
- Need to obtain consent from existing pilot users
- Potential FERPA violations if data leaked or misused
- Research IRB approval delayed or denied

**Prevention:**
1. Implement audit logging from day one: Who accessed what data when
2. Add consent workflow: Students/faculty must opt-in to data collection
3. Implement data retention policies: Purge engagement data after X months
4. Pseudonymization: Store student IDs as hashed values, maintain mapping table separately
5. Access controls: Students see only their data, faculty see only their courses
6. Data export capability: GDPR "right to access" requires data download feature
7. Document data flows: Where student data is stored, who can access it, how it's protected
8. Coordinate with IRB early: Get research protocol approved BEFORE pilot

**COPPA compliance deadline:** New rules effective June 23, 2025, full compliance required by April 22, 2026 - this project's timeline overlaps.

**Detection:**
- University IT security review flags compliance gaps
- IRB requests data governance documentation not available
- No audit trail when investigating suspected data breach
- Cannot answer compliance questions: "Who accessed student X's data last week?"

**Phase mapping:** Phase 1 (API security) - implement audit logging. Phase 2 (engagement pipeline) - add consent checks. Phase 4 (faculty dashboard) - implement access controls.

**Sources:**
- [Student Data Privacy Governance: FERPA & GDPR](https://secureprivacy.ai/blog/student-data-privacy-governance)
- [FERPA/GDPR AI Deployment Checklist](https://8allocate.com/blog/ferpa-gdpr-for-ai-in-education-a-practical-deployment-checklist/)
- [Privacy by Design in Education Analytics](https://medium.com/@caseymillermarketer/privacy-by-design-navigating-ferpa-and-gdpr-in-2026-education-analytics-06f27fcded97)
- [COPPA 2026 Compliance Deadline](https://secureprivacy.ai/blog/vendor-privacy-agreement-tracker-for-schools-gdpr-ferpa-coppa)

---

## Minor Pitfalls

Mistakes that cause annoyance but are fixable.

### Pitfall 15: Moodle Plugin Validation CI Failures on Submission

**What goes wrong:** Plugin submitted to Moodle plugins directory fails automated validation checks for code style, documentation, or API usage. Requires resubmission after fixes.

**Why it happens:** Plugin developed without running official Moodle CI checks locally. Validation catches issues only at submission time.

**Consequences:**
- Delayed release to plugins directory
- Manual rework to fix style issues
- Reputation impact if multiple failed submissions

**Prevention:**
1. Run moodle-ci plugin locally BEFORE submission: `docker run moodlehq/moodle-plugin-ci`
2. Validation checks: Behat tests, PHPUnit tests, PHP linting, JavaScript linting, Mustache linting
3. Code style: Follow Moodle coding style guidelines
4. Documentation: Ensure all functions have PHPDoc comments
5. CI pipeline runs validation on every commit

**Detection:**
- Plugin submission rejected by automated validator
- Manual code review flags style violations
- Community feedback: "Doesn't follow Moodle standards"

**Phase mapping:** Phase 1 (PHP plugin scaffolding) - set up CI validation early to catch issues incrementally.

**Sources:**
- [Moodle Plugin Validation](https://docs.moodle.org/dev/Plugin_validation)
- [Moodle Coding Best Practices](https://moodle.org/mod/forum/discuss.php?d=462107)

---

### Pitfall 16: Debugging Event Observers is Difficult Without Proper Logging

**What goes wrong:** Event observer executes but behavior incorrect. No logging makes it impossible to trace execution or understand what data observer receives.

**Why it happens:** Event observers run in background, don't produce visible output. Debugging requires explicit logging.

**Consequences:**
- Time wasted trying to debug without visibility
- Cannot determine if observer is firing at all
- Cannot see event data structure for troubleshooting

**Prevention:**
1. Add debug logging to all observers:
   ```php
   debugging('Completion observer triggered: ' . $event->get_data(), DEBUG_DEVELOPER);
   ```
2. Use Moodle's debugging functions, not echo/print
3. Log event data structure on first implementation
4. Implement toggle for verbose logging in plugin settings

**Detection:**
- Time spent debugging exceeds expectation
- Cannot determine if observer code executing
- Manual testing required to validate behavior

**Phase mapping:** Phase 2 (engagement data pipeline) - establish logging patterns when implementing first observers.

---

### Pitfall 17: Flask API Error Responses Don't Follow REST Conventions

**What goes wrong:** API returns generic error messages or HTML error pages instead of structured JSON error responses with proper HTTP status codes. Client code cannot distinguish error types.

**Why it happens:** Default Flask error handling returns HTML. Requires explicit error handler registration for JSON APIs.

**Consequences:**
- Moodle plugin cannot provide useful error messages to users
- Cannot distinguish between client errors (400) and server errors (500)
- Debugging requires checking server logs instead of error responses

**Prevention:**
1. Register custom error handlers for JSON responses:
   ```python
   @app.errorhandler(400)
   def bad_request(e):
       return jsonify(error=str(e)), 400
   ```
2. Use consistent error response format: `{"error": "message", "code": "ERROR_CODE"}`
3. Map exceptions to appropriate HTTP codes: ValidationError → 400, NotFound → 404, PermissionDenied → 403
4. Include request ID in error responses for log correlation

**Detection:**
- Client receives HTML error page instead of JSON
- Error message is generic "Internal Server Error"
- Cannot programmatically handle different error conditions

**Phase mapping:** Phase 1 (API hardening) - implement structured error responses early.

---

### Pitfall 18: No File Upload Size Limits Allow DOS Attacks

**What goes wrong:** API accepts PDF uploads without size validation. Attacker uploads 5GB file, exhausting disk space and memory, crashing server.

**Why it happens:** Existing codebase accepts FileStorage without validation (CONCERNS.md line 167-170).

**Consequences:**
- DOS vulnerability
- Disk space exhausted
- Memory exhaustion when processing large files
- Slow processing ties up worker threads

**Prevention:**
1. Add max file size limit in Flask config: `app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB`
2. Validate file size in request handler before processing
3. Validate file type: Check magic bytes, not just extension
4. Implement upload quotas per user/course
5. Stream large files instead of loading entirely into memory

**Detection:**
- Disk space warnings
- Memory exhaustion crashes
- Existing CONCERNS.md already documents this (lines 167-170)

**Phase mapping:** Phase 1 (API hardening) - add upload validation before pilot.

---

### Pitfall 19: Temporary File Cleanup Failures Lead to Disk Exhaustion

**What goes wrong:** PDF processing creates temporary files but doesn't always clean them up (exception during processing, missing finally blocks). Over time, temp directory fills disk.

**Why it happens:** Existing codebase has inconsistent cleanup patterns (CONCERNS.md line 51-55, 144-148).

**Consequences:**
- Disk space gradually exhausted
- Server crashes when disk full
- Monitoring alerts for low disk space

**Prevention:**
1. Always use context managers: `with tempfile.NamedTemporaryFile() as f:`
2. Ensure finally blocks exist for manual cleanup
3. Set OS temp directory with auto-cleanup: Use /tmp with systemd tmpfiles cleanup
4. Monitor temp directory size: Alert if exceeds threshold
5. Implement cleanup job: Cron removes temp files older than 1 hour

**Detection:**
- Disk usage grows over time
- Temp directory contains old files
- Existing CONCERNS.md already documents this (lines 51-55, 144-148)

**Phase mapping:** Phase 1 (API hardening) - fix temp file handling before sustained usage.

---

## Phase-Specific Warnings

| Phase Topic | Likely Pitfall | Mitigation |
|-------------|---------------|------------|
| PHP Plugin Scaffolding | Wrong plugin type chosen (local vs report vs admin tool) | Research plugin types early, prototype with correct type |
| PHP Plugin Scaffolding | Version compatibility not declared properly | Test against Moodle 5.1 LTS, declare explicit version constraints |
| API Security Hardening | Authentication skipped due to "trusted network" assumption | Implement token-based auth BEFORE pilot, coordinate with university IT |
| API Security Hardening | SSL certificate verification disabled (`verify=False`) | Remove `verify=False`, use proper certificates or CA bundle |
| Engagement Data Pipeline | Event observers try to modify event data | Understand observer constraints: listen/react only, no modification |
| Engagement Data Pipeline | SQLite write concurrency causes lost events | Migrate to PostgreSQL before pilot OR implement write queue |
| Engagement Data Pipeline | Moodle API rate limits trigger during bulk operations | Implement client-side rate limiting, coordinate with IT for quota |
| Assessment Generation | Auto-generated questions deployed without review | Require faculty review workflow, never auto-deploy to students |
| Assessment Generation | OpenAI Assistants API deprecated (Aug 2026) | Migrate to Chat Completions API OR use alternative generation method |
| Faculty Dashboard | Engagement metrics misrepresent learning | Provide metric interpretation guidance, combine with performance data |
| Faculty Dashboard | Dashboard shows high load times during peak usage | Implement caching, optimize queries, consider read replicas |
| Azure ML Integration | Flask-Azure integration patterns unclear | Research containerized deployment early, test Azure App Service patterns |
| FERPA/GDPR Compliance | Audit logging added late, expensive to retrofit | Implement from day one, log all data access |
| Production Deployment | Large model loading blocks startup health checks | Lazy load models OR configure health check timeouts > 60s |

---

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Moodle plugin development | MEDIUM | Based on official docs (blocked by 403), community forums, and developer guides. Some patterns verified via multiple sources. |
| Event observer constraints | HIGH | Multiple authoritative sources confirm one-way communication limitation. |
| Flask API security | HIGH | Official Flask docs, security guides, and 2025/2026 best practices articles. |
| SQLite scaling limits | HIGH | Recent (2026) technical articles with benchmarks, consistent findings across sources. |
| Learning analytics pitfalls | MEDIUM | Academic research and industry reports, but context-specific to this project requires validation. |
| Assessment generation accuracy | MEDIUM | Research on automated question generation, but specific to Moodle context needs validation. |
| FERPA/GDPR compliance | HIGH | Official guidance, legal requirements, and 2026 compliance updates (COPPA). |
| Azure ML integration | LOW | Limited project-specific context, generic deployment patterns need validation against university infrastructure. |

---

## Research Methodology

**Sources consulted:**
- Moodle official developer documentation (attempted WebFetch, blocked by 403)
- Moodle community forums and plugin directory
- Flask security best practices (2025-2026 publications)
- Learning analytics research literature
- SQLite production deployment analyses (2026 articles)
- FERPA/GDPR compliance guides for education
- Existing codebase analysis (CONCERNS.md, ARCHITECTURE.md, PROJECT.md)

**Source hierarchy followed:**
1. Official Moodle documentation (attempted but blocked)
2. Moodle community discussions (verified with multiple threads)
3. Flask official documentation (security considerations)
4. Academic research on learning analytics
5. Industry best practices articles (2025-2026)
6. Existing codebase patterns and documented concerns

**Limitations:**
- Could not access official Moodle developer docs directly (403 errors)
- No access to SIU-specific Moodle configuration or IT policies
- Azure ML integration patterns are generic, not validated against university infrastructure
- Some pitfalls extrapolated from general patterns, need validation in project context

**Verification approach:**
- Cross-referenced findings across multiple sources
- Prioritized recent sources (2025-2026) for current best practices
- Connected research findings to existing codebase concerns
- Flagged LOW confidence items explicitly

---

## Open Questions for Phase-Specific Research

1. **Moodle 5.x API Changes**: What specific completion event APIs changed in Moodle 5.0+? Need official migration guide.

2. **University IT Policies**: What are SIU's specific requirements for:
   - API rate limits on Moodle instance
   - Authentication methods for external services
   - Data retention and privacy policies
   - Production deployment approval process

3. **Azure ML Integration**: What is the university's Azure environment setup?
   - Managed identity vs service principal authentication
   - Network restrictions (VNet, private endpoints)
   - ML workspace configuration
   - Deployment patterns (ACI, AKS, App Service)

4. **IRB Requirements**: What data governance documentation required for research protocol approval?

5. **Performance Baselines**: What are acceptable response times for:
   - Engagement event logging (target: <100ms)
   - Dashboard queries (target: <2s)
   - Assessment generation (target: <30s per quiz)

---

*Research completed: 2026-02-08*
*Confidence: MEDIUM-HIGH (domain patterns well-established, project-specific details need validation)*
