"""Reusable Plotly visualizations for EduPro Instructor & Course Quality Analytics."""

from __future__ import annotations

import pandas as pd
import plotly.express as px


TIER_COLORS = {
    "High (>=4.0)": "#10B981",
    "Mid (2.5-3.99)": "#3B82F6",
    "Low (<2.5)": "#EF4444",
}


def chart_instructor_leaderboard(teacher_df: pd.DataFrame, top_n: int = 12) -> go.Figure if False else object:
    top = teacher_df.head(top_n).sort_values("TeacherRating", ascending=True)
    fig = px.bar(
        top,
        x="TeacherRating",
        y="TeacherName",
        color="Rating_Tier",
        color_discrete_map=TIER_COLORS,
        orientation="h",
        text=top["TeacherRating"].map(lambda v: f"{v:.2f}"),
        hover_data={
            "Expertise": True,
            "YearsOfExperience": True,
            "Enrollments": ":,",
            "Avg_Course_Rating": ":.2f",
            "Total_Revenue": ":$,.2f",
        },
        title=f"Top {min(top_n, len(top))} Instructors by Teacher Rating",
    )
    fig.update_layout(
        xaxis_title="Teacher Rating (1-5)",
        yaxis_title="",
        xaxis=dict(range=[0, 5.4]),
        height=440,
        margin=dict(l=10, r=20, t=50, b=20),
        legend_title="Rating Tier",
    )
    fig.update_traces(textposition="outside")
    return fig


def chart_tier_enrollment(tier_df: pd.DataFrame):
    fig = px.bar(
        tier_df,
        x="Rating_Tier",
        y="Avg_Enrollments_Per_Teacher",
        color="Rating_Tier",
        color_discrete_map=TIER_COLORS,
        text=tier_df["Avg_Enrollments_Per_Teacher"].map(lambda v: f"{v:.0f}"),
        hover_data={"Instructors": True, "Total_Enrollments": ":,", "Avg_Course_Rating": ":.2f"},
        title="Average Enrollments per Instructor by Rating Tier",
    )
    fig.update_layout(
        xaxis_title="Instructor Rating Tier",
        yaxis_title="Avg Enrollments / Instructor",
        showlegend=False,
        height=440,
        margin=dict(l=10, r=10, t=50, b=20),
    )
    fig.update_traces(textposition="outside")
    return fig


def chart_experience_vs_ratings(teacher_df: pd.DataFrame):
    melted = teacher_df.melt(
        id_vars=["TeacherName", "Expertise", "YearsOfExperience", "Enrollments"],
        value_vars=["TeacherRating", "Avg_Course_Rating"],
        var_name="Metric",
        value_name="Rating",
    )
    melted["Metric"] = melted["Metric"].replace(
        {"TeacherRating": "Teacher Rating", "Avg_Course_Rating": "Avg Course Rating"}
    )
    fig = px.scatter(
        melted,
        x="YearsOfExperience",
        y="Rating",
        color="Metric",
        size="Enrollments",
        trendline="ols" if False else None,
        color_discrete_map={"Teacher Rating": "#2563EB", "Avg Course Rating": "#F59E0B"},
        hover_name="TeacherName",
        hover_data={"Expertise": True, "Enrollments": ":,"},
        title="Years of Experience vs. Teacher Rating & Avg Course Rating (Bubble = Enrollments)",
    )
    fig.update_layout(
        xaxis_title="Years of Teaching Experience",
        yaxis_title="Rating (1-5)",
        yaxis=dict(range=[0.8, 5.3]),
        height=450,
        margin=dict(l=10, r=10, t=50, b=20),
    )
    return fig


def chart_teacher_vs_course_rating(teacher_df: pd.DataFrame):
    fig = px.scatter(
        teacher_df,
        x="TeacherRating",
        y="Avg_Course_Rating",
        color="Rating_Tier",
        color_discrete_map=TIER_COLORS,
        size="Enrollments",
        hover_name="TeacherName",
        hover_data={"Expertise": True, "YearsOfExperience": True, "Enrollments": ":,"},
        title="Teacher Rating vs. Average Course Rating (Quality Decoupling Check)",
    )
    fig.update_layout(
        xaxis_title="Teacher Rating (1-5)",
        yaxis_title="Average Course Rating (1-5)",
        height=430,
        margin=dict(l=10, r=10, t=50, b=20),
        legend_title="Rating Tier",
    )
    return fig


def chart_course_quality_heatmap(matrix_df: pd.DataFrame):
    pivot = matrix_df.pivot(index="CourseCategory", columns="CourseLevel", values="Avg_Course_Rating")
    ordered_cols = [c for c in ["Beginner", "Intermediate", "Advanced"] if c in pivot.columns]
    pivot = pivot[ordered_cols]
    fig = px.imshow(
        pivot,
        text_auto=".2f",
        color_continuous_scale="RdYlGn",
        zmin=1.0,
        zmax=5.0,
        aspect="auto",
        title="Course Quality Heatmap: Average Course Rating by Category & Level",
    )
    fig.update_layout(
        xaxis_title="Course Level",
        yaxis_title="Course Category",
        height=500,
        margin=dict(l=10, r=10, t=50, b=20),
    )
    return fig


def chart_expertise_comparison(exp_df: pd.DataFrame):
    melted = exp_df.melt(
        id_vars=["Expertise", "Instructors", "Enrollments"],
        value_vars=["Avg_Teacher_Rating", "Avg_Course_Rating"],
        var_name="Metric",
        value_name="Rating",
    )
    melted["Metric"] = melted["Metric"].replace(
        {"Avg_Teacher_Rating": "Avg Teacher Rating", "Avg_Course_Rating": "Avg Course Rating"}
    )
    fig = px.bar(
        melted,
        x="Expertise",
        y="Rating",
        color="Metric",
        barmode="group",
        color_discrete_map={"Avg Teacher Rating": "#2563EB", "Avg Course Rating": "#10B981"},
        hover_data={"Instructors": True, "Enrollments": ":,"},
        title="Expertise-Wise Performance: Teacher Rating vs. Course Rating",
    )
    fig.update_layout(
        xaxis_title="Instructor Expertise Area",
        yaxis_title="Average Rating (1-5)",
        yaxis=dict(range=[0, 5.2]),
        xaxis_tickangle=-35,
        height=460,
        margin=dict(l=10, r=10, t=50, b=80),
    )
    return fig
