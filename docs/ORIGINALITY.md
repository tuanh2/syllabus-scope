# Originality

SyllabusScope is a standalone Intelligent Contract built for **academic & certification exam-to-syllabus scope verification**, distinct from existing GenLayer contracts:
- **vs. ERCComplianceGate:** ERCComplianceGate checks Solidity/EIP interface compliance; SyllabusScope extracts curriculum units (`U1..Um`) and verifies exam questions (`Q1..Qn`) with verbatim syllabus substring quotes.
- **vs. Citation / Translation / SemVer gates:** SyllabusScope operates on multi-question canonical JSON commitments (`Q1..Qn`), deterministic heading-based unit extraction, human-in-the-loop `resolve_ambiguous()` escalation, and revision tracking (`previous_commitment`).
