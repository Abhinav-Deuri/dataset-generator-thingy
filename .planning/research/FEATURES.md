# Feature Landscape: Moodle Learning Analytics & Engagement Tracking

**Domain:** Moodle LMS analytics plugin with CLO-driven engagement tracking
**Researched:** 2026-02-08
**Confidence:** MEDIUM (WebSearch findings cross-referenced with Moodle ecosystem patterns)

## Table Stakes

Features that faculty and institutions expect from Moodle learning analytics plugins. Missing these makes the system incomplete or unusable.

| Feature | Why Expected | Complexity | Notes |
|---------|--------------|------------|-------|
| **Login tracking** | Core engagement metric; universally tracked by all Moodle analytics plugins | Low | Available via Moodle logstore event system (eventname: `\core\event\user_loggedin`). Stored with timestamp, IP, contextid. |
| **Course completion tracking** | Fundamental progress indicator; built into Moodle's activity completion system | Low | Triggered by `course_module_completion_updated` events. Native Moodle capability. |
| **Time spent on activities** | Standard engagement metric in all LMS analytics tools | Medium | Requires session tracking or log analysis. Moodle logs provide page views with timestamps but not explicit time-on-task. |
| **Activity participation reports** | Faculty need to see which students engaged with which resources | Low | Moodle logs capture resource access (`\mod_resource\event\course_module_viewed`). Filter by student, activity, date range. |
| **Gradebook integration** | Assessment results must be accessible for analytics | Low | Available via Moodle web service API (`core_grades_get_grades`, `gradereport_user_get_grade_items`). Already in project scope. |
| **Role-based dashboards** | Teachers, managers, admins need different views of data | Medium | Standard pattern: Teachers see course-level data, managers see program-level, admins see institution-wide. |
| **Exportable reports** | Faculty want CSV/Excel exports for external analysis | Low | Common feature in Moodle plugins (LearnerScript, Edwiser Reports, IntelliBoard all provide this). |
| **Course-level aggregation** | View metrics aggregated by course | Low | Query engagement events grouped by courseid. Standard SQL aggregation. |
| **Student-level drill-down** | Identify individual student patterns and at-risk learners | Medium | Query engagement events filtered by userid. Requires granular event storage. |
| **Date range filtering** | View engagement over specific time periods (week, month, semester) | Low | Filter events by `timecreated` field. Standard logstore capability. |

## Differentiators

Features that set this CLO-driven analytics system apart from standard Moodle analytics plugins. These provide unique value.

| Feature | Value Proposition | Complexity | Notes |
|---------|-------------------|------------|-------|
| **CLO mapping for engagement data** | Every tracked event is linked to a CLO, enabling outcome-level analytics instead of just activity-level | High | Requires: (1) Activity-to-CLO mapping (already implemented via zero-shot classifier), (2) Join engagement events to activity mappings, (3) CLO-aggregated queries. This is the core differentiator. |
| **CLO coverage tracking** | Faculty see which CLOs are being engaged with and which are neglected | Medium | Aggregate engagement events by CLO. Identify CLOs with low/zero engagement. Visual heatmap of CLO coverage over time. |
| **Bloom's taxonomy-aware analytics** | Analytics segmented by cognitive level (Remember, Understand, Apply, etc.) | Medium | Leverages existing Bloom's level classification. Enables questions like "Are students engaging more with low-level vs high-level CLOs?" |
| **Assessment auto-generation from CLOs** | Generate quizzes aligned to specific CLOs using module content + question bank | High | Novel feature. Requires: (1) Content extraction from module PDFs, (2) Question generation (NLP), (3) Question bank tagging by CLO, (4) Random selection weighted by CLO. |
| **PDF engagement tracking** | Track not just "PDF opened" but download vs view, time spent in viewer | Medium | Moodle default: tracks file download event (`\mod_resource\event\course_module_viewed`). Enhanced tracking requires custom event hooks or JavaScript-based time tracking. |
| **CLO-based at-risk identification** | Identify students struggling with specific CLOs, not just overall course performance | High | Requires engagement + grade data joined with CLO mappings. Flag students with low engagement or grades on specific CLOs. Basis for future ML predictions. |
| **Faculty CLO performance dashboard** | Visualize class-wide CLO mastery trends (engagement + assessment scores by CLO) | Medium | Aggregates engagement events and grade data by CLO. Shows which CLOs the class is mastering vs struggling with. |

## Anti-Features

Features to explicitly NOT build now. Common in Moodle analytics plugins but not aligned with current project scope.

| Anti-Feature | Why Avoid | What to Do Instead |
|--------------|-----------|-------------------|
| **Student-facing personalized recommendations** | Requires Azure ML prediction layer; building without ML would be low-value guesswork | Defer until Azure ML integration is complete. Store data structure to support it but don't build UI. |
| **Predictive analytics (dropout risk, grade prediction)** | Requires trained ML models; premature without clean data pipeline | Defer to Azure ML phase. Focus on descriptive analytics (what happened) not predictive (what will happen). |
| **Real-time alerts and notifications** | Complex infrastructure (event streaming, push notifications); low ROI before data quality is proven | Build batch reporting first. Add alerts in post-MVP if faculty request it. |
| **Discussion forum sentiment analysis** | Out of scope for CLO-driven analytics; NLP complexity budget already consumed by CLO extraction | Skip entirely. Forums are not primary engagement indicators for CLO mastery. |
| **Peer comparison and leaderboards** | Student-facing gamification feature; deferred until student-facing features are in scope | Not aligned with faculty dashboard focus. Would require separate student UI. |
| **Advanced data visualizations (network graphs, heatmaps, etc.)** | Faculty need simple, actionable metrics first; complex viz can come later | Use tables, bar charts, line charts. Avoid over-engineering the UI. |
| **Third-party LTI tool integration** | Not needed for core engagement tracking; adds integration complexity | Stick to native Moodle events. If needed, add in future milestones. |
| **Mobile app or notifications** | Out of scope; web dashboard is sufficient for faculty | Faculty use desktop for analytics. Mobile adds deployment complexity. |
| **Synthetic data generation for testing** | Explicitly deferred in PROJECT.md; real Moodle test data is available | Use Moodle sandbox with manual test data creation. |

## Feature Dependencies

Dependency graph showing what must be built before what:

```
FOUNDATION LAYER (must build first):
├── Moodle event hook integration (PHP plugin)
│   └── Triggers: course_module_completion_updated, user_loggedin, course_module_viewed
│
├── Engagement data schema (Flask API)
│   └── Tables: engagement_events (userid, courseid, activityid, eventname, timestamp, metadata)
│
└── Activity-to-CLO mapping (already implemented)
    └── Zero-shot classifier mapping activities to CLOs with confidence scores

DATA COLLECTION LAYER (depends on foundation):
├── Login tracking
│   └── Depends on: Moodle event hooks
│
├── Module completion tracking
│   └── Depends on: Moodle event hooks, activity-to-CLO mapping
│
├── PDF engagement tracking
│   └── Depends on: Moodle event hooks, resource_viewed events
│
├── Time-on-task estimation
│   └── Depends on: Page view logs with timestamps
│
└── Grade data collection
    └── Depends on: Moodle grades API (already available)

ANALYTICS LAYER (depends on data collection):
├── Course-level aggregation
│   └── Depends on: Engagement events table
│
├── Student-level drill-down
│   └── Depends on: Engagement events table
│
├── CLO coverage tracking
│   └── Depends on: Activity-to-CLO mapping, engagement events
│
└── CLO-based at-risk identification
    └── Depends on: CLO coverage tracking, grade data

ASSESSMENT LAYER (parallel to analytics):
├── Question bank tagging by CLO
│   └── Depends on: Activity-to-CLO mapping extended to question bank items
│
├── Content-based question generation
│   └── Depends on: Module content extraction (similar to clo_mapper.py)
│
└── Auto-generated quiz creation
    └── Depends on: Question bank tagging, Moodle quiz API

DASHBOARD LAYER (depends on analytics):
├── Faculty raw metrics dashboard
│   └── Depends on: All analytics layer features
│
└── CLO performance visualization
    └── Depends on: CLO coverage tracking, grade data
```

## MVP Recommendation

For the current milestone (engagement data pipeline, assessment generation, faculty dashboard), prioritize:

### Phase 1: Data Collection Infrastructure (Week 1-2)
1. **Moodle PHP plugin with event hooks** (Table stakes, HIGH complexity)
   - Hook into `course_module_completion_updated`, `user_loggedin`, `course_module_viewed`
   - Send event data to Flask API endpoint

2. **Engagement event storage schema** (Table stakes, LOW complexity)
   - Design schema: userid, courseid, activityid, eventname, timestamp, metadata (JSON)
   - Implement Flask API endpoint to receive events from Moodle plugin
   - Queryable by student, course, CLO, time period

3. **Login tracking** (Table stakes, LOW complexity)
   - Capture `user_loggedin` events
   - Store: userid, timestamp, IP (optional)

4. **Completion tracking** (Table stakes, LOW complexity)
   - Capture `course_module_completion_updated` events
   - Store: userid, courseid, activityid, completion_state, timestamp

### Phase 2: Enhanced Engagement Metrics (Week 2-3)
5. **PDF engagement tracking** (Differentiator, MEDIUM complexity)
   - Capture `resource_viewed` events for PDF resources
   - Distinguish view vs download (if possible via Moodle events)
   - Store: userid, resourceid, action, timestamp

6. **Time-on-task estimation** (Table stakes, MEDIUM complexity)
   - Analyze page view logs to estimate session duration
   - Algorithm: time between consecutive page views (cap at 30 min for idle timeout)
   - Store: userid, activityid, estimated_time_seconds, session_start, session_end

7. **Grade data integration** (Table stakes, LOW complexity)
   - Extend existing Moodle grades API integration
   - Store: userid, courseid, activityid, grade, max_grade, timestamp

### Phase 3: CLO-Driven Analytics (Week 3-4)
8. **CLO coverage tracking** (Differentiator, MEDIUM complexity)
   - Join engagement events with activity-to-CLO mappings
   - Aggregate: events per CLO, unique students per CLO, time spent per CLO
   - Identify CLOs with zero or low engagement

9. **CLO-based at-risk identification** (Differentiator, HIGH complexity)
   - Combine engagement data (logins, completions, time) with grades
   - Flag students with: low engagement on specific CLO + low grades on that CLO
   - Output: list of (student, CLO, risk_score) tuples

### Phase 4: Assessment Generation (Week 4-5)
10. **Question bank CLO tagging** (Differentiator, MEDIUM complexity)
    - Extend activity-to-CLO mapper to process question bank items
    - Use zero-shot classifier to map questions to CLOs
    - Store: questionid, cloid, confidence_score

11. **Content-based question generation** (Differentiator, HIGH complexity)
    - Extract content from module PDFs (reuse `extract_matching_content_from_doc`)
    - Generate multiple-choice questions via NLP (requires new LLM or rule-based templates)
    - Auto-tag generated questions with CLOs based on source content

12. **Auto-generated quiz creation** (Differentiator, MEDIUM complexity)
    - Select questions from bank filtered by target CLOs
    - Weight selection by CLO coverage gaps (prioritize under-assessed CLOs)
    - Use Moodle quiz API to programmatically create quiz with selected questions

### Phase 5: Faculty Dashboard (Week 5-6)
13. **Faculty raw metrics dashboard** (Table stakes, MEDIUM complexity)
    - Display: login counts, completion rates, time spent (course-level and student-level)
    - Filters: date range, student, activity
    - Export: CSV download

14. **CLO performance visualization** (Differentiator, MEDIUM complexity)
    - Display: CLO coverage (events per CLO), CLO mastery (avg grade per CLO)
    - Visual: bar chart (CLO coverage), heatmap (student x CLO engagement)
    - Bloom's taxonomy segmentation (engagement by cognitive level)

### Defer to Post-MVP
- **Student-facing recommendations** (Requires Azure ML)
- **Predictive analytics** (Requires Azure ML)
- **Real-time alerts** (Infrastructure complexity)
- **Advanced visualizations** (Over-engineering risk)
- **Mobile app** (Out of scope)

## Implementation Notes

### Data Collection Best Practices
- **Event granularity:** Store raw events, not pre-aggregated summaries. Aggregation happens at query time.
- **Idempotency:** Events may be sent multiple times due to retries. Use (userid, eventname, activityid, timestamp) as composite key.
- **Privacy:** Moodle logs include IP addresses and detailed page paths. Decide if these are needed or should be anonymized.
- **Performance:** High-traffic Moodle sites generate thousands of events per hour. Consider async processing (queue) if Flask API becomes bottleneck.

### Assessment Generation Best Practices
- **Question quality:** Auto-generated questions require human review. Flag as "unverified" until faculty approves.
- **CLO alignment:** Question-to-CLO mapping confidence threshold should be higher than activity-to-CLO (recommend 0.7 vs 0.5).
- **Question bank integration:** Tag existing questions via batch processing; generate new questions incrementally.
- **Quiz difficulty balancing:** Mix Bloom's levels (e.g., 40% Remember/Understand, 40% Apply/Analyze, 20% Evaluate/Create).

### Dashboard Design Best Practices
- **Faculty mental model:** Teachers think in terms of "Which students are struggling?" not "What's the average engagement score?" Design around actionable questions.
- **Data freshness:** Batch update dashboard metrics daily (overnight cron job). Real-time is not needed for faculty analytics.
- **Drill-down pattern:** Start with course-level summary, allow click-through to student-level and CLO-level details.
- **Comparison context:** Show current semester vs previous semester. Show individual student vs class average.

## Sources

**Moodle Learning Analytics Ecosystem:**
- [Moodle Plugins directory: Learning Analytics](https://moodle.org/plugins/local_learning_analytics)
- [Learning Analytics for Moodle - Moodle LMS Analytics](https://moodle.com/functionality-with-moodle/learning-analytics-for-moodle/)
- [7 Best Moodle Reporting Plugins for Learning Analytics](https://edwiser.org/blog/7-best-moodle-reporting-plugins-for-learning-analytics/)
- [LearnerScript | Learning Analytics Plugin for Moodle LMS](https://learnerscript.com/)
- [Moodle Plugins directory: SmartKlass Learning Analytics](https://moodle.org/plugins/local_smart_klass)

**Engagement Tracking Features:**
- [Monitoring student engagement and progress in Moodle | UCL](https://www.ucl.ac.uk/teaching-learning/publications/2021/nov/monitoring-student-engagement-and-progress-moodle)
- [The Why and How of Tracking Student Engagement on Moodle - Edwiser](https://edwiser.org/blog/the-why-and-how-of-tracking-student-engagement-on-moodle/)
- [Tracking student activity in Moodle using Edwiser Reports](https://edwiser.org/blog/tracking-student-activity-in-moodle/)
- [Moodle Plugins directory: Engagement analytics](https://moodle.org/plugins/report_engagement)

**Event Logging and Data Collection:**
- [Logging 2 - MoodleDocs](https://docs.moodle.org/dev/Logging_2)
- [Logging - MoodleDocs](https://docs.moodle.org/501/en/Logging)
- [Moodle Plugins directory: Learning Analytics Log](https://moodle.org/plugins/logstore_lanalytics)
- [Logs - MoodleDocs](https://docs.moodle.org/501/en/Logs)

**Assessment and Question Bank:**
- [Moodle Plugins directory: Generative AI Question Bank](https://moodle.org/plugins/qbank_genai)
- [Building Quiz - MoodleDocs](https://docs.moodle.org/501/en/Building_Quiz)
- [Question banks - MoodleDocs](https://docs.moodle.org/501/en/Question_banks)

**CLO Analytics Research:**
- [A Framework for Learning Analytics in Moodle for Assessing Course Outcomes](https://www.researchgate.net/publication/303524640_A_Framework_for_Learning_Analytics_in_Moodle_for_Assessing_Course_Outcomes)
- [A framework for learning analytics in moodle for assessing course outcomes | IEEE](https://ieeexplore.ieee.org/document/7474563/)

**Adaptive Learning and Personalization:**
- [Moodle Plugins directory: IADLearning](https://moodle.org/plugins/mod_iadlearning)
- [Enhance your adaptive teaching with a new Moodle plugin - Moodle](https://moodle.com/news/enhance-your-adaptive-teaching-with-a-new-moodle-plugin/)
- [Adaptive Gamification for Moodle - Pimenko](https://pimenko.com/en/adaptive-gamification-moodle/)

**Analytics Best Practices:**
- [LMS Analytics in 2026: What to Track & Why It Matters | Thirst](https://thirst.io/blog/lms-analytics/)
- [Predictive Learning Analytics: The Ultimate Guide for 2026](https://www.d2l.com/blog/boost-corporate-learning-predictive-analytics/)

---

*Feature research: 2026-02-08. Confidence: MEDIUM (ecosystem patterns identified via web search; CLO-specific features are novel and based on research papers).*
