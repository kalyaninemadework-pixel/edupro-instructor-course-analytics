import pandas as pd
import numpy as np
from pathlib import Path

XLSX = Path(r"C:\Users\Lenovo\.gemini\antigravity\scratch\edupro-instructor-course-analytics\data\EduPro_Dataset.xlsx")
teachers = pd.read_excel(XLSX, sheet_name="Teachers")
courses = pd.read_excel(XLSX, sheet_name="Courses")
tx = pd.read_excel(XLSX, sheet_name="Transactions")

for name, d in [("Teachers", teachers), ("Courses", courses), ("Transactions", tx)]:
    print(f"{name}: shape={d.shape}, nulls={int(d.isna().sum().sum())}, dupes={int(d.duplicated().sum())}")

print("\nTEACHERS SUMMARY:")
print(teachers.describe().to_string())
print("Teacher Gender:", teachers["Gender"].value_counts().to_dict())
print("Teacher Expertise:", teachers["Expertise"].value_counts().to_dict())

print("\nCOURSES SUMMARY:")
print(courses.describe().to_string())
print("Course Category:", courses["CourseCategory"].value_counts().to_dict())
print("Course Level:", courses["CourseLevel"].value_counts().to_dict())
print("Course Type:", courses["CourseType"].value_counts().to_dict())

# Join Transactions <-> Teachers <-> Courses
df = tx.merge(teachers, on="TeacherID", how="left", suffixes=("", "_Teacher")).merge(
    courses, on="CourseID", how="left", suffixes=("", "_Course")
)
print("\nJOINED SHAPE:", df.shape, "| Unmatched Teachers:", df["TeacherName"].isna().sum(), "| Unmatched Courses:", df["CourseName"].isna().sum())

# Mapping cardinality check
tc_per_course = df.groupby("CourseID")["TeacherID"].nunique()
course_per_tc = df.groupby("TeacherID")["CourseID"].nunique()
print("Teachers per Course (min/median/max):", tc_per_course.min(), tc_per_course.median(), tc_per_course.max())
print("Courses per Teacher (min/median/max):", course_per_tc.min(), course_per_tc.median(), course_per_tc.max())
print("Total distinct (TeacherID, CourseID) pairs in Transactions:", df.groupby(["TeacherID", "CourseID"]).ngroups)

# Check if Expertise matches CourseCategory
exp_cat_match = (df["Expertise"] == df["CourseCategory"]).mean() * 100
print(f"Exact Expertise == CourseCategory match rate: {exp_cat_match:.2f}%")

# Teacher-level aggregations
t_agg = df.groupby(["TeacherID", "TeacherName", "Age", "Gender", "Expertise", "YearsOfExperience", "TeacherRating"], as_index=False).agg(
    Enrollments=("TransactionID", "count"),
    UniqueCourses=("CourseID", "nunique"),
    AvgCourseRating=("CourseRating", "mean"),
    CourseRatingStd=("CourseRating", "std"),
    TotalRevenue=("Amount", "sum"),
)
print("\nTEACHER AGGREGATION CORRELATIONS:")
print("YearsOfExperience vs TeacherRating (teacher-level Pearson r):", round(teachers["YearsOfExperience"].corr(teachers["TeacherRating"]), 4))
print("YearsOfExperience vs AvgCourseRating (teacher-level Pearson r):", round(t_agg["YearsOfExperience"].corr(t_agg["AvgCourseRating"]), 4))
print("TeacherRating vs AvgCourseRating (teacher-level Pearson r):", round(t_agg["TeacherRating"].corr(t_agg["AvgCourseRating"]), 4))
print("TeacherRating vs Enrollments (teacher-level Pearson r):", round(t_agg["TeacherRating"].corr(t_agg["Enrollments"]), 4))
print("Transaction-level TeacherRating vs CourseRating r:", round(df["TeacherRating"].corr(df["CourseRating"]), 4))

print("\nTOP 5 TEACHERS BY TeacherRating:")
print(t_agg.sort_values("TeacherRating", ascending=False).head(5).to_string(index=False))
print("\nBOTTOM 5 TEACHERS BY TeacherRating:")
print(t_agg.sort_values("TeacherRating", ascending=True).head(5).to_string(index=False))

print("\nEXPERTISE SUMMARY:")
exp_sum = teachers.groupby("Expertise", as_index=False).agg(
    Teachers=("TeacherID", "count"),
    AvgExp=("YearsOfExperience", "mean"),
    AvgTeacherRating=("TeacherRating", "mean"),
    RatingStd=("TeacherRating", "std"),
).merge(
    df.groupby("Expertise", as_index=False).agg(
        Enrollments=("TransactionID", "count"),
        AvgCourseRating=("CourseRating", "mean"),
        Revenue=("Amount", "sum"),
    ),
    on="Expertise",
)
print(exp_sum.sort_values("AvgTeacherRating", ascending=False).to_string(index=False))

print("\nCOURSE CATEGORY x LEVEL:")
print(courses.groupby(["CourseCategory", "CourseLevel"], as_index=False).agg(Courses=("CourseID", "count"), AvgCourseRating=("CourseRating", "mean")).to_string(index=False))

print("\nTEACHER GENDER x COURSE LEVEL (Transactions):")
print(df.groupby(["Gender", "CourseLevel"], as_index=False).agg(Enrollments=("TransactionID", "count"), AvgTeacherRating=("TeacherRating", "mean"), AvgCourseRating=("CourseRating", "mean")).to_string(index=False))

print("\nTEACHER RATING TIERS (High >=4.0, Mid 2.5-3.99, Low <2.5):")
t_agg["Tier"] = pd.cut(t_agg["TeacherRating"], bins=[0, 2.5, 4.0, 5.1], labels=["Low (<2.5)", "Mid (2.5-4.0)", "High (>=4.0)"], right=False)
print(t_agg.groupby("Tier", observed=False).agg(Teachers=("TeacherID", "count"), AvgEnrollments=("Enrollments", "mean"), TotalEnrollments=("Enrollments", "sum"), AvgCourseRating=("AvgCourseRating", "mean")).to_string())

print("\nEXPERIENCE BUCKETS:")
t_agg["ExpBucket"] = pd.cut(t_agg["YearsOfExperience"], bins=[0, 5, 10, 15, 30], labels=["1-5 yrs", "6-10 yrs", "11-15 yrs", "16+ yrs"])
print(t_agg.groupby("ExpBucket", observed=False).agg(Teachers=("TeacherID", "count"), AvgTeacherRating=("TeacherRating", "mean"), AvgCourseRating=("AvgCourseRating", "mean"), AvgEnrollments=("Enrollments", "mean")).to_string())
