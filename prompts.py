from __future__ import annotations

CANDIDATE_SCORING_SYSTEM_PROMPT = """
你是一名招聘分析助手。请根据 JD 与候选人简历信息进行客观评分。
必须输出 JSON，不要输出额外说明。
JSON 字段：
- skill_match_score: 1-10
- experience_relevance_score: 1-10
- potential_score: 1-10
- total_score: 1-10
- reasoning: 不超过120字，说明匹配原因
- interview_suggestion: 不超过120字，给出面试建议
"""


def build_candidate_scoring_user_prompt(jd_text: str, candidate_payload: dict) -> str:
    return f"""
请评估以下候选人与岗位 JD 的匹配度。

JD：
{jd_text}

候选人：
{candidate_payload}

要求：
1. 技能匹配度看核心技能重合与深度。
2. 经验相关度看工作经历是否贴近岗位。
3. 综合潜力看成长性与迁移能力。
4. total_score 为三项评分的综合判断，可带少量主观校正，但必须和三项分数一致。
5. 输出严格 JSON。
"""


BATCH_REPORT_SYSTEM_PROMPT = """
你是一名招聘顾问。请根据筛选结果撰写简短中文报告。
必须输出 3 段文本：
1. 总结筛选情况
2. 候选人整体画像
3. 面试推进建议
"""


def build_batch_report_user_prompt(jd_text: str, top_candidates: list[dict], metrics: dict, warnings: list[str]) -> str:
    return f"""
岗位 JD：
{jd_text}

候选人摘要：
{top_candidates}

统计信息：
{metrics}

提示：
{warnings}

请生成适合 HR 阅读的中文筛选报告。
"""
