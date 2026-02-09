# Phase 3: Assessment Generation - Context

**Gathered:** 2026-02-09
**Status:** Ready for planning

<domain>
## Phase Boundary

Faculty can map existing question bank items to CLOs using zero-shot classification, review and approve mappings through a batch review interface, assemble quizzes from approved questions with CLO coverage gap detection, and export as Moodle XML. All mappings include confidence scores and Bloom's taxonomy classifications.

**Critical scope note:** No question generation from PDFs in this phase. PDF-to-question extraction requires Azure ML which is out of scope. This phase works exclusively with existing Moodle question bank items — mapping, reviewing, assembling, and exporting them.

</domain>

<decisions>
## Implementation Decisions

### Question bank CLO mapping workflow
- Faculty triggers mapping per-module (select a specific module to map its associated question bank items)
- System uses zero-shot classification (bart-large-mnli) to auto-detect CLO mappings
- Faculty can override/reassign CLO mappings during review
- For questions with multiple potential CLO matches: show top 2-3 candidates ranked by confidence score, faculty picks the correct one

### Review & approval interface
- Batch list view — all mapped questions shown in a table with inline approve/reject/edit controls
- Review interface lives inside Moodle as a PHP mustache template (native Moodle look and feel)
- Faculty can edit: question text, answer choices, and CLO assignment — Bloom's level stays system-assigned
- Rejected questions moved to a "rejected" pile (kept in system, faculty can revisit later)
- All questions display as "unverified" until faculty approval

### Quiz assembly
- Auto-assemble mode: system selects questions for balanced CLO coverage, faculty reviews and can swap questions
- CLO gap detection: auto-detect gaps across all course CLOs, AND faculty can manually specify target CLOs for a specific quiz
- Faculty chooses whether quiz goes live immediately or stays as draft
- Moodle XML export available as alternative to direct quiz creation (not alongside — it's either/or per action)

### Confidence & classification display
- Color-coded tiers (green/yellow/red for High/Medium/Low) as primary visual indicator
- Exact percentage shown on hover or in detail view
- Low-confidence mappings auto-flagged below threshold (e.g., 60%) for priority review
- Bloom's taxonomy level displayed per question

### Claude's Discretion
- Question bank mapping scope: batch-process all unmapped questions vs. faculty-selects — choose the most practical approach
- Bloom's taxonomy filtering: whether to add filter/sort by Bloom's level in review list or keep it display-only
- Exact confidence threshold for low-confidence flagging
- Table layout, column ordering, and pagination in the review list

</decisions>

<specifics>
## Specific Ideas

- User clarified that actual quiz content generation (from PDFs) cannot happen in this phase — it requires Azure ML integration which is out of scope
- The existing NLP pipeline (spaCy + facebook/bart-large-mnli) handles CLO mapping via zero-shot classification
- This phase should make the most of the existing question bank rather than generating new questions

</specifics>

<deferred>
## Deferred Ideas

- PDF-to-question extraction (ASMT-01) — requires Azure ML, deferred to post-Azure ML integration phase
- Per-course bulk generation — revisit when question generation capability exists
- MCQ + True/False + Short Answer generation — user's preference for question types when generation is available

</deferred>

---

*Phase: 03-assessment-generation*
*Context gathered: 2026-02-09*
