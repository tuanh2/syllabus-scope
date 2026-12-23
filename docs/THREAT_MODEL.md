# Threat Model

| Threat | Mitigation |
| :--- | :--- |
| Mutable branch URL (`main`/`master`) | `_validate_commit_url` enforces `https://raw.githubusercontent.com/<owner>/<repo>/<40-hex-sha>/<path>` and rejects `?`, `#`, `@`, `..`, `\`. |
| Post-registration syllabus tampering | `evaluate()` recomputes `hashlib.sha256(raw_bytes).hexdigest()` and fails closed to `PROVENANCE_MISMATCH`. |
| Silent truncation hiding late units (`[:6000]`) | Full document up to `50,000` chars analyzed; >50k fails closed to `ANALYSIS_LIMIT_EXCEEDED`. |
| Prompt injection inside exam/syllabus | Fenced under `<UNTRUSTED_SYLLABUS>` and `<UNTRUSTED_EXAM>` as data only; deterministic substring quote + unit ID check rejects ungrounded `IN_SCOPE` claims. |
| Hallucinated syllabus quote | `_canonicalize_evaluation` verifies normalized quote is a >=6-char substring of the fetched syllabus and unit ID is in `U1..Um`, downgrading mismatches to `AMBIGUOUS`. |
| Unauthorized override/revocation | `resolve_ambiguous` and `revoke_exam` enforce `registrant` or `owner` via `gl.message.sender_address`. |
