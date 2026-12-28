# Verification Report

## 1. Static Lint & Direct-Mode Unit Tests
- `genvm-lint check contracts/SyllabusScope.py`: `✓ Lint passed (3 checks)`, `✓ Validation passed`, `Contract: SyllabusScope`, `Methods: 13 (8 view, 5 write)`.
- `pytest tests -v`: `8 passed in 0.21s` (including `test_steward_regression_case_sensitive_literal_quote_co_vs_co`).

## 2. Current StudioNet Deployment (Post-Steward Fix)
- **Contract Address:** `0x71F6308a85976D202b19F89760fD68941e84Df71`
- **Deploy Tx Hash:** `0xa788d188c1b70b4529c9033827336f14ecb44dedd67d9be8b1c9a36ef73928e5` (`ACCEPTED`)
- **Explorer:** https://explorer-studio.genlayer.com/address/0x71F6308a85976D202b19F89760fD68941e84Df71
- *Supersedes:* `0x792ca7B7Ab841d9EF4592584317676eaE9678685`

## 3. Steward Regression E2E Cases (StudioNet)

| Steward Case | Write Tx Hash | Readback Result |
| :--- | :--- | :--- |
| `register_syllabus` (`chem201-stew`) | `0xfb9fa2a7072558b9f9572c6e68441395777695ae37805abbbfe1912d7fc4fb7a` | Registered `syllabus_chem201.md` (`CO toxicity`) + SHA-256 |
| `evaluate` (`chem-co-exact`: `"CO toxicity"`) | `0x06948b07e2d4e9d6a4a100c66ecdb6060e73814215ec34498b0b4d078d7f757b` | `IN_SCOPE`, `is_exam_in_scope = true` |
| `evaluate` (`chem-co-bad`: `"Co toxicity"` cobalt) | `0x981d72055fc08f4e3cc557e4469fb279aad68de3f809a6ddf4c96c10332491cb` | `HAS_OUT_OF_SCOPE`, `is_exam_in_scope = false` |
