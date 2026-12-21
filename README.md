# SMS_OptimizationTechniques_SpatialPartitioningProblem

Supplementary material for the article *A Systematic Mapping Study of Optimization Techniques for the Spatial Partitioning Problem* (submitted to ACM Computing Surveys).

## Contents

| Folder | File | Description |
|---|---|---|
| `protocol/` | `protocol.md` | Research questions, search strings and dates, inclusion and exclusion criteria, quality assessment rubric and data extraction fields. |
| `selection/` | `selection_records.csv` | Every record returned by the searches (486), with repository, round (2024 or 2026), decision, selection stage and criteria that led to its exclusion. |
| `selection/` | `selection_flowchart.pdf` / `.png` | Study selection flow diagram, with the original search and its update side by side (both applied the same criteria), by stage and criterion. |
| `selection/` | `make_flowchart.py` | Regenerates the flow diagram from `selection_records.csv` (requires Graphviz). |
| `quality_assessment/` | `quality_assessment_scores.csv` | Ratings of the 54 included studies on criteria QA1–QA6, total score and the justification of every rating below 1. |
| `data_extraction/` | `data_extraction.csv` | Data extracted from the 54 included studies (search round, venue and venue field, countries, technique, instance size, approach type, approximation gap, objectives, metrics, application area, QA score). |
| `bibliometrics/` | `fig_year`, `fig_venue_field`, `fig_country`, `fig_family_year`, `fig_instance_size` (`.pdf`/`.png`) | Distribution of the studies by year, venue field and country, evolution of the technique families over time, and size of the largest instance solved by technique family (log scale). |
| `bibliometrics/` | `bibliometrics.py` | Regenerates the figures from `data_extraction.csv`. |
| `experiments/` | `stats_amts_vs_ga.py` | Statistical comparison between AMTS and GA reported in Section 6 (reads the experiments database in read-only mode). |
| `experiments/` | `stats_amts_vs_ga.csv`, `stats_amts_vs_ga_table.tex` | Outputs of the script above. |
| `experiments/` | `budget_matched_amts_vs_ga.py`, `budget_matched_amts_vs_ga.csv` | Budget-matched sensitivity check of the bi-objective rHV comparison (GA runs that used the full 8-hour budget in SP and MG; AMTS runs that ended within the longest GA run in AM and RN). |

## Study selection in numbers

| Stage | 2024 search | 2026 update | Total |
|---|---|---|---|
| Records identified | 335 | 151 | 486 |
| Duplicates removed | 16 | 20 | 36 |
| Records screened | 319 | 131 | 450 |
| Excluded by eligibility criteria | 264 | 112 | 376 |
| Full texts assessed | 55 | 19 | 74 |
| Excluded after full-text reading | 17 | 3 | 20 |
| **Studies included** | **38** | **16** | **54** |

## Notes on the bibliometric data

- **Country:** country of the first author's affiliation, taken from the first page of each article; `countries` lists all affiliation countries.
- **Venue field:** Operations Research, Computer Science, Geographic Information Science, Mathematics or Other (energy, ecology and physics journals), assigned by the authors from the scope of each venue.
- **Technique family:** derived from `technique_code` (exact MILP, hybrid, iterative heuristics, evolutionary metaheuristics, hierarchical clustering, other).

## Selection records: column description (`selection/selection_records.csv`)

| Column | Description |
|---|---|
| `round` | `2024` (original search) or `2026` (update); both rounds applied the same protocol and criteria. |
| `repository` | Scopus, ACM, IEEE or Capes (Capes Periodicals Portal). |
| `record_id` | Position of the record in the repository results. |
| `reference` | Bibliographic reference (2024) or title and DOI (2026). |
| `decision` | `Included` or `Excluded`. |
| `stage` | Stage in which the record was excluded: `Duplicate removal`, `Eligibility criteria` or `Full-text reading`. |
| `reason` | Criteria not met, separated by `;` (see `protocol/protocol.md`). |
| `bibkey` | Key of the included study in the article's bibliography. |

## Experiments

The experiments of Section 6 were run with the SAD-REG system, whose source code is available at <https://github.com/caiotavaresc/SAD_REG>. The SQLite database with all executions (parameters, Pareto sets, logs and evaluation metrics), about 49 GB, is available on Zenodo: <https://doi.org/10.5281/zenodo.21330030>. **Benchmark instances.** The municipal adjacency graphs, populations and health-workforce attributes of all 27 Brazilian states, including the seven instances used in the paper (RR, AP, AC, AM, RN, SP, MG), are in the `data/` folder of the SAD-REG repository, with the current health-region assignment of each municipality (`data/rl_municip_regsaud.csv`).

**Time budget.** All techniques had the same maximum time budget: 4 hours (14,400 s) for the single-objective problems and 8 hours (28,800 s) for the bi-objective problem. Each heuristic configuration was run once (single seed).

`experiments/stats_amts_vs_ga.py` reproduces the statistical analysis from that database:

```bash
pip install numpy scipy
python experiments/stats_amts_vs_ga.py --db path/to/sad_reg.db
python experiments/budget_matched_amts_vs_ga.py --db path/to/sad_reg.db
```
