# Revision and correction log

| Original issue | Revision |
|---|---|
| Summary described 1,000 trips despite full dataset code | Recomputed every key result from the actual full source; reconciled totals and labels |
| Missing battery readings treated as entirely uninformative | Joined bikes/types and measured valid readings by propulsion; retained structural nulls |
| City IDs ranked incorrectly in text | Used named schemes, actual counts, separate Warsaw IDs and dates |
| Correlation included arbitrary categorical IDs | Pearson/covariance only across valid measurements; no causal claims |
| Unit labels inconsistent | Minutes, km, % and local hours explicit on tables and axes; distance described as straight-line |
| No final documented cleaning decisions | Added complete-source checks, before/after counts, treatment rules, no automatic outlier removal |
| Broad recommendations based on raw trip totals | Added observed-day and distinct-bike comparisons; coverage thresholds and limitations |
| No real time analysis or relevant test | Added localized monthly/hour/day patterns, paired complete-week Wilcoxon with limitations |
| Missing reproducible setup and SQL | Added preparation, compact tables, requirements, MySQL schema/import/queries/validations and local SQL test |
| First-row sample used for some text | Full analysis; reproducible random sample only for visualization |
| Too much duplicated analysis | One sequenced notebook with questions, code/chart/table, interpretation, limitations and recommendations; original preserved |

The full analytical notebook has been run and checked. MySQL live validation awaits Sara's own local server because the development environment blocked socket use. Do not mark the instructor's live SQL requirement complete until Sara verifies her server.
