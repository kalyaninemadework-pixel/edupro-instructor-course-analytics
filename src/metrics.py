"""Instructor KPIs, experience correlations, course quality heatmaps, and expertise insights."""

from __future__ import annotations

import numpy as np
import pandas as pd


def compute_teacher_leaderboard(joined_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate enrollments, course ratings, and revenue per instructor in filtered slice."""
    if joined_df.empty:
        return pd.DataFrame()

    t_agg = (
        joined_df.groupby(
            [
                "TeacherID",
                "TeacherName",
                "Age",
                "Gender",
                "Expertise",
                "YearsOfExperience",
                "Experience_Bucket",
                "TeacherRating",
                "Rating_Tier",
            ],
            as_index=False,
        )
        .agg(
            Enrollments=("TransactionID", "count"),
            Unique_Courses=("CourseID", "nunique"),
            Avg_Course_Rating=("CourseRating", "mean"),
            Course_Rating_Std=("CourseRating", "std"),
            Domain_Aligned_Pct=("Expertise_Match", lambda s: (s == "Aligned").mean() * 100.0),
            Total_Revenue=("Amount", "sum"),
        )
    )
    t_agg["Course_Rating_Std"] = t_agg["Course_Rating_Std"].fillna(0.0)
    return t_agg.sort_values("TeacherRating", ascending=False).reset_index(drop=True)


def compute_kpis(joined_df: pd.DataFrame, teacher_df: pd.DataFrame) -> dict[str, float | int]:
    """Compute the 5 core KPIs plus contextual metrics."""
    if joined_df.empty or teacher_df.empty:
        return {
            "total_enrollments": 0,
            "active_instructors": 0,
            "active_courses": 0,
            "avg_teacher_rating": 0.0,
            "avg_course_rating": 0.0,
            "rating_consistency_index": 0.0,
            "experience_impact_corr": 0.0,
            "enrollment_influence_ratio": 0.0,
            "teacher_course_corr": 0.0,
            "total_revenue": 0.0,
        }

    avg_teacher_rating = float(teacher_df["TeacherRating"].mean())
    teacher_std = float(teacher_df["TeacherRating"].std()) if len(teacher_df) > 1 else 0.0
    # Rating Consistency Index (0-100): higher = tighter rating consistency across instructors
    rating_consistency_index = max(0.0, (1.0 - teacher_std / 5.0) * 100.0)

    unique_courses = joined_df.drop_duplicates(subset=["CourseID"])
    avg_course_rating = float(unique_courses["CourseRating"].mean())

    exp_corr = (
        float(teacher_df["YearsOfExperience"].corr(teacher_df["TeacherRating"]))
        if len(teacher_df) > 2 and teacher_df["YearsOfExperience"].std() > 0 and teacher_df["TeacherRating"].std() > 0
        else 0.0
    )
    tc_corr = (
        float(teacher_df["TeacherRating"].corr(teacher_df["Avg_Course_Rating"]))
        if len(teacher_df) > 2 and teacher_df["TeacherRating"].std() > 0 and teacher_df["Avg_Course_Rating"].std() > 0
        else 0.0
    )

    high_df = teacher_df[teacher_df["Rating_Tier"] == "High (>=4.0)"]
    non_high_df = teacher_df[teacher_df["Rating_Tier"] != "High (>=4.0)"]
    high_avg_enr = float(high_df["Enrollments"].mean()) if not high_df.empty else 0.0
    other_avg_enr = float(non_high_df["Enrollments"].mean()) if not non_high_df.empty else 0.0
    enrollment_influence_ratio = (high_avg_enr / other_avg_enr) if other_avg_enr > 0 else 0.0

    return {
        "total_enrollments": len(joined_df),
        "active_instructors": len(teacher_df),
        "active_courses": int(joined_df["CourseID"].nunique()),
        "avg_teacher_rating": avg_teacher_rating,
        "avg_course_rating": avg_course_rating,
        "rating_consistency_index": rating_consistency_index,
        "experience_impact_corr": 0.0 if np.isnan(exp_corr) else exp_corr,
        "enrollment_influence_ratio": enrollment_influence_ratio,
        "teacher_course_corr": 0.0 if np.isnan(tc_corr) else tc_corr,
        "total_revenue": float(joined_df["Amount"].sum()),
    }


def compute_expertise_summary(joined_df: pd.DataFrame, teacher_df: pd.DataFrame) -> pd.DataFrame:
    if joined_df.empty or teacher_df.empty:
        return pd.DataFrame()
    t_exp = (
        teacher_df.groupby("Expertise", as_index=False)
        .agg(
            Instructors=("TeacherID", "count"),
            Avg_Experience_Yrs=("YearsOfExperience", "mean"),
            Avg_Teacher_Rating=("TeacherRating", "mean"),
            Teacher_Rating_Std=("TeacherRating", "std"),
        )
    )
    j_exp = (
        joined_df.groupby("Expertise", as_index=False)
        .agg(
            Enrollments=("TransactionID", "count"),
            Avg_Course_Rating=("CourseRating", "mean"),
            Revenue=("Amount", "sum"),
        )
    )
    out = t_exp.merge(j_exp, on="Expertise", how="left")
    out["Teacher_Rating_Std"] = out["Teacher_Rating_Std"].fillna(0.0)
    return out.sort_values("Avg_Teacher_Rating", ascending=False).reset_index(drop=True)


def compute_rating_tier_summary(teacher_df: pd.DataFrame) -> pd.DataFrame:
    if teacher_df.empty:
        return pd.DataFrame()
    order = {"High (>=4.0)": 1, "Mid (2.5-3.99)": 2, "Low (<2.5)": 3}
    grp = (
        teacher_df.groupby("Rating_Tier", as_index=False)
        .agg(
            Instructors=("TeacherID", "count"),
            Total_Enrollments=("Enrollments", "sum"),
            Avg_Enrollments_Per_Teacher=("Enrollments", "mean"),
            Avg_Course_Rating=("Avg_Course_Rating", "mean"),
            Total_Revenue=("Total_Revenue", "sum"),
        )
    )
    grp["Sort"] = grp["Rating_Tier"].map(order).fillna(99)
    return grp.sort_values("Sort").drop(columns=["Sort"]).reset_index(drop=True)


def compute_course_quality_matrix(joined_df: pd.DataFrame) -> pd.DataFrame:
    if joined_df.empty:
        return pd.DataFrame()
    courses_uniq = joined_df.drop_duplicates(subset=["CourseID"])
    return (
        courses_uniq.groupby(["CourseCategory", "CourseLevel"], as_index=False)
        .agg(Courses=("CourseID", "count"), Avg_Course_Rating=("CourseRating", "mean"))
    )


def compute_gender_level_summary(joined_df: pd.DataFrame) -> pd.DataFrame:
    if joined_df.empty:
        return pd.DataFrame()
    return (
        joined_df.groupby(["Gender", "CourseLevel"], as_index=False)
        .agg(
            Enrollments=("TransactionID", "count"),
            Avg_Teacher_Rating=("TeacherRating", "mean"),
            Avg_Course_Rating=("CourseRating", "mean"),
        )
    )
