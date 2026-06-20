from __future__ import annotations

import pandas as pd
import streamlit as st

from config import CONFIG
from graph import run_screening_workflow
from storage import get_batch_details, init_db, list_batch_runs, update_candidate_review
from utils import format_elapsed_seconds

st.set_page_config(page_title="Recruiter Agent", page_icon=":briefcase:", layout="wide")

init_db()


def render_metrics(metrics: dict) -> None:
    cols = st.columns(5)
    cols[0].metric("总简历数", metrics.get("total_resumes", 0))
    cols[1].metric("通过数", metrics.get("passed_count", 0))
    cols[2].metric("淘汰数", metrics.get("rejected_count", 0))
    cols[3].metric("总耗时", format_elapsed_seconds(metrics.get("elapsed_seconds", 0.0)))
    cols[4].metric("预估成本", f"${metrics.get('estimated_cost', 0.0):.4f}")


def build_candidate_dataframe(candidates: list[dict]) -> pd.DataFrame:
    rows = [
        {
            "姓名": candidate.get("name", ""),
            "文件名": candidate.get("file_name", ""),
            "邮箱": candidate.get("email", ""),
            "手机号": candidate.get("phone", ""),
            "技能": ", ".join(candidate.get("skills", [])),
            "年限": candidate.get("years_of_experience", 0.0),
            "学历": candidate.get("education", ""),
            "初筛结果": "通过" if candidate.get("passed_hard_filter") else "淘汰",
            "总分": candidate.get("total_score"),
            "复核状态": candidate.get("review_status", "pending"),
        }
        for candidate in candidates
    ]
    frame = pd.DataFrame(rows)
    if not frame.empty and "总分" in frame.columns:
        frame = frame.sort_values(by="总分", ascending=False, na_position="last")
    return frame


def render_candidate_details(candidates: list[dict], allow_review_updates: bool = False) -> None:
    for index, candidate in enumerate(candidates, start=1):
        title = f"{index}. {candidate.get('name', candidate.get('file_name', '候选人'))}"
        with st.expander(title, expanded=False):
            st.write(f"文件：{candidate.get('file_name', '')}")
            st.write(f"联系方式：{candidate.get('email', '')} / {candidate.get('phone', '')}")
            st.write(f"技能：{', '.join(candidate.get('skills', [])) or '未识别'}")
            st.write(f"工作年限：{candidate.get('years_of_experience', 0.0)} 年")
            st.write(f"学历：{candidate.get('education', '') or '未识别'}")
            st.write(f"初筛结果：{'通过' if candidate.get('passed_hard_filter') else '淘汰'}")
            if candidate.get("rejection_reasons"):
                st.warning("；".join(candidate["rejection_reasons"]))
            if candidate.get("total_score") is not None:
                st.write(
                    f"评分：技能 {candidate.get('skill_match_score')} / 经验 {candidate.get('experience_relevance_score')} / "
                    f"潜力 {candidate.get('potential_score')} / 总分 {candidate.get('total_score')}"
                )
            if candidate.get("reasoning"):
                st.info(candidate["reasoning"])
            if candidate.get("interview_suggestion"):
                st.success(candidate["interview_suggestion"])
            if candidate.get("scoring_error"):
                st.caption(f"评分备注：{candidate['scoring_error']}")
            if candidate.get("experience_summary"):
                st.caption(candidate["experience_summary"])

            if allow_review_updates and candidate.get("id"):
                with st.form(f"review_{candidate['id']}"):
                    review_status = st.selectbox(
                        "人工复核状态",
                        options=list(CONFIG.review_statuses),
                        index=list(CONFIG.review_statuses).index(candidate.get("review_status", "pending")),
                        key=f"status_{candidate['id']}",
                    )
                    review_notes = st.text_area("复核备注", value=candidate.get("review_notes", ""), key=f"notes_{candidate['id']}")
                    if st.form_submit_button("保存复核"):
                        update_candidate_review(candidate["id"], review_status, review_notes)
                        st.success("复核状态已保存。")


def main() -> None:
    st.title("智能招聘筛选 Agent")
    st.caption("面向创业公司 HR 的轻量级简历初筛与智能评分工具")

    if not CONFIG.openai_api_key:
        st.warning("未配置 OPENAI_API_KEY。系统将自动使用本地 Mock 打分，保证完整演示。")

    jd_text = st.text_area("职位 JD", height=220, placeholder="粘贴职位描述，建议包含年限、技能、学历等要求。")
    uploaded_files = st.file_uploader("上传简历（支持 PDF / DOCX）", type=["pdf", "docx"], accept_multiple_files=True)
    status_placeholder = st.empty()

    if st.button("开始筛选", type="primary", use_container_width=True):
        if not jd_text.strip():
            st.error("请先输入 JD。")
            st.stop()
        if not uploaded_files:
            st.error("请至少上传一份简历。")
            st.stop()
        if len(uploaded_files) > CONFIG.max_files_per_batch:
            st.error(f"单批次最多上传 {CONFIG.max_files_per_batch} 份简历。")
            st.stop()

        payloads = [{"file_name": file.name, "file_bytes": file.getvalue()} for file in uploaded_files]
        with st.spinner("正在执行招聘筛选流程..."):
            status_placeholder.info("解析中 -> 初筛中 -> 打分中 -> 完成")
            final_state = run_screening_workflow(jd_text, payloads)

        status_placeholder.success(f"处理完成，当前状态：{final_state.get('current_stage', '完成')}")
        render_metrics(final_state.get("summary_metrics", {}))

        for warning in final_state.get("warnings", []):
            st.warning(warning)
        for error in final_state.get("errors", []):
            st.error(error)

        st.subheader("筛选报告")
        st.write(final_state.get("batch_report", ""))

        candidates = final_state.get("scored_candidates") or final_state.get("screening_results", [])
        st.subheader("候选人排名")
        st.dataframe(build_candidate_dataframe(candidates), use_container_width=True, hide_index=True)
        render_candidate_details(candidates)

    st.divider()
    st.subheader("历史记录")
    history = list_batch_runs(limit=15)
    if not history:
        st.caption("暂无历史筛选记录。")
        return

    history_df = pd.DataFrame(
        [
            {
                "批次 ID": row["id"],
                "创建时间": row["created_at"],
                "状态": row["status"],
                "总简历数": row["total_resumes"],
                "通过数": row["passed_count"],
                "淘汰数": row["rejected_count"],
                "成本": row["estimated_cost"],
                "耗时(秒)": row["elapsed_seconds"],
            }
            for row in history
        ]
    )
    st.dataframe(history_df, use_container_width=True, hide_index=True)

    batch_options = {f"批次 {row['id']}": row["id"] for row in history}
    selected_batch_label = st.selectbox("查看历史批次详情", options=list(batch_options.keys()))
    selected_batch = get_batch_details(batch_options[selected_batch_label])
    if selected_batch:
        render_metrics(selected_batch["metrics"])
        for warning in selected_batch.get("warnings", []):
            st.warning(warning)
        for error in selected_batch.get("errors", []):
            st.error(error)
        st.write(selected_batch.get("batch_report", ""))
        st.dataframe(build_candidate_dataframe(selected_batch["candidates"]), use_container_width=True, hide_index=True)
        render_candidate_details(selected_batch["candidates"], allow_review_updates=True)


if __name__ == "__main__":
    main()
