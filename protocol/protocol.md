# Systematic Mapping Study Protocol

Supplementary material for *A Systematic Mapping Study of Optimization Techniques for the Spatial Partitioning Problem* (submitted to ACM Computing Surveys).

The protocol follows the guidelines of Petersen et al. (2015) for systematic mapping studies and the quality assessment recommendations of Kitchenham and Charters (2007).

## 1. Scope

In this study, *spatial partitioning* refers to territory design, also known as regionalization, districting or zoning: a set of indivisible areal units (e.g., municipalities or census tracts) is aggregated into contiguous regions according to application-driven criteria. Geometric partitioning, spatial indexing and spatial database partitioning are out of scope.

## 2. Research questions

1. What optimization techniques have been used to solve SPPs?
2. In which contexts (problem size) are these techniques applied?
3. Which methods are exact and which are approximations?
4. What evidence exists regarding their performance or solution quality?
5. Is the objective function single- or multi-objective?
6. What metrics are optimized by these spatial optimization techniques?

## 3. Search

| Repository | Search string (topics) | Original search | Update |
|---|---|---|---|
| Elsevier Scopus | ("regionalization" OR "regionalisation" OR "districting") AND "optimization" | 01 Jun 2024 | Aug 2026 |
| ACM Digital Library | ("regionalization" OR "districting") AND "optimization" | 23 Jun 2024 | Aug 2026 |
| IEEE Xplore | ("regionalization" OR "districting") AND "optimization" | 30 Jun 2024 | Aug 2026 |
| Capes Periodicals Portal | ("regionalization" OR "regionalisation" OR "districting" OR "zoning") AND "optimization" | 07 Jul 2024 | Aug 2026 |

Only peer-reviewed journal and conference papers in computing or mathematics were retrieved, with language restricted to English or Portuguese when the repository allowed it. The update in August 2026 used the same strings and criteria and was restricted to records not retrieved in 2024.

## 4. Selection

Selection was performed by two researchers in three stages: (i) title and abstract screening, (ii) full-text reading, and (iii) final eligibility assessment. Disagreements were resolved by discussion. No inter-rater agreement statistic was computed.

### Inclusion criteria

- **i1.** Peer-reviewed primary studies published from 2018 onwards.
- **i2.** Studies whose primary research objective is the development or application of spatial partitioning methods.
- **i3.** Studies that present an empirical evaluation of the proposed approach, with or without comparisons against external baselines.

### Exclusion criteria

- **e1.** Grey literature, non-peer-reviewed materials (e.g., preprints, technical reports and extended abstracts), or articles unavailable in the selected databases.
- **e2.** Studies applied to domains outside computer science or mathematics that lack clear methodological contributions to the computing field.
- **e3.** Studies lacking sufficient technical detail on how the method was performed.
- **e4.** Previous or preliminary versions of a study superseded by a more complete version by the same authors.

Short peer-reviewed papers (e.g., four-page workshop or poster papers) were included when they describe their method and report an empirical evaluation. Extended abstracts lacking these elements were excluded by e1.

### Correspondence with the criteria recorded in 2024

The original search (2024) was conducted as part of a master's dissertation, whose screening forms used a different numbering of the same criteria. The table below maps that numbering to the one above; `selection/selection_records.csv` uses the numbering of this protocol for both rounds.

| 2024 criterion (dissertation) | Criterion in this protocol |
|---|---|
| i1. Fully available in scientific databases | e1 (unavailable) |
| i2. Peer-reviewed and published after 2018 | i1 |
| i3. Empirical evaluation of the proposed approach | i3 |
| i4. Uses spatial partitioning as the goal or as an intermediate step | i2 |
| e1. Main area is not computing or mathematics | e2 |
| e2. Vague description of the technique | e3 |
| e3. A more recent version of the work exists | e4 |
| Scoring criterion (a), applied as exclusion after full-text reading: focus on partitioning *n* units into *k* disjoint, contiguous regions | i2 |

## 5. Quality assessment

Each study was rated on six criteria: Yes (1), Partially (0.5) or No (0). The total score ranges from 0 to 6. The assessment was not used to exclude studies.

| Id | Criterion | Partial rating (0.5) when |
|---|---|---|
| QA1 | Objectives: are the research aims and the specific spatial partitioning problem clearly defined? | — |
| QA2 | Methodology: is the algorithm, heuristic or formulation described with sufficient detail and rigor? | the method is only briefly outlined (superficial pseudocode, optimization of the objective function not described, hyperparameter tuning not documented) |
| QA3 | Reproducibility: is the experimental setup documented, and are the datasets available or well described? | data sources and settings are described but code/data are not shared, or are available only on request (0 when sources are not identified either) |
| QA4 | Metrics: are the evaluation metrics clearly defined, justified and appropriate? | metrics are used but not defined |
| QA5 | Baselines: is the approach evaluated against suitable baselines (state-of-the-art methods or exact optimal bounds)? | comparisons only against internal variants of the model, or against a manual or currently adopted plan (0 when there is no comparison) |
| QA6 | Findings: are the conclusions supported by the experimental results? | — |

## 6. Data extraction

For each included study, the following data were extracted (see `data_extraction/data_extraction.csv`):

- technique (RQ1);
- largest instance solved, in number of units *n* and regions *k* (RQ2);
- approach type: exact, exact without contiguity, hybrid or heuristic (RQ3);
- worst-case gap to the optimum, when reported (RQ4);
- single- or multi-objective formulation (RQ5);
- metrics optimized in the objective functions (RQ6);
- application area.
