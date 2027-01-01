# Course alignment checklist

| Requirement from the course guide | Status / evidence |
|---|---|
| Practical question and several research questions | Covered, opening |
| Data source, period, format and raw information | Covered, Section 1 + provenance/producer documentation |
| Data types, categorical vs continuous, units | Covered, data dictionary |
| Missing data, duplicates, invalid dates/values, decisions and before/after | Covered in Section 1 and full-source preparation |
| Descriptive statistics including variance, standard deviation, mode where meaningful, IQR, skew and kurtosis | Covered, Section 2 |
| Histograms, boxplots, grouping, pivots, merging, date extraction and comparisons | Covered, Sections 2–5 |
| Covariance, correlation and pairplot | Covered, Sections 2 and 5 |
| Plotly interactive chart | Covered, Section 4.3 |
| Relevant hypothesis test and assumptions | Covered, Section 6, paired Wilcoxon (exploratory) |
| Actual MySQL service | Schema, loader, joins, validation ready; live local run still required |
| Titles, code, charts/tables, interpretations and recommendations | Covered throughout |
| Reproducible dependency list and final run | Prepared tables and all 20 cells sequentially verified; Sara must also Run All in her own kernel |
| Topic approval or teacher-specific submission requirements | Sara should confirm with the instructor |

The preparing code uses chunked reads, row hashing, date-time conversion, safe key joins and seeded random visualization sampling for practicality with 25 million records; Sara should understand these concepts or present them as a documented data-preparation step. The analytical notebook stays with familiar Pandas/NumPy, Seaborn/Matplotlib/Plotly, descriptive statistics, IQR, Pearson, covariance, groupby, merge/pivot and the paired Wilcoxon test.
