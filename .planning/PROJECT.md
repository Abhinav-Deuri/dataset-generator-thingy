# CLO-Driven Adaptive Learning System

## What This Is

A Moodle-integrated adaptive learning system that extracts Course Learning Outcomes from syllabi, tracks student engagement through Moodle's APIs, generates assessments aligned to CLOs, and surfaces raw engagement metrics to faculty. Built as a Moodle PHP plugin (UI/hooks) backed by a Flask API (data pipeline and NLP processing), with Azure ML integration planned for future prediction capabilities.

## Core Value

Collect and organize student engagement data mapped to CLOs so faculty have clear visibility into how students interact with course material — and so the system is ready for ML-powered predictions when Azure ML is integrated.

## Requirements

### Validated

- ✓ CLO extraction from PDF syllabi using NLP (spaCy + HuggingFace) — existing
- ✓ Bloom's taxonomy level classification for extracted CLOs — existing
- ✓ CLO verification workflow (unverified → verified) — existing
- ✓ Activity-to-CLO mapping using zero-shot classification — existing
- ✓ Moodle API integration for courses, users, and competencies — existing
- ✓ Flask REST API with SQLAlchemy/SQLite persistence — existing

### Active

- [ ] Moodle PHP plugin with completion event hooks and UI scaffolding
- [ ] Engagement data pipeline: logins, PDF opens/downloads, time on modules, completions
- [ ] Assessment generation from module content (auto-generated + question bank selection)
- [ ] Faculty dashboard showing raw engagement metrics (login counts, time spent, completion rates, CLO coverage)
- [ ] Data storage schema for engagement events queryable by student, course, CLO, and time period

### Out of Scope

- Azure ML integration — deferred until data pipeline is stable and producing clean data
- Risk prediction and score prediction (CLO-wise and class-wise) — requires Azure ML
- Personalized student recommendations (remedial/advanced material) — requires prediction models
- Student-facing natural language messages — depends on prediction layer
- Synthetic data generation — explicitly deferred
- Advanced material recommendation engine — depends on prediction layer

## Context

- SIU-funded research project extending Moodle LMS
- Existing codebase: Flask API with NLP pipeline for CLO extraction/mapping, Moodle manager classes
- Moodle provides web service APIs for accessing engagement data (logs, completion, grades)
- The PHP plugin will hook into Moodle's event system (course_module_completion_updated, etc.)
- Faculty see numeric dashboards; students will eventually see NL recommendations (post Azure ML)
- Every module/test completion event should trigger data collection
- Architecture must be designed with future Azure ML endpoint integration in mind

## Constraints

- **Tech Stack**: Python/Flask for backend, PHP for Moodle plugin — non-negotiable, matches existing code and Moodle's architecture
- **Moodle API**: All engagement data must come through Moodle's web service APIs — no direct database access
- **Data Design**: Schema must support future ML feature engineering — engagement events need to be granular and timestamped
- **Deployment**: Flask API runs as external service; PHP plugin installed in Moodle instance
- **NLP Models**: facebook/bart-large-mnli already loaded at startup (~1.6GB) — memory budget for additional models is limited

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| PHP plugin + Flask backend (hybrid) | Moodle requires PHP for native UI/hooks; Flask handles NLP/ML processing | — Pending |
| Azure ML for model training/serving | University infrastructure, managed endpoints, scales with research needs | — Pending |
| Data pipeline before predictions | Need clean, reliable engagement data before ML models can be trained | — Pending |
| Raw metrics dashboard before ML dashboard | Faculty gets immediate value; validates data quality before prediction layer | — Pending |
| SQLite for now | Matches existing setup; can migrate to PostgreSQL when scaling | — Pending |

---
*Last updated: 2026-02-08 after initialization*
