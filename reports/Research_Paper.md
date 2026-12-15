# Instructor Performance and Course Quality Evaluation on EduPro

**Author:** Kalyani Gajanan Nemade (Data Analyst Intern, Unified Mentor Pvt. Ltd.)  
**Dataset:** EduPro Relational Multi-Sheet Workbook (`Teachers = 60`, `Courses = 60`, `Transactions = 10,000`, `Users = 3,000`)  

---

## Abstract
Online learning platforms rely heavily on instructor effectiveness and structured course design to sustain learner satisfaction and enrollment demand. Integrating relational data across **60 instructors**, **60 courses**, and **10,000 enrollment transactions** ($911,323.47 total revenue) on EduPro, this study evaluates teaching quality distribution, experience returns, course-level rating variance, and instructor-driven demand. Our findings reveal three pivotal structural patterns: (1) **Teaching experience strongly drives instructor ratings ($r = +0.598$)**—rising from `2.40` (1–5 yrs) to `3.71` (6–10 yrs) before plateauing at `3.64` (11–15 yrs) and peaking at `4.78` (16+ yrs)—yet **instructor ratings show virtually zero correlation with course ratings ($r = 0.0005$)**; (2) **High-rated instructors (`>= 4.0`, 11 of 60) command a 9.55x Enrollment Influence Ratio**, averaging **620.0 enrollments** (`68.20%` of all enrollments; `$627,330.38` revenue), with just **2 veteran instructors (`TC00042` and `TC00040`) accounting for 60.86% of platform volume** across 55 courses each; and (3) **Only 41.11% of transactions align instructor expertise with course category**, diluting domain specialization and exposing **Advanced courses (`2.82` avg rating)** as a platform-wide quality bottleneck.

---

## 1. Introduction & Problem Statement
Despite growing course catalogs, EduPro lacks quantitative visibility into:
1. Whether teaching tenure consistently translates into higher instructor and course ratings.
2. Whether high-rated instructors directly improve course quality ratings and drive enrollment volume.
3. How course quality varies across categories, difficulty levels (`Beginner`, `Intermediate`, `Advanced`), and expertise domains.

---

## 2. Relational Data Integration & Quality Audit
Using `src/data_loader.py`, `Transactions (10,000)` was joined with `Teachers (60)` on `TeacherID` and `Courses (60)` on `CourseID`:
- **Referential Integrity:** **0 unmatched teachers**, **0 unmatched courses**, **0 missing values**, and **0 duplicate IDs** across **887 distinct `(TeacherID, CourseID)` teaching pairs**.
- **Domain Alignment Discovery:** Only **41.11%** of transactions occur where `Teacher.Expertise == CourseCategory`. Each course is taught by 7 to 30 distinct instructors (median 14), and individual teachers instruct 7 to 55 courses (median 15).
- **Metadata Anomaly Flagged:** Synthetic attributes include cross-gender name pairs (e.g., `TC00040 Kimberly Miller` labeled `Male`; `TC00043 John Williams` labeled `Female`).

---

## 3. Empirical Findings & KPIs

### 3.1 Platform Quality Benchmarks
| KPI | Observed Value |
|---|---|
| Average Teacher Rating | **3.13 / 5.00** (std = `0.95`, range `1.05`–`4.97`) |
| Average Course Rating | **3.10 / 5.00** (std = `1.17`, range `1.13`–`4.94`) |
| Rating Consistency Index | **81.00 / 100** |
| Experience Impact Score (Pearson *r*, Exp vs TeacherRating) | **+0.598** |
| Teacher Rating vs. Avg Course Rating (Pearson *r*) | **+0.0005** (Quality Decoupling) |
| Enrollment Influence Ratio (High `>=4.0` vs Mid/Low) | **9.55x** (`620.0` vs `64.9` avg enrollments) |

### 3.2 Experience vs. Performance & Diminishing Returns
| Experience Tier | Instructors | Avg Teacher Rating | Avg Course Rating | Avg Enrollments |
|---|---:|---:|---:|---:|
| 1–5 years | 28 | 2.40 | 3.18 | 67.6 |
| 6–10 years | 23 | 3.71 | 3.17 | 60.2 |
| 11–15 years | 7 | 3.64 | 3.04 | 91.0 |
| 16+ years | 2 | 4.78 | 3.11 | 3,043.0 |

- **Mid-Tenure Plateau:** Teacher ratings climb sharply (+1.31 points) between `1–5 yrs` and `6–10 yrs`, then plateau slightly in the `11–15 yrs` bracket (`3.64`), signaling diminishing returns without structured pedagogical development.
- **Course Quality Decoupling:** Because star veterans (`TC00042` Yolanda Levine, `4.97` rating, `3,061` enrollments; `TC00040` Kimberly Miller, `4.58` rating, `3,025` enrollments) teach **55 of 60 courses** across unrelated categories, their personal rating (`4.58`–`4.97`) does not elevate fixed course-level ratings (`3.08`–`3.15`).

### 3.3 Instructor Rating Tiers & Enrollment Concentration
| Rating Tier | Instructors | Total Enrollments | Share of Enrollments | Avg Enrollments / Teacher | Total Revenue ($) |
|---|---:|---:|---:|---:|---:|
| **High (`>= 4.0`)** | 11 | 6,820 | 68.20% | 620.0 | $627,330.38 |
| Mid (`2.5–3.99`) | 34 | 2,000 | 20.00% | 58.8 | $161,826.91 |
| Low (`< 2.5`) | 15 | 1,180 | 11.80% | 78.7 | $122,166.18 |

High-rated instructors capture **68.20% of platform demand** and **68.84% of revenue**, yet **60.86% of total platform enrollments depend on just 2 instructors**—creating severe faculty key-person risk.

### 3.4 Course Level, Gender & Expertise Insights
- **Difficulty Level Gap:** Across all 10,000 enrollments, **Intermediate** courses earn the highest course ratings (`3.34` overall: Female `3.33`, Male `3.34`), followed by **Beginner** (`3.24`), whereas **Advanced** courses score lowest (`2.82` overall: Female `2.80`, Male `2.84`).
- **Expertise Disparities:**
  - *Top Teacher Ratings:* `Marketing` (`4.29`, 1 instructor), `Machine Learning` (`4.23`, std `0.56`), `Programming` (`3.95`), `Cybersecurity` (`3.47`).
  - *Top Course Ratings:* `Marketing` (`3.65`), `Digital Marketing` (`3.55`), `Data Science` (`3.28`).
  - *Training & Hiring Priorities:* `Business` (`2.25` avg teacher rating, high variance std `1.68`, `2.79` course rating), `Design` (`2.29` teacher rating, std `1.17`), `Web Development` (`2.51` teacher, `2.90` course), and `Project Management` (`2.66` teacher, std `1.21`).

---

## 4. Strategic Recommendations
1. **De-Risk Star-Instructor Concentration:** Reduce the **60.86% dependency** on `TC00042` and `TC00040` by pairing `6–10 yr` mid-tier instructors (`3.71` avg rating) in co-teaching cohorts to scale high-rated faculty capacity.
2. **Enforce Expertise-to-Course Alignment:** Increase the **41.11%** `Expertise == CourseCategory` match rate via stricter instructor assignment rules, ensuring specialist instructors lead courses in their domain.
3. **Redesign Advanced-Level Curriculum:** Audit low-scoring `Advanced` courses (`Finance Advanced = 1.59`, `Project Management Advanced = 1.23`, `Cybersecurity Advanced = 2.38`), which drag platform course ratings down to `2.82`.
4. **Targeted Upskilling for Weak Expertise Domains:** Provide instructional design mentorship and peer reviews for `Business`, `Design`, `Web Development`, and `Project Management` faculty, as well as early-career (`1–5 yrs`, `2.40` rating) instructors.

---

## 5. Conclusion
On EduPro, instructor experience strongly predicts instructor ratings (`r = +0.598`), and high-rated instructors drive **9.55x higher average enrollments**. However, decoupling between instructor ratings and course design ratings (`r = 0.0005`), cross-domain misallocation (`58.89%` mismatch), and extreme reliance on two faculty members limit overall quality. Aligning expertise to course categories and upgrading Advanced curricula will raise platform consistency and sustainable learner trust.
