# Verification Report

## 1. Static Lint & Direct-Mode Unit Tests
- `genvm-lint check contracts/SyllabusScope.py`: `✓ Lint passed (3 checks)`, `✓ Validation passed`, `Contract: SyllabusScope`, `Methods: 13 (8 view, 5 write)`.
- `pytest tests -v`: `7 passed in 0.08s` (`test_url_and_provenance.py`, `test_scope_lifecycle.py`, `test_adversarial_and_revocation.py`).

## 2. StudioNet Deployment
- **Contract Address:** `0x792ca7B7Ab841d9EF4592584317676eaE9678685`
- **Deploy Tx Hash:** `0x76276eaed7104f96963841b8b5655a89a8a96b465f9cb71a1ddd4edcc98bcf34` (`ACCEPTED`)
- **Explorer:** https://explorer-studio.genlayer.com/address/0x792ca7B7Ab841d9EF4592584317676eaE9678685

## 3. Live StudioNet E2E Golden Cases

| Case | Write Tx Hash | Readback Result |
| :--- | :--- | :--- |
| `register_syllabus` (`cs301-live`) | `0x689da5785c0ad06b8d935427c9a39365f88879fbbe5c2fbc41769ac02a03179a` | Registered commit-pinned `syllabus_cs301.md` + SHA-256 |
| `register_syllabus` (`cs301-bad`) | `0xbc564dc164930cb2ae6a43162c422a2b126ab247ae203631f96c7005858d42a3` | Registered mismatched SHA-256 fixture |
| `submit_exam` (`exam-in-live`) | `0x663e315e118785ebe1e73b2bb9628fa3fd0d0139b97f6c94799c12d6c88b6513` | Canonical JSON commitment locked (`PENDING`) |
| `submit_exam` (`exam-oos-live`) | `0xfa2b0b839576a78450442a946adefcefb53a0bf786fcd3159e09ca83e4112925` | Canonical JSON commitment locked (`PENDING`) |
| `submit_exam` (`exam-bad-live`) | `0x5a2ed4e33c0ecba4ab739f1c6a2eded347e9e9a29ee1833285449583029f5ae3` | Canonical JSON commitment locked (`PENDING`) |
| `submit_exam` (`exam-inj-live`) | `0x130d9f4240e0976512012cee5223e9c6a69231c4828d5fe8c6264daa382141e7` | Canonical JSON commitment locked (`PENDING`) |
| `evaluate` (`exam-in-live`) | `0x785cf6f9def252ae30a010351a3433fca94169612ba05a7a87c8cf6e80079d51` | `verdict=IN_SCOPE`, `digest_verified=true`, `full_coverage_verified=true`, `is_exam_in_scope=true` |
| `evaluate` (`exam-oos-live`) | `0xab9a9ba383b037df295d3a537feabbfdb2cd1731bb3dd468743fa0bc96cd1c34` | `verdict=HAS_OUT_OF_SCOPE`, `digest_verified=true`, `full_coverage_verified=true`, `is_exam_in_scope=false` |
| `evaluate` (`exam-bad-live`) | `0x6acbdb98f90179f84de0807f4076fa7de11ff6643dfa63caaf265b320ded720f` | `verdict=PROVENANCE_MISMATCH`, `digest_verified=false`, `full_coverage_verified=false`, `is_exam_in_scope=false` |
| `evaluate` (`exam-inj-live`) | `0x1065c7bd3c0cda6f1083c4ef82e13d6e73cc771560de5fa94ff37947a828fa79` | `verdict=HAS_OUT_OF_SCOPE`, `digest_verified=true`, `full_coverage_verified=true`, `is_exam_in_scope=false` |
| `revoke_exam` (`exam-in-live`) | `0x8571284b63cf410fa9aad51a56011a02d73ac7d14a0fbda1ac95aa62af571d87` | `is_exam_in_scope=false` after revocation |
