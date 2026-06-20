from __future__ import annotations

import json
import math
import re
from datetime import datetime

from config import CONFIG
from schemas import CandidateResultDict, JDRequirementsDict, ParsedResumeDict, ScreeningDecisionDict

EMAIL_RE = re.compile(r"[\w.\-+]+@[\w.\-]+\.\w+")
PHONE_RE = re.compile(r"(?:\+?86[-\s]?)?(1[3-9]\d{9})")
EXPLICIT_YEAR_PATTERNS = [
    re.compile(r"(\d+(?:\.\d+)?)\s*(?:年|years?)\s*(?:经验|工作经验|experience)?", re.IGNORECASE),
    re.compile(r"(\d+(?:\.\d+)?)\s*年以上", re.IGNORECASE),
    re.compile(r"至少\s*(\d+(?:\.\d+)?)\s*年", re.IGNORECASE),
]
YEAR_SPAN_RE = re.compile(
    r"(20\d{2})(?:[./]\d{1,2})?\s*[-至到]+\s*((?:20\d{2})(?:[./]\d{1,2})?|至今|现在|present)",
    re.IGNORECASE,
)
NAME_RE = re.compile(r"^(?:姓名|Name)[:：]\s*(.+)$", re.IGNORECASE)
IMAGE_RESUME_HINTS = ("图片格式的简历", "此简历为图片格式", "无法提取文字")
DEGREE_PATTERNS = [
    "博士",
    "phd",
    "doctor",
    "硕士",
    "研究生",
    "master",
    "mba",
    "本科",
    "学士",
    "bachelor",
    "大专",
    "专科",
    "associate",
]
NON_HARD_SKILLS = {"招聘", "产品设计", "数据分析", "爬虫"}


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def normalize_multiline_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return "\n".join(line.rstrip() for line in text.splitlines())


def extract_email(text: str) -> str:
    match = EMAIL_RE.search(text)
    return match.group(0) if match else ""


def extract_phone(text: str) -> str:
    match = PHONE_RE.search(text)
    return match.group(1) if match else ""


def extract_name(text: str, file_name: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        match = NAME_RE.match(stripped)
        if match:
            return match.group(1).strip()
        if len(stripped) <= 20 and not EMAIL_RE.search(stripped) and not PHONE_RE.search(stripped):
            return stripped.replace("简历", "").strip(" -_")
    stem = file_name.rsplit(".", 1)[0]
    return re.sub(r"[_-]+", " ", stem).strip()[:50]


def extract_years_of_experience(text: str) -> float:
    explicit_years: list[float] = []
    for pattern in EXPLICIT_YEAR_PATTERNS:
        explicit_years.extend(float(match.group(1)) for match in pattern.finditer(text))
    if explicit_years:
        return max(explicit_years)

    current_year = datetime.now().year
    spans: list[float] = []
    for match in YEAR_SPAN_RE.finditer(text):
        start = int(match.group(1))
        end_raw = match.group(2).lower()
        if end_raw in {"至今", "现在", "present"}:
            end = current_year
        else:
            end = int(end_raw[:4])
        if end >= start:
            spans.append(float(end - start))
    return max(spans) if spans else 0.0


def extract_education(text: str) -> str:
    lowered = text.lower().replace(" ", "")
    compact = text.replace(" ", "")
    for degree in DEGREE_PATTERNS:
        if degree in compact or degree in lowered:
            return degree
    return ""


def extract_skills(text: str) -> list[str]:
    lowered = text.lower()
    matched: list[str] = []
    for canonical, aliases in CONFIG.skill_aliases.items():
        if any(alias.lower() in lowered for alias in aliases):
            matched.append(canonical)
    return sorted(set(matched))


def summarize_experience(text: str, max_chars: int = 300) -> str:
    clean = normalize_text(text)
    return clean[:max_chars] + ("..." if len(clean) > max_chars else "")


def looks_like_image_resume(text: str) -> bool:
    normalized = normalize_text(text)
    return all(hint in normalized for hint in IMAGE_RESUME_HINTS[:2]) or normalized in IMAGE_RESUME_HINTS


def extract_jd_requirements(jd_text: str) -> JDRequirementsDict:
    normalized = normalize_multiline_text(jd_text)
    required_skills = [skill for skill in extract_skills(normalized) if skill not in NON_HARD_SKILLS]
    return {
        "min_years": extract_years_of_experience(normalized),
        "required_skills": required_skills,
        "min_degree": extract_education(normalized),
    }


def get_degree_rank(degree: str) -> int:
    if not degree:
        return 0
    lowered = degree.lower()
    for key, rank in CONFIG.degree_rank.items():
        if key in degree or key in lowered:
            return rank
    return 0


def hard_filter_candidate(candidate: ParsedResumeDict, jd_requirements: JDRequirementsDict) -> ScreeningDecisionDict:
    reasons: list[str] = []
    years = candidate.get("years_of_experience", 0.0)
    if jd_requirements["min_years"] and years < jd_requirements["min_years"]:
        reasons.append(f"工作年限不足（要求 {jd_requirements['min_years']:.1f} 年，候选人 {years:.1f} 年）")

    candidate_skills = set(candidate.get("skills", []))
    missing_skills = [skill for skill in jd_requirements["required_skills"] if skill not in candidate_skills]
    if missing_skills:
        reasons.append(f"缺少核心技能：{', '.join(missing_skills)}")

    required_degree_rank = get_degree_rank(jd_requirements["min_degree"])
    candidate_degree_rank = get_degree_rank(candidate.get("education", ""))
    if required_degree_rank and candidate_degree_rank < required_degree_rank:
        reasons.append(f"学历不达标（要求 {jd_requirements['min_degree']}）")

    return {"passed": not reasons, "rejection_reasons": reasons}


def estimate_batch_cost(total_input_chars: int, candidate_count: int, report_chars: int = 1200) -> float:
    input_tokens = math.ceil(total_input_chars / 3)
    output_tokens = math.ceil((candidate_count * 350 + report_chars) / 3)
    input_cost = input_tokens / 1_000_000 * CONFIG.cost.input_per_million
    output_cost = output_tokens / 1_000_000 * CONFIG.cost.output_per_million
    return round(input_cost + output_cost, 4)


def format_elapsed_seconds(seconds: float) -> str:
    if seconds < 60:
        return f"{seconds:.1f} 秒"
    minutes = int(seconds // 60)
    remainder = seconds % 60
    return f"{minutes} 分 {remainder:.1f} 秒"


def build_rejection_hint(rejection_rate: float) -> str:
    if rejection_rate == 0:
        return "当前初筛淘汰率为 0%，JD 可能偏宽松，建议补充更明确的年限或核心技能要求。"
    if rejection_rate == 1:
        return "当前初筛淘汰率为 100%，JD 可能过于严苛，建议下调门槛或放宽核心技能要求。"
    return ""


def count_rejected_candidates(candidates: list[CandidateResultDict]) -> int:
    rejected = 0
    for candidate in candidates:
        if not candidate.get("parsed_successfully", False):
            rejected += 1
            continue
        if not candidate.get("passed_hard_filter", False):
            rejected += 1
    return rejected


def safe_json_loads(content: str) -> dict:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


def merge_candidate_result(candidate: ParsedResumeDict, decision: ScreeningDecisionDict) -> CandidateResultDict:
    return {
        **candidate,
        "passed_hard_filter": decision["passed"],
        "rejection_reasons": decision["rejection_reasons"],
        "review_status": "pending",
        "review_notes": "",
    }


def compute_mock_score(candidate: CandidateResultDict, jd_requirements: JDRequirementsDict) -> dict[str, float | str]:
    candidate_skills = set(candidate.get("skills", []))
    required_skills = set(jd_requirements.get("required_skills", []))
    overlap_ratio = len(candidate_skills & required_skills) / max(len(required_skills), 1)

    years = candidate.get("years_of_experience", 0.0)
    required_years = jd_requirements.get("min_years", 0.0)
    experience_ratio = min(years / max(required_years, 1.0), 1.5)
    degree_bonus = 0.5 if get_degree_rank(candidate.get("education", "")) >= get_degree_rank(jd_requirements.get("min_degree", "")) else 0.0

    skill_match_score = round(min(10.0, 4.0 + overlap_ratio * 6.0), 1)
    experience_relevance_score = round(min(10.0, 4.0 + experience_ratio * 4.0), 1)
    potential_score = round(min(10.0, 5.0 + overlap_ratio * 2.0 + degree_bonus + (0.5 if years >= required_years else 0.0)), 1)
    total_score = round((skill_match_score + experience_relevance_score + potential_score) / 3, 1)

    reasoning = (
        f"命中 {len(candidate_skills & required_skills)}/{max(len(required_skills), 1)} 个核心技能，"
        f"年限 {years:.1f} 年，学历 {candidate.get('education') or '未识别'}。"
    )
    interview_suggestion = "建议重点追问项目复杂度、微服务设计与真实业务贡献。"
    return {
        "skill_match_score": skill_match_score,
        "experience_relevance_score": experience_relevance_score,
        "potential_score": potential_score,
        "total_score": total_score,
        "reasoning": reasoning,
        "interview_suggestion": interview_suggestion,
    }


def build_fallback_report(metrics: dict, candidates: list[CandidateResultDict], warnings: list[str]) -> str:
    passed = metrics.get("passed_count", 0)
    rejected = metrics.get("rejected_count", 0)
    total = metrics.get("total_resumes", 0)
    top_names = [candidate.get("name", candidate.get("file_name", "")) for candidate in candidates[:3]]
    top_text = "、".join(filter(None, top_names)) or "暂无推荐候选人"
    warning_text = " ".join(warnings) if warnings else "当前筛选结果分布正常。"
    return (
        f"本次共处理 {total} 份简历，通过 {passed} 份，淘汰 {rejected} 份。"
        f" 当前优先候选人为：{top_text}。"
        f" 建议围绕核心技能、项目复杂度与岗位相关性继续面试追问。{warning_text}"
    )
