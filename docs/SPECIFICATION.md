# SyllabusScope Specification

## Purpose & Non-Goals
SyllabusScope verifies whether an exam (`Q1..Qn`) falls strictly within a commit-pinned published syllabus (`U1..Um`) and exposes `is_exam_in_scope(ref, expected_commitment) -> bool` for downstream LMS or credential registries.

**Explicit Non-Goals:**
- Not a quiz or question generator.
- Does not grade student answers.
- Does not judge whether a syllabus is pedagogically "good" or accredited.

## Caps & Determinism
- `MAX_ANALYSIS_CHARS = 50_000` (no silent truncation; exceeds -> `ANALYSIS_LIMIT_EXCEEDED`, `full_coverage_verified = False`).
- `MAX_QUESTIONS = 40`, `MAX_QUESTION_CHARS = 600`, `MAX_UNITS = 60`.
- Unit extraction (`U1..Um`) and quote substring verification (`_normalize_ws(quote) in _normalize_ws(syllabus)`) run deterministically in Python.
- `_canonicalize_evaluation()` runs inside the nondet block before validator consensus.
