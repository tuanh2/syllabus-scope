# Verification Report

## 1. Static Lint & Direct-Mode Unit Tests
- `genvm-lint check contracts/SyllabusScope.py`: `✓ Lint passed (3 checks)`, `✓ Validation passed`, `Contract: SyllabusScope`, `Methods: 13 (8 view, 5 write)`.
- `pytest tests -v`: `7 passed in 0.08s` (`test_url_and_provenance.py`, `test_scope_lifecycle.py`, `test_adversarial_and_revocation.py`).

## 2. StudioNet Deployment & Schema Verification
- **Contract Address:** `0x2d9124452AaF61EBb20Cf0463eDFb079EFe2B289`
- **Deploy Tx Hash:** `0xda6675a5ce4f816888268b61474c8567d7678668396e278c0b10986e0c9ebe6c` (`ACCEPTED`)
- **Schema Check:** All 13 methods (`8` view, `5` write) verified via `genlayer schema`.
- **Live Readback:** `get_owner` -> `0x6A6916cFe543A8eCA9fC62981C407d4eB997D775`, `get_totals` -> `{ exams: 0, syllabuses: 0 }`.
