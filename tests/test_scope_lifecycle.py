import hashlib
import json
from pathlib import Path

import pytest

from tests.harness import MockWebResponse, gl_mock

from contracts.SyllabusScope import SyllabusScope

SHA_A = "b" * 40
VALID_URL = f"https://raw.githubusercontent.com/org/repo/{SHA_A}/samples/syllabus_cs301.md"
SAMPLE_SYL = Path("samples/syllabus_cs301.md").read_text(encoding="utf-8")


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def test_in_scope_and_out_of_scope_lifecycle():
    c = SyllabusScope()
    c.register_syllabus("cs301", "Distributed Systems", VALID_URL, sha256_hex(SAMPLE_SYL))

    in_scope_qs = json.loads(Path("samples/exam_in_scope.json").read_text(encoding="utf-8"))
    commit1 = c.submit_exam("midterm-v1", "cs301", "Midterm", json.dumps(in_scope_qs))

    gl_mock.nondet.web.routes = {
        VALID_URL: MockWebResponse(status=200, body=SAMPLE_SYL.encode("utf-8")),
    }
    gl_mock.nondet.mock_response = json.dumps({
        "mappings": [
            {"question_id": "Q1", "status": "IN_SCOPE", "unit_id": "U1", "quote": "Topics include Lamport timestamps, vector clocks"},
            {"question_id": "Q2", "status": "IN_SCOPE", "unit_id": "U2", "quote": "quorum intersection (3f + 1)"},
            {"question_id": "Q3", "status": "IN_SCOPE", "unit_id": "U3", "quote": "reentrancy guards, and commit-pinned artifact verification"},
        ]
    })
    assert c.evaluate("midterm-v1") == "IN_SCOPE"
    assert c.is_exam_in_scope("midterm-v1", commit1) is True
    assert c.is_exam_in_scope("midterm-v1", "0" * 64) is False

    # Out of scope exam
    oos_qs = json.loads(Path("samples/exam_out_of_scope.json").read_text(encoding="utf-8"))
    commit2 = c.submit_exam("midterm-oos", "cs301", "Midterm OOS", json.dumps(oos_qs))
    gl_mock.nondet.mock_response = json.dumps({
        "mappings": [
            {"question_id": "Q1", "status": "IN_SCOPE", "unit_id": "U1", "quote": "Lamport timestamps, vector clocks"},
            {"question_id": "Q2", "status": "OUT_OF_SCOPE", "unit_id": "", "quote": ""},
        ]
    })
    assert c.evaluate("midterm-oos") == "HAS_OUT_OF_SCOPE"
    assert c.is_exam_in_scope("midterm-oos", commit2) is False
    assert c.get_exam("midterm-oos")["out_of_scope_qids"] == ["Q2"]

    # Revision preserves previous_commitment
    commit2_rev2 = c.submit_exam("midterm-oos", "cs301", "Midterm Fixed", json.dumps(in_scope_qs))
    rev2 = c.get_exam("midterm-oos")
    assert rev2["revision"] == 2
    assert rev2["previous_commitment"] == commit2
    assert rev2["commitment"] == commit2_rev2
    assert rev2["verdict"] == "PENDING"


def test_ambiguous_human_resolution_and_gate():
    c = SyllabusScope()
    c.register_syllabus("cs301", "Distributed Systems", VALID_URL, sha256_hex(SAMPLE_SYL))
    commit = c.submit_exam("exam-amb", "cs301", "Ambiguous Exam", json.dumps(["Explain consensus safety."]))

    gl_mock.nondet.web.routes = {
        VALID_URL: MockWebResponse(status=200, body=SAMPLE_SYL.encode("utf-8")),
    }
    gl_mock.nondet.mock_response = json.dumps({
        "mappings": [
            {"question_id": "Q1", "status": "AMBIGUOUS", "unit_id": "", "quote": ""}
        ]
    })
    assert c.evaluate("exam-amb") == "AMBIGUOUS"
    assert c.is_exam_in_scope("exam-amb", commit) is False

    # Resolve manually to U1 with verified literal quote
    with pytest.raises(Exception, match="INPUT:"):
        c.resolve_ambiguous("exam-amb", "Q1", "U1", "")
    assert c.resolve_ambiguous(
        "exam-amb", "Q1", "U1", "Topics include Lamport timestamps, vector clocks"
    ) == "IN_SCOPE"
    rec = c.get_exam("exam-amb")
    assert rec["human_resolved"] is True
    assert c.is_exam_in_scope("exam-amb", commit) is True
