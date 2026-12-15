"""Multi-sheet Excel ingestion, relational integration, and validation for EduPro."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import numpy as np
import pandas as pd


DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "EduPro_Dataset.xlsx"


@dataclass(frozen=True)
class DataQualityReport:
    teachers_rows: int
    courses_rows: int
    transactions_rows: int
    joined_rows: int
    unmatched_teachers: int
    unmatched_courses: int
    null_values_total: int
    expertise_category_match_pct: float
    distinct_teacher_course_pairs: int


def load_and_integrate_data(
    xlsx_path: Path | str = DEFAULT_DATA_PATH,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, DataQualityReport]:
    """Load Teachers, Courses, and Transactions sheets and perform validated integration."""
    teachers = pd.read_excel(xlsx_path, sheet_name="Teachers")
    courses = pd.read_excel(xlsx_path, sheet_name="Courses")
    tx = pd.read_excel(xlsx_path, sheet_name="Transactions")

    null_total = int(teachers.isna().sum().sum() + courses.isna().sum().sum() + tx.isna().sum().sum())

    for col in ["TeacherName", "Gender", "Expertise"]:
        teachers[col] = teachers[col].astype(str).str.strip()
    for col in ["CourseName", "CourseCategory", "CourseType", "CourseLevel"]:
        courses[col] = courses[col].astype(str).str.strip()

    teachers["Rating_Tier"] = pd.cut(
        teachers["TeacherRating"],
        bins=[0.0, 2.5, 4.0, 5.1],
        labels=["Low (<2.5)", "Mid (2.5-3.99)", "High (>=4.0)"],
        right=False,
    ).astype(str)

    teachers["Experience_Bucket"] = pd.cut(
        teachers["YearsOfExperience"],
        bins=[0, 5, 10, 15, 30],
        labels=["1-5 yrs", "6-10 yrs", "11-15 yrs", "16+ yrs"],
    ).astype(str)

    joined = tx.merge(teachers, on="TeacherID", how="left").merge(courses, on="CourseID", how="left")
    unmatched_teachers = int(joined["TeacherName"].isna().sum())
    unmatched_courses = int(joined["CourseName"].isna().sum())

    joined = joined.dropna(subset=["TeacherName", "CourseName"]).copy()
    joined["Expertise_Match"] = np.where(
        joined["Expertise"] == joined["CourseCategory"], "Aligned", "Cross-Domain"
    )
    joined["TransactionDate"] = pd.to_datetime(joined["TransactionDate"], errors="coerce")

    match_pct = float((joined["Expertise"] == joined["CourseCategory"]).mean() * 100.0)
    distinct_pairs = int(joined.groupby(["TeacherID", "CourseID"]).ngroups)

    report = DataQualityReport(
        teachers_rows=len(teachers),
        courses_rows=len(courses),
        transactions_rows=len(tx),
        joined_rows=len(joined),
        unmatched_teachers=unmatched_teachers,
        unmatched_courses=unmatched_courses,
        null_values_total=null_total,
        expertise_category_match_pct=match_pct,
        distinct_teacher_course_pairs=distinct_pairs,
    )
    return joined, teachers, courses, report
