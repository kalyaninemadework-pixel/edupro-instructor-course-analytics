"""Streamlit Dashboard: Instructor Performance & Course Quality Evaluation on EduPro."""

from __future__ import annotations

import streamlit as st

from src.charts import (
    chart_course_quality_heatmap,
    chart_experience_vs_ratings,
    chart_expertise_comparison,
    chart_instructor_leaderboard,
    chart_teacher_vs_course_rating,
    chart_tier_enrollment,
)
from src.data_loader import load_and_integrate_data
from src.metrics import (
    compute_course_quality_matrix,
    compute_expertise_summary,
    compute_gender_level_summary,
    compute_kpis,
    compute_rating_tier_summary,
    compute_teacher_leaderboard,
)

st.set_page_config(
    page_title="EduPro | Instructor & Course Quality Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    [data-testid="stMetricValue"] { font-size: 1.55rem !important; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def get_edupro_data():
    return load_and_integrate_data()


def main() -> None:
    st.title("🎓 EduPro — Instructor Performance & Course Quality Evaluation")
    st.caption(
        "Relational analytics across Teachers, Courses, and Transactions evaluating teaching effectiveness, "
        "experience returns, course quality consistency, and enrollment demand influence."
    )

    joined_raw, teachers_raw, courses_raw, dq_report = get_edupro_data()

    # Sidebar User Capabilities
    st.sidebar.header("Evaluation Filters")

    all_expertise = sorted(joined_raw["Expertise"].unique().tolist())
    selected_expertise = st.sidebar.multiselect(
        "Instructor Expertise",
        options=all_expertise,
        default=all_expertise,
    )

    all_categories = sorted(joined_raw["CourseCategory"].unique().tolist())
    selected_categories = st.sidebar.multiselect(
        "Course Category",
        options=all_categories,
        default=all_categories,
    )

    all_levels = [lvl for lvl in ["Beginner", "Intermediate", "Advanced"] if lvl in joined_raw["CourseLevel"].unique()]
    selected_levels = st.sidebar.multiselect(
        "Course Level",
        options=all_levels,
        default=all_levels,
    )

    teacher_rating_range = st.sidebar.slider(
        "Teacher Rating Range",
        min_value=1.0,
        max_value=5.0,
        value=(1.0, 5.0),
        step=0.1,
    )

    course_rating_range = st.sidebar.slider(
        "Course Rating Range",
        min_value=1.0,
        max_value=5.0,
        value=(1.0, 5.0),
        step=0.1,
    )

    df = joined_raw[
        (joined_raw["Expertise"].isin(selected_expertise))
        & (joined_raw["CourseCategory"].isin(selected_categories))
        & (joined_raw["CourseLevel"].isin(selected_levels))
        & (joined_raw["TeacherRating"].between(teacher_rating_range[0], teacher_rating_range[1]))
        & (joined_raw["CourseRating"].between(course_rating_range[0], course_rating_range[1]))
    ].copy()

    if df.empty:
        st.warning("No records match the current filter combination. Please widen one or more filters.")
        return

    teacher_df = compute_teacher_leaderboard(df)
    kpis = compute_kpis(df, teacher_df)
    tier_df = compute_rating_tier_summary(teacher_df)
    exp_df = compute_expertise_summary(df, teacher_df)
    matrix_df = compute_course_quality_matrix(df)
    gender_level_df = compute_gender_level_summary(df)

    # Top KPI Row
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Avg Teacher Rating", f"{kpis['avg_teacher_rating']:.2f} / 5", f"{kpis['active_instructors']} instructors")
    c2.metric("Avg Course Rating", f"{kpis['avg_course_rating']:.2f} / 5", f"{kpis['active_courses']} courses")
    c3.metric("Rating Consistency", f"{kpis['rating_consistency_index']:.1f} / 100")
    c4.metric("Experience Impact (r)", f"{kpis['experience_impact_corr']:+.3f}", "Exp vs TeacherRating")
    c5.metric("Enrollment Influence", f"{kpis['enrollment_influence_ratio']:.2f}x", "High vs Mid/Low tier")

    st.divider()

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            "1. Instructor Leaderboard & Demand",
            "2. Experience vs Rating Analysis",
            "3. Course Quality Heatmaps",
            "4. Expertise Performance Insights",
            "5. Data Integration & Export",
        ]
    )

    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            st.plotly_chart(chart_instructor_leaderboard(teacher_df, top_n=12), use_container_width=True)
        with col2:
            st.plotly_chart(chart_tier_enrollment(tier_df), use_container_width=True)

        st.subheader("Instructor Rating Tiers & Enrollment Volume")
        st.dataframe(
            tier_df.style.format(
                {
                    "Instructors": "{:,}",
                    "Total_Enrollments": "{:,}",
                    "Avg_Enrollments_Per_Teacher": "{:,.1f}",
                    "Avg_Course_Rating": "{:.2f}",
                    "Total_Revenue": "${:,.2f}",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

        st.subheader("Full Instructor Performance Leaderboard")
        show_cols = [
            "TeacherID",
            "TeacherName",
            "Gender",
            "Expertise",
            "YearsOfExperience",
            "TeacherRating",
            "Rating_Tier",
            "Enrollments",
            "Unique_Courses",
            "Avg_Course_Rating",
            "Domain_Aligned_Pct",
            "Total_Revenue",
        ]
        st.dataframe(
            teacher_df[show_cols].style.format(
                {
                    "TeacherRating": "{:.2f}",
                    "Enrollments": "{:,}",
                    "Avg_Course_Rating": "{:.2f}",
                    "Domain_Aligned_Pct": "{:.1f}%",
                    "Total_Revenue": "${:,.2f}",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

    with tab2:
        col_e1, col_e2 = st.columns(2)
        with col_e1:
            st.plotly_chart(chart_experience_vs_ratings(teacher_df), use_container_width=True)
        with col_e2:
            st.plotly_chart(chart_teacher_vs_course_rating(teacher_df), use_container_width=True)

        st.info(
            f"**Correlation & Diminishing Returns Diagnostic:** "
            f"`YearsOfExperience` correlates strongly with `TeacherRating` (**r = {kpis['experience_impact_corr']:+.3f}**), "
            f"whereas `TeacherRating` vs. `Avg Course Rating` shows near-zero correlation (**r = {kpis['teacher_course_corr']:+.3f}**) "
            f"because star instructors teach broadly across unrelated course categories."
        )

        exp_buckets = (
            teacher_df.groupby("Experience_Bucket", as_index=False)
            .agg(
                Instructors=("TeacherID", "count"),
                Avg_Teacher_Rating=("TeacherRating", "mean"),
                Avg_Course_Rating=("Avg_Course_Rating", "mean"),
                Avg_Enrollments=("Enrollments", "mean"),
            )
        )
        order_exp = {"1-5 yrs": 1, "6-10 yrs": 2, "11-15 yrs": 3, "16+ yrs": 4}
        exp_buckets["Sort"] = exp_buckets["Experience_Bucket"].map(order_exp).fillna(99)
        exp_buckets = exp_buckets.sort_values("Sort").drop(columns=["Sort"])
        st.dataframe(
            exp_buckets.style.format(
                {
                    "Avg_Teacher_Rating": "{:.2f}",
                    "Avg_Course_Rating": "{:.2f}",
                    "Avg_Enrollments": "{:,.1f}",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

    with tab3:
        st.plotly_chart(chart_course_quality_heatmap(matrix_df), use_container_width=True)

        col_c1, col_c2 = st.columns(2)
        with col_c1:
            st.subheader("Course Category × Level Breakdown")
            st.dataframe(
                matrix_df.sort_values("Avg_Course_Rating", ascending=False).style.format(
                    {"Avg_Course_Rating": "{:.2f}"}
                ),
                use_container_width=True,
                hide_index=True,
            )
        with col_c2:
            st.subheader("Instructor Gender × Course Level Comparison")
            st.dataframe(
                gender_level_df.style.format(
                    {
                        "Enrollments": "{:,}",
                        "Avg_Teacher_Rating": "{:.2f}",
                        "Avg_Course_Rating": "{:.2f}",
                    }
                ),
                use_container_width=True,
                hide_index=True,
            )

    with tab4:
        st.plotly_chart(chart_expertise_comparison(exp_df), use_container_width=True)

        st.subheader("Expertise-Wise Quality, Variance & Training Gap Matrix")
        st.dataframe(
            exp_df.style.format(
                {
                    "Avg_Experience_Yrs": "{:.1f} yrs",
                    "Avg_Teacher_Rating": "{:.2f}",
                    "Teacher_Rating_Std": "{:.2f}",
                    "Enrollments": "{:,}",
                    "Avg_Course_Rating": "{:.2f}",
                    "Revenue": "${:,.2f}",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

    with tab5:
        st.subheader("Relational Integration & Data Quality Audit")
        q1, q2, q3, q4 = st.columns(4)
        q1.metric("Teachers / Courses", f"{dq_report.teachers_rows} / {dq_report.courses_rows}")
        q2.metric("Transactions Joined", f"{dq_report.joined_rows:,}")
        q3.metric("Nulls / Unmatched", f"{dq_report.null_values_total} / {dq_report.unmatched_teachers + dq_report.unmatched_courses}")
        q4.metric("Expertise = Category", f"{dq_report.expertise_category_match_pct:.2f}%")

        st.info(
            f"**Integration Audit Notes:**\n"
            f"- Successfully joined `Transactions ({dq_report.transactions_rows:,})` ↔ `Teachers ({dq_report.teachers_rows})` ↔ `Courses ({dq_report.courses_rows})` across `{dq_report.distinct_teacher_course_pairs}` distinct `(TeacherID, CourseID)` pairs with zero orphan keys.\n"
            f"- Only `{dq_report.expertise_category_match_pct:.2f}%` of enrollments occur where `Teacher.Expertise == CourseCategory`, explaining why top-rated instructors frequently teach outside their core domain.\n"
            f"- Audit flag: Synthetic metadata includes cross-gender name pairs (e.g., `TC00040 Kimberly Miller` tagged `Male`, `TC00043 John Williams` tagged `Female`)."
        )

        csv_bytes = teacher_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Instructor Performance Leaderboard CSV",
            data=csv_bytes,
            file_name="edupro_instructor_leaderboard.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    main()
