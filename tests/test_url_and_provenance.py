import hashlib
import json
from pathlib import Path

import pytest
from tests.harness import MockWebResponse, gl_mock

from contracts.SyllabusScope import MAX_ANALYSIS_CHARS, SyllabusScope, _extract_units

SHA_A = "a" * 40
VALID_URL = f"https://raw.githubusercontent.com/org/repo/{SHA_A}/samples/syllabus_cs301.md"
SAMPLE_SYL = Path("samples/syllabus_cs301.md").read_text(encoding="utf-8")
POST6000_SYL = Path("samples/syllabus_long_post6000.md").read_text(encoding="utf-8")


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def test_rejects_branch_urls_and_bad_digests():
    c = SyllabusScope()
    with pytest.raises(Exception, match="INPUT:"):
        c.register_syllabus(
            "syl-branch",
            "Branch URL",
            "https://raw.githubusercontent.com/org/repo/main/syllabus.md",
            "0" * 64,
        )
    with pytest.raises(Exception, match="INPUT:"):
        c.register_syllabus(
            "syl-query",
            "Query URL",
            f"{VALID_URL}?raw=1",
            "0" * 64,
        )
    with pytest.raises(Exception, match="INPUT:"):
        c.register_syllabus("syl-bad-sha", "Bad Digest", VALID_URL, "not-a-sha")


def test_provenance_mismatch_and_source_unavailable():
    c = SyllabusScope()
    c.register_syllabus("syl-1", "CS301", VALID_URL, sha256_hex(SAMPLE_SYL))
    commit = c.submit_exam("exam-1", "syl-1", "Midterm", json.dumps(["Explain Lamport timestamps."]))

    gl_mock.nondet.web.routes = {
        VALID_URL: MockWebResponse(status=200, body=b"TAMPERED SYLLABUS"),
    }
    assert c.evaluate("exam-1") == "PROVENANCE_MISMATCH"
    assert c.is_exam_in_scope("exam-1", commit) is False

    gl_mock.nondet.web.routes = {
        VALID_URL: MockWebResponse(status=503, body=b"Service Unavailable"),
    }
    assert c.evaluate("exam-1") == "SOURCE_UNAVAILABLE"
    assert c.is_exam_in_scope("exam-1", commit) is False


def test_50k_limit_fail_closed_and_post6000_full_coverage():
    c = SyllabusScope()
    huge_syl = "# Unit 1: Intro\n" + ("word " * 10_050)
    assert len(huge_syl) > MAX_ANALYSIS_CHARS
    c.register_syllabus("syl-huge", "Huge", VALID_URL, sha256_hex(huge_syl))
    commit_huge = c.submit_exam("exam-huge", "syl-huge", "Exam", json.dumps(["What is Unit 1?"]))

    gl_mock.nondet.web.routes = {
        VALID_URL: MockWebResponse(status=200, body=huge_syl.encode("utf-8")),
    }
    assert c.evaluate("exam-huge") == "ANALYSIS_LIMIT_EXCEEDED"
    ex = c.get_exam("exam-huge")
    assert ex["full_coverage_verified"] is False
    assert c.is_exam_in_scope("exam-huge", commit_huge) is False

    # Post-6000 char unit must be extracted and verifiable (no silent [:6000] truncation)
    units = _extract_units(POST6000_SYL)
    assert len(units) == 3
    assert units[2]["id"] == "U3"
    c.register_syllabus("syl-6k", "CS401", VALID_URL, sha256_hex(POST6000_SYL))
    commit_6k = c.submit_exam("exam-6k", "syl-6k", "ZK Exam", json.dumps(["Explain Groth16 verification."]))
    gl_mock.nondet.web.routes = {
        VALID_URL: MockWebResponse(status=200, body=POST6000_SYL.encode("utf-8")),
    }
    gl_mock.nondet.mock_response = json.dumps({
        "mappings": [
            {
                "question_id": "Q1",
                "status": "IN_SCOPE",
                "unit_id": "U3",
                "quote": "Covers zk-SNARK arithmetic circuits, Groth16 verification",
            }
        ]
    })
    assert c.evaluate("exam-6k") == "IN_SCOPE"
    assert c.is_exam_in_scope("exam-6k", commit_6k) is True
