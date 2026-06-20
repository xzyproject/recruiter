from __future__ import annotations

from typing import Any, Literal, TypedDict


ReviewStatus = Literal["pending", "pass", "reject", "hold"]


class ResumeFile(TypedDict):
    file_name: str
    file_bytes: bytes


class ParsedResumeDict(TypedDict, total=False):
    file_name: str
    raw_text: str
    name: str
    email: str
    phone: str
    skills: list[str]
    years_of_experience: float
    education: str
    experience_summary: str
    parsed_successfully: bool
    parsing_error: str


class JDRequirementsDict(TypedDict):
    min_years: float
    required_skills: list[str]
    min_degree: str


class ScreeningDecisionDict(TypedDict):
    passed: bool
    rejection_reasons: list[str]


class CandidateScoreDict(TypedDict, total=False):
    skill_match_score: float
    experience_relevance_score: float
    potential_score: float
    total_score: float
    reasoning: str
    interview_suggestion: str
    scoring_error: str


class CandidateResultDict(TypedDict, total=False):
    file_name: str
    name: str
    email: str
    phone: str
    raw_text: str
    skills: list[str]
    years_of_experience: float
    education: str
    experience_summary: str
    parsed_successfully: bool
    parsing_error: str
    passed_hard_filter: bool
    rejection_reasons: list[str]
    skill_match_score: float
    experience_relevance_score: float
    potential_score: float
    total_score: float
    reasoning: str
    interview_suggestion: str
    scoring_error: str
    review_status: ReviewStatus
    review_notes: str


class SummaryMetricsDict(TypedDict, total=False):
    total_resumes: int
    parsed_success: int
    parsed_failed: int
    passed_count: int
    rejected_count: int
    elapsed_seconds: float
    estimated_cost: float
    rejection_rate: float


class WorkflowState(TypedDict, total=False):
    jd_text: str
    normalized_jd: str
    jd_requirements: JDRequirementsDict
    resume_files: list[ResumeFile]
    parsed_resumes: list[ParsedResumeDict]
    screening_results: list[CandidateResultDict]
    scored_candidates: list[CandidateResultDict]
    summary_metrics: SummaryMetricsDict
    batch_report: str
    warnings: list[str]
    errors: list[str]
    current_stage: str
    started_at: str
    finished_at: str
    batch_id: int | None
    llm_enabled: bool
    persisted: bool
    metadata: dict[str, Any]
