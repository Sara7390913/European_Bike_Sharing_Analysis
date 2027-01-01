# European Bike-Sharing Analysis · final-project review copy

A complete, course-aligned analytical revision of Sara's publicly shared exploration, prepared for her review and learning. The original repository has not been edited or republished. Sara should review the changes, run the project on her computer, understand the methods, and ensure the final submitted version meets her instructor's rules for assistance and attribution.

## Start here

1. Extract the entire ZIP into a folder; open the folder as a project in PyCharm.
2. Install dependencies in the project's interpreter: `python -m pip install -r requirements.txt`.
3. Open `notebooks/02_Final_Analysis_Review.ipynb`. Restart Kernel and Run All. Saved outputs are already included; the full raw 4.3 GB of data is not needed to rerun the analysis on the prepared tables.
4. Open `Bike_Sharing_Reader_Report.html` for a code-free reader report, or `regional_comparison.html` for the interactive multi-scheme chart (no internet needed).
5. For the required real MySQL service: start your local MySQL server, run `python mysql_validation.py --load` once in the project Terminal, and enter your local MySQL password when prompted. On later runs use `python mysql_validation.py` (read-only verification). If you opened the new database successfully, you can optionally set `RUN_MYSQL=True` in Section 7 of the notebook. Use MySQL Workbench to inspect the SQL scripts and tables. Do not send passwords in chat or upload credentials.

**Status:** All 25,210,627 full-source trips were processed. All 20 analytical code cells passed sequential execution in a fresh Python process, with 13 chart figures and saved outputs. All 267 scheme aggregates, twelve month aggregates, and three propulsion aggregates matched in a portable relational query test. The cloud runtime blocked MySQL socket access; the live MySQL service check remains to be demonstrated on Sara's computer. The test is explicitly labeled as SQLite in `SQL_QUERY_CHECKS.txt` and does not masquerade as MySQL.

## Project goal and results

Plan bike-sharing service capacity, staffing, bicycle distribution, and data-quality improvements. Analyze recorded trips from 267 scheme IDs in 15 countries, from 26 August 2022 through 16 July 2023 (local dates).

| Measure | Full-data result |
|---|---:|
| Eligible recorded trips | 25,210,627 |
| Mean / median duration | 17.57 / 11.00 min |
| Mean / median direct distance | 1.74 / 1.40 km |
| Pearson r, distance vs duration | 0.387 |
| Duration IQR flags | 2,064,518 (8.19%) |
| Peak recorded local start hour | 17:00 (2,055,226 trips) |
| Highest recorded trip total, Köln | 2,154,977 |
| Electric-assist recorded trips | 2,857,157 |

Main analytical findings and limitations are explained after each table and chart. The source is not an exhaustive European demand census; missing scheme-days are unknown, not zero. Distances are endpoint distances, not ridden route length. City schemes differ in coverage, so rate-based comparisons use an explicitly defined observed-day threshold. No causal inference is made. The IQR rule flags unusual trips but does not automatically delete them.

## Files

- `notebooks/02_Final_Analysis_Review.ipynb`: finished analytical review notebook with saved outputs.
- `Bike_Sharing_Reader_Report.html`: standalone report with figures and interpretation, no code cells.
- `regional_comparison.html`: interactive Plotly chart.
- `data/`: compact exact full-data aggregates, inventory, reference dimensions and reproducible chart sample.
- `prepare_data.py`: rebuild prepared tables by reading every source trip in chunks; this is separate from the teacher-aligned analysis, so no advanced ETL needs to be memorized.
- `mysql_validation.py`, `sql/`: dedicated MySQL schema, importer, join/grouping queries, row-level comparisons.
- `test_sql_queries.py`, `SQL_QUERY_CHECKS.txt`: deterministic local SQL query test.
- `DATA_SOURCES_AND_PROVENANCE.md`, `CORRECTIONS.md`, `COURSE_CHECKLIST.md`: source/decision and course audit.
- `source/`: original notebook, original repository snapshot, dataset documentation, license and original producer ETL (informational, PostgreSQL, not our MySQL service).
- `requirements.txt`: installation list.

## Rebuild from source (optional, requires several GB of disk)

Full research data: https://github.com/TUMFTM/european-bike-sharing-dataset

The Git LFS archive is [dataset.zip](https://media.githubusercontent.com/media/TUMFTM/european-bike-sharing-dataset/main/full/dataset.zip), 921,063,394 bytes as downloaded. Download and extract it, making sure `trips.csv`, `cities.csv`, `bikes.csv`, `bike_types.csv` are in the same folder. Run:

```powershell
python prepare_data.py --source "C:\path\to\extracted\dataset"
```

This regenerates the data output files (do it only when intentionally rebuilding). Use the exact source archive verified in the provenance file. Chunked reading and row hashes avoid large intermediate joins; the notebook uses those reproducible prepared tables. The analyst should confirm provenance and output counts when using a different archive release.

## License and attribution

Dataset: Waldner, F., Balke, G., Rech, F. and Lellep, M. (2025). *Data-Driven Insights into (E-)Bike-Sharing: Mining a Large-Scale Dataset on Usage and Urban Characteristics - Descriptive Analysis and Performance Modeling.* Transportation. https://doi.org/10.1007/s11116-025-10661-2. Dataset CC BY-NC 4.0; retain attribution and non-commercial limitation. Sara's original project is preserved; this review copy is for educational use, not a public redistribution or claim of sole authorship.
