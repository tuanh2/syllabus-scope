# SyllabusScope

Commit-pinned, SHA-256 digest-bound exam-to-syllabus scope verification on GenLayer Intelligent Contracts.

## 1. Deployed Contract (StudioNet)

> **Superseded Deployment:** `0x792ca7B7Ab841d9EF4592584317676eaE9678685` was superseded after steward feedback to enforce case-sensitive literal quote substring verification (preventing `"Co"` vs `"CO"` case-fold equivalence) and require verified literal quotes in `resolve_ambiguous()`.

| Field | Value |
| :--- | :--- |
| **Network** | `GenLayer StudioNet` |
| **Chain ID** | `61999` |
| **Contract Address** | `0x71F6308a85976D202b19F89760fD68941e84Df71` |
| **Deployer** | `0x6A6916cFe543A8eCA9fC62981C407d4eB997D775` |
| **Deploy Tx Hash** | `0xa788d188c1b70b4529c9033827336f14ecb44dedd67d9be8b1c9a36ef73928e5` |
| **Consensus Status** | `ACCEPTED` |

## 2. Problem & Overview

Manual exam-to-syllabus audits and brittle keyword matching fail because equivalent exam questions paraphrase syllabus concepts, while deterministic EVM contracts cannot read published curriculum documents or verify verbatim evidence quotes.

**How SyllabusScope works:**
1. Instructors register a commit-pinned `raw.githubusercontent.com` syllabus URL and its 64-char SHA-256 digest (`register_syllabus`).
2. Exams (`Q1..Qn`, `n <= 40`, each `<= 600` chars) are submitted and locked by a canonical JSON SHA-256 commitment (`submit_exam`).
3. `evaluate()` fetches the immutable syllabus bytes, recomputes SHA-256, enforces `MAX_ANALYSIS_CHARS = 50_000` without silent truncation, extracts units `U1..Um` (`m <= 60`) deterministically, and maps every `Qi` to a unit + verbatim syllabus substring quote or `OUT_OF_SCOPE` / `AMBIGUOUS`.
4. Deterministic canonicalization runs inside `evaluate()` before consensus: fabricated quotes, missing questions, or invalid unit IDs are downgraded to `AMBIGUOUS`.
5. `is_exam_in_scope(ref, expected_commitment)` returns `True` only when `IN_SCOPE`, `digest_verified`, `full_coverage_verified`, `not revoked`, and `commitment` matches.

**Explicit Non-Goals:** SyllabusScope is **not** a quiz generator, does **not** grade student answers, and does **not** certify pedagogical quality — it only verifies whether exam questions fall within the pinned syllabus.

### Verdict Labels & Landing Zones

| Label | Meaning & Landing Zone |
| :--- | :--- |
| `IN_SCOPE` | Every `Q1..Qn` maps to a valid unit with verified substring quote → `is_exam_in_scope()` passes. |
| `HAS_OUT_OF_SCOPE` | One or more questions fall outside the syllabus (listed in `out_of_scope_qids`) → exam must be revised. |
| `AMBIGUOUS` | Unclear mapping, unverified quote, or malformed model output → manual resolution via `resolve_ambiguous()`. |
| `SOURCE_UNAVAILABLE` | Syllabus URL returned non-200 or failed fetch → retryable after fixing availability; gate `False`. |
| `PROVENANCE_MISMATCH` | Fetched syllabus SHA-256 mismatches registered digest → fail-closed; gate `False`. |
| `ANALYSIS_LIMIT_EXCEEDED` | Syllabus exceeds `50,000` chars → fail-closed (`full_coverage_verified = False`); gate `False`. |

### Ambiguous Escape Hatch & Bounded Cost
- **Human Escalation (`resolve_ambiguous`):** When `verdict == "AMBIGUOUS"`, the exam registrant or contract owner can resolve each `AMBIGUOUS` question to a valid extracted unit `U_k` or `OUT_OF_SCOPE`, recording `human_resolved = True`. The gate still passes only when every question is resolved in-scope with valid digest and full coverage.
- **Bounded Cost:** Hard caps (`n <= 40` questions, `600` chars/question, `m <= 60` units, `50,000` chars syllabus) keep `evaluate()` flat-cost, while SHA-256, unit extraction, and quote substring checks execute deterministically in Python.

## 3. Repository Structure

```text
├── contracts/
│   └── SyllabusScope.py                # GenLayer Intelligent Contract (13 methods)
├── samples/
│   ├── syllabus_cs301.md               # Sample CS301 syllabus
│   ├── syllabus_long_post6000.md       # >6,000-char fixture with Unit 2 after char 6,000
│   ├── exam_in_scope.json              # In-scope exam questions fixture
│   └── exam_out_of_scope.json          # Exam fixture with out-of-scope question
├── tests/
│   ├── harness.py                      # Direct-mode GenLayer SDK mock harness
│   ├── test_url_and_provenance.py      # URL pinning, digest mismatch, 50k cap, >6k coverage
│   ├── test_scope_lifecycle.py         # IN_SCOPE, HAS_OUT_OF_SCOPE, AMBIGUOUS resolution, revisions
│   └── test_adversarial_and_revocation.py # Fake quotes, prompt injection, role auth, revocation
├── scripts/
│   ├── deploy_guide.py                 # Automated lint, test, and deploy script
│   └── interact.py                     # CLI helper for totals, lists, and SHA-256 hashing
├── docs/
│   ├── SPECIFICATION.md
│   ├── THREAT_MODEL.md
│   ├── ORIGINALITY.md
│   └── VERIFICATION.md
├── deployments/
│   └── studionet.json
├── .env.example
├── .gitignore
├── conftest.py
├── pyproject.toml
├── requirements.txt
└── README.md
```

## 4. Local Verification & CLI Usage

```powershell
$env:PYTHONUTF8=1
genvm-lint check contracts/SyllabusScope.py
pytest tests -v
genlayer network info
genlayer deploy --contract "contracts/SyllabusScope.py"
genlayer call 0x71F6308a85976D202b19F89760fD68941e84Df71 get_totals
```

## Changelog

1. **Judge-Feedback Fix (Steward Reject):** Removed `.casefold()` from quote substring verification (`_collapse_ws` now collapses whitespace only and preserves exact casing, preventing `"Co toxicity"` from matching `"CO toxicity"`), enforced `quote_verified` across both `evaluate()` and `resolve_ambiguous()`, added regression tests (`8/8` pytest passing), and redeployed to `0x71F6308a85976D202b19F89760fD68941e84Df71`.
