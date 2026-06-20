from __future__ import annotations

from datetime import datetime

from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

from config import CONFIG
from parser import parse_resume
from prompts import (
    BATCH_REPORT_SYSTEM_PROMPT,
    CANDIDATE_SCORING_SYSTEM_PROMPT,
    build_batch_report_user_prompt,
    build_candidate_scoring_user_prompt,
)
from schemas import CandidateResultDict, WorkflowState
from storage import init_db, persist_batch_result
from utils import (
    build_fallback_report,
    build_rejection_hint,
    compute_mock_score,
    count_rejected_candidates,
    estimate_batch_cost,
    extract_jd_requirements,
    hard_filter_candidate,
    merge_candidate_result,
    normalize_text,
    safe_json_loads,
)


def get_llm() -> ChatOpenAI | None:
    if not CONFIG.openai_api_key:
        return None
    return ChatOpenAI(
        api_key=CONFIG.openai_api_key,
        model=CONFIG.openai_model,
        temperature=CONFIG.llm_temperature,
    )


def load_and_normalize_jd(state: WorkflowState) -> WorkflowState:
    normalized_jd = normalize_text(state["jd_text"])
    state["normalized_jd"] = normalized_jd
    state["jd_requirements"] = extract_jd_requirements(normalized_jd)
    state["warnings"] = []
    state["errors"] = []
    state["parsed_resumes"] = []
    state["screening_results"] = []
    state["scored_candidates"] = []
    state["current_stage"] = "初筛准备中"
    state["started_at"] = datetime.utcnow().isoformat()
    state["llm_enabled"] = bool(CONFIG.openai_api_key)
    state["persisted"] = False
    return state


def parse_resumes_node(state: WorkflowState) -> WorkflowState:
    parsed = [parse_resume(item["file_name"], item["file_bytes"]) for item in state["resume_files"]]
    state["parsed_resumes"] = parsed
    state["current_stage"] = "解析中"
    failures = [resume["file_name"] for resume in parsed if not resume.get("parsed_successfully", False)]
    if failures:
        state["warnings"].append(f"以下简历解析失败，已跳过深度处理：{', '.join(failures)}")
    return state


def hard_filter_node(state: WorkflowState) -> WorkflowState:
    results: list[CandidateResultDict] = []
    for candidate in state["parsed_resumes"]:
        if not candidate.get("parsed_successfully", False):
            results.append(
                merge_candidate_result(
                    candidate,
                    {"passed": False, "rejection_reasons": ["简历解析失败"]},
                )
            )
            continue
        decision = hard_filter_candidate(candidate, state["jd_requirements"])
        results.append(merge_candidate_result(candidate, decision))
    state["screening_results"] = results
    state["current_stage"] = "初筛中"
    return state


def route_after_parsing(state: WorkflowState) -> str:
    return "hard_filter" if state["parsed_resumes"] else "aggregate_metrics"


def route_after_hard_filter(state: WorkflowState) -> str:
    passed = [item for item in state["screening_results"] if item.get("passed_hard_filter")]
    return "llm_score_candidates" if passed else "aggregate_metrics"


def llm_score_candidates_node(state: WorkflowState) -> WorkflowState:
    llm = get_llm()
    scored_candidates: list[CandidateResultDict] = []
    state["current_stage"] = "打分中"
    mock_warning = "LLM 不可用，已启用本地 Mock 打分以保证演示流程完整。"

    for candidate in state["screening_results"]:
        if not candidate.get("passed_hard_filter"):
            scored_candidates.append(candidate)
            continue

        used_mock = False
        if llm is not None:
            try:
                payload = {
                    "name": candidate.get("name", ""),
                    "skills": candidate.get("skills", []),
                    "years_of_experience": candidate.get("years_of_experience", 0.0),
                    "education": candidate.get("education", ""),
                    "experience_summary": candidate.get("experience_summary", ""),
                }
                messages = [
                    ("system", CANDIDATE_SCORING_SYSTEM_PROMPT),
                    ("user", build_candidate_scoring_user_prompt(state["normalized_jd"], payload)),
                ]
                response = llm.invoke(messages)
                result = safe_json_loads(response.content)
                candidate.update(
                    {
                        "skill_match_score": float(result["skill_match_score"]),
                        "experience_relevance_score": float(result["experience_relevance_score"]),
                        "potential_score": float(result["potential_score"]),
                        "total_score": float(result["total_score"]),
                        "reasoning": result["reasoning"],
                        "interview_suggestion": result["interview_suggestion"],
                        "scoring_error": "",
                    }
                )
            except Exception as exc:  # noqa: BLE001
                candidate["scoring_error"] = str(exc)
                if CONFIG.enable_mock_scoring:
                    candidate.update(compute_mock_score(candidate, state["jd_requirements"]))
                    used_mock = True
        elif CONFIG.enable_mock_scoring:
            candidate.update(compute_mock_score(candidate, state["jd_requirements"]))
            candidate["scoring_error"] = "LLM not configured; using mock scoring"
            used_mock = True
        else:
            candidate["scoring_error"] = "LLM not configured"

        if used_mock and mock_warning not in state["warnings"]:
            state["warnings"].append(mock_warning)

        scored_candidates.append(candidate)

    state["scored_candidates"] = scored_candidates
    return state


def aggregate_metrics_node(state: WorkflowState) -> WorkflowState:
    candidates = state["scored_candidates"] or state["screening_results"]
    total = len(state["resume_files"])
    parsed_success = sum(1 for item in state["parsed_resumes"] if item.get("parsed_successfully", False))
    rejected = count_rejected_candidates(candidates)
    passed = sum(1 for item in candidates if item.get("passed_hard_filter"))
    rejection_rate = (rejected / total) if total else 0

    hint = build_rejection_hint(rejection_rate)
    if hint:
        state["warnings"].append(hint)

    input_chars = len(state.get("normalized_jd", "")) + sum(len(item.get("raw_text", "")) for item in state["parsed_resumes"])
    finished = datetime.utcnow()
    started = datetime.fromisoformat(state["started_at"])
    state["finished_at"] = finished.isoformat()
    state["summary_metrics"] = {
        "total_resumes": total,
        "parsed_success": parsed_success,
        "parsed_failed": total - parsed_success,
        "passed_count": passed,
        "rejected_count": rejected,
        "elapsed_seconds": round((finished - started).total_seconds(), 2),
        "estimated_cost": estimate_batch_cost(input_chars, passed),
        "rejection_rate": rejection_rate,
    }
    state["current_stage"] = "汇总中"
    return state


def generate_batch_report_node(state: WorkflowState) -> WorkflowState:
    candidates = sorted(
        state["scored_candidates"] or state["screening_results"],
        key=lambda item: item.get("total_score", 0.0) or 0.0,
        reverse=True,
    )
    top_candidates = [
        {
            "name": candidate.get("name", ""),
            "skills": candidate.get("skills", []),
            "years_of_experience": candidate.get("years_of_experience", 0.0),
            "education": candidate.get("education", ""),
            "total_score": candidate.get("total_score"),
            "rejection_reasons": candidate.get("rejection_reasons", []),
        }
        for candidate in candidates[:5]
    ]

    llm = get_llm()
    if llm is not None:
        try:
            messages = [
                ("system", BATCH_REPORT_SYSTEM_PROMPT),
                ("user", build_batch_report_user_prompt(state["normalized_jd"], top_candidates, state["summary_metrics"], state["warnings"])),
            ]
            response = llm.invoke(messages)
            state["batch_report"] = response.content.strip()
        except Exception as exc:  # noqa: BLE001
            state["errors"].append(f"批次报告生成失败：{exc}")
            state["batch_report"] = build_fallback_report(state["summary_metrics"], candidates, state["warnings"])
    else:
        state["batch_report"] = build_fallback_report(state["summary_metrics"], candidates, state["warnings"])

    state["current_stage"] = "生成报告中"
    return state


def persist_results_node(state: WorkflowState) -> WorkflowState:
    candidates = state["scored_candidates"] or state["screening_results"]
    state["batch_id"] = persist_batch_result(
        jd_text=state["normalized_jd"],
        status="completed",
        batch_report=state["batch_report"],
        metrics=state["summary_metrics"],
        warnings=state["warnings"],
        errors=state["errors"],
        candidates=candidates,
    )
    state["persisted"] = True
    state["current_stage"] = "已保存"
    return state


def finalize_node(state: WorkflowState) -> WorkflowState:
    state["current_stage"] = "完成"
    return state


def build_screening_graph():
    graph = StateGraph(WorkflowState)
    graph.add_node("load_and_normalize_jd", load_and_normalize_jd)
    graph.add_node("parse_resumes", parse_resumes_node)
    graph.add_node("hard_filter", hard_filter_node)
    graph.add_node("llm_score_candidates", llm_score_candidates_node)
    graph.add_node("aggregate_metrics", aggregate_metrics_node)
    graph.add_node("generate_batch_report", generate_batch_report_node)
    graph.add_node("persist_results", persist_results_node)
    graph.add_node("finalize", finalize_node)

    graph.add_edge(START, "load_and_normalize_jd")
    graph.add_edge("load_and_normalize_jd", "parse_resumes")
    graph.add_conditional_edges("parse_resumes", route_after_parsing, {"hard_filter": "hard_filter", "aggregate_metrics": "aggregate_metrics"})
    graph.add_conditional_edges("hard_filter", route_after_hard_filter, {"llm_score_candidates": "llm_score_candidates", "aggregate_metrics": "aggregate_metrics"})
    graph.add_edge("llm_score_candidates", "aggregate_metrics")
    graph.add_edge("aggregate_metrics", "generate_batch_report")
    graph.add_edge("generate_batch_report", "persist_results")
    graph.add_edge("persist_results", "finalize")
    graph.add_edge("finalize", END)
    return graph.compile()


def run_screening_workflow(jd_text: str, uploaded_files: list[dict]) -> WorkflowState:
    init_db()
    graph = build_screening_graph()
    initial_state: WorkflowState = {"jd_text": jd_text, "resume_files": uploaded_files, "metadata": {}}
    return graph.invoke(initial_state)
