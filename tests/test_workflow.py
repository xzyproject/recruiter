from __future__ import annotations

from pathlib import Path

from generate_test_resumes import main as generate_resumes
from graph import run_screening_workflow
from parser import parse_resume


TEST_JD = """
高级 Python 后端工程师
要求：
1. 本科及以上学历；
2. 3年以上 Python 后端开发经验；
3. 熟悉微服务架构、MySQL、Redis、Docker；
4. 有电商、招聘、AI应用或自动化平台项目经验优先。
"""


def load_resume_payloads() -> list[dict]:
    generate_resumes()
    base = Path("test_resumes")
    return [{"file_name": path.name, "file_bytes": path.read_bytes()} for path in sorted(base.iterdir())]


def test_parse_resume_extracts_expected_fields_for_docx() -> None:
    payload = next(item for item in load_resume_payloads() if item["file_name"] == "resume_02.docx")
    result = parse_resume(payload["file_name"], payload["file_bytes"])
    assert result["parsed_successfully"] is True
    assert result["name"] == "李沐晨"
    assert result["education"] == "本科"
    assert result["years_of_experience"] >= 2.0
    assert "python" in result["skills"]


def test_image_resume_is_marked_as_failed_parse() -> None:
    payload = next(item for item in load_resume_payloads() if item["file_name"] == "resume_12.pdf")
    result = parse_resume(payload["file_name"], payload["file_bytes"])
    assert result["parsed_successfully"] is False
    assert "Image-based resume" in result["parsing_error"]


def test_workflow_generates_ranked_candidates_with_mock_scores() -> None:
    state = run_screening_workflow(TEST_JD, load_resume_payloads())
    candidates = state["scored_candidates"] or state["screening_results"]
    passed = [candidate for candidate in candidates if candidate.get("passed_hard_filter")]

    assert state["current_stage"] == "完成"
    assert state["summary_metrics"]["total_resumes"] == 12
    assert state["summary_metrics"]["passed_count"] >= 2
    assert any("Mock 打分" in warning for warning in state["warnings"])
    assert passed
    assert all(candidate.get("total_score") is not None for candidate in passed)
    assert passed[0].get("name") in {"陈宇航", "Emily Zhang", "黄志鹏"}
