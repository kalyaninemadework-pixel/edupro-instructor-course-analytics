# Instructor Performance and Course Quality Evaluation on EduPro

> **[Live Interactive Dashboard](https://edupro-instructor-course-analytics-pcsaojyieagrzqedwnezmh.streamlit.app)** | **[Project Walkthrough Video](https://youtube.com/shorts/RcbQoK4vmmY?si=SzejEAn48RGxZuQy)** | **[Research Paper](reports/Research_Paper.md)**


End-to-end relational analytics pipeline, research paper, and interactive **Streamlit** dashboard integrating **Teachers (60)**, **Courses (60)**, and **Transactions (10,000)** on EduPro (`$911,323.47` total revenue).

## Key Analytical Findings
- **9.55x Enrollment Influence Ratio:** High-rated instructors (`>= 4.0`, 11 of 60) drive **68.20% of enrollments** (620.0 avg vs. 64.9 for Mid/Low tiers), with **2 instructors (`TC00042` and `TC00040`) accounting for 60.86% of total enrollments**.
- **Experience vs. Rating Decoupling:** Teaching experience correlates strongly with `TeacherRating` (**r = +0.598**), rising from `2.40` (1–5 yrs) to `3.71` (6–10 yrs), while `TeacherRating` vs. `Avg Course Rating` shows near-zero correlation (**r = +0.0005**).
- **Expertise Misalignment:** Only **41.11%** of enrollments match `Teacher.Expertise == CourseCategory`.
- **Course Level Gap:** `Advanced` courses average **2.82 / 5.0** compared to `3.34` (Intermediate) and `3.24` (Beginner).

## Repository Structure
```text
edupro-instructor-course-analytics/
├── app.py                          # Streamlit 5-tab interactive analytics dashboard
├── requirements.txt                # Includes openpyxl for .xlsx workbook ingestion
├── data/
│   └── EduPro_Dataset.xlsx
├── src/
│   ├── data_loader.py              # Multi-sheet join & validation
│   ├── metrics.py                  # KPIs, correlations, heatmaps & expertise aggregations
│   └── charts.py                   # Interactive Plotly visualizations
├── scripts/
│   └── eda_summary.py              # CLI EDA verification script
└── reports/
    ├── Research_Paper.md
    ├── Executive_Summary.md
    └── Short_Video_Script.md
```

## Quick Start
```bash
pip install -r requirements.txt
python scripts/eda_summary.py
streamlit run app.py
```
