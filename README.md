# MMR coverage inequalities in Sheffield, focus on S3 and S4

Open-data analysis for SMP466 Critical Reflections in Global Health (Part 2). Public for verification.

- `S3_S4_resumo.md`: summary of results and data sources with download links (section 5).
- `S3_S4_gap_coverage.md`: working decisions.
- `analysis/`: scripts, numbered in run order (`01_download.py` fetches the raw data into `data/raw/`, which is not in this repo because of size).
- `results/`: output tables. `report/`: report and figures.

Run example: `python analysis/01_data.py .`, then the other files in order. Python 3 with pandas, numpy, geopandas, matplotlib, statsmodels, requests.


## Scripts (`analysis/`, run in order)

Six files, one per stage. Each holds several named steps (functions) that used to be separate scripts. Run `python analysis/<file> <project folder>` for all steps of a file, or add `--only <step> ...` for some.

| File | Steps | Needs |
|---|---|---|
| `01_data.py` | `download` (Fingertips, IMD, NHS Digital, ONS), `census` (Census 2021) | internet |
| `02_tables.py` | `study1` (time series), `study2` (practice and neighbourhood tables), `income`, `map_data`, `districts` | `--msoa-names <folder with msoa_names.csv>` for `map_data`; `--postcode-polygons <S.geojson>` for `districts` (see its docstring for the source) |
| `03_models.py` | `risk`, `allchildren`, `risk_forest`, `report_numbers`, `adjusted_rr` | step 02 done |
| `04_figures.py` | `figs`, `draft_maps`, `riskfigs`, `maps` (final, uses `map_template.html`), `cohorts_fig`, `income_only_figs` | steps 02 and 03 done |
| `05_s3s4.py` | `s3s4`, `s3s4_practices_ethnicity`, `heterogeneity`, `maps_s3s4` | steps 02 to 04 done |
| `06_report.py` | `build_report` | Microsoft Edge installed |

Each step starts with a docstring that says what it does, what it reads and what it writes.

### Terms used in the scripts

| Term | Meaning |
|---|---|
| MMR | measles, mumps and rubella vaccine (2 doses recommended) |
| Booster | pre-school booster given with the second MMR dose (DTaP/IPV) |
| Fingertips | OHID's public health data portal, source of vaccination coverage |
| OHID | Office for Health Improvement and Disparities (England) |
| GP practice | general practitioner (family doctor) surgery |
| LSOA | Lower layer Super Output Area: a small neighbourhood of about 1,500 people |
| MSOA | Middle layer Super Output Area: a group of LSOAs, about 7,500 people |
| IMD | English Indices of Multiple Deprivation (2025); income deprivation = share of people in income deprivation |
| Census 2021 | ONS census for England and Wales, downloaded through Nomis |
| Quintile | one fifth of the practices (or LSOAs) after ranking them; Q1 lowest, Q5 highest |
| RR | relative risk: risk in a group divided by risk in the reference group (Q1) |
| RD, pp | risk difference, in percentage points |
| CI | 95% confidence interval |
| Poisson regression, offset, HC1 | model for counts; the offset (log of children) makes it a model of rates; HC1 = robust standard errors |
| WLS | weighted least squares (linear regression where larger practices count more) |
| SII | Slope Index of Inequality: coverage difference between the most and least deprived ends |
| Ecological design | results describe areas, not individual children |

Checks: after merging and rewriting for readability, steps `study1`, `riskfigs`, `maps`, `income_only_figs`, `s3s4`, `heterogeneity` and `maps_s3s4` were re-run and gave byte-identical outputs to the previous version. Steps that use `statsmodels` (`study2`, `income`, `risk`, `allchildren`, `risk_forest`, `report_numbers`, `adjusted_rr`, `cohorts_fig`, `s3s4_practices_ethnicity`), the ones that download data (`download`, `census`, `draft_maps`, `map_data`, `districts`) and `build_report` were only syntax-checked.

## AI statement

This repository was built with Claude Code (Anthropic), in a human-in-the-loop process.

Claude Code was used to:
- write the scripts that download the open data, process it and run the analyses (practice and district coverage, neighbourhood estimates, Poisson risk models);
- produce the tables, figures and maps;
- draft the summary (`S3_S4_resumo.md`) and this README, including the methods and the data source links.

The human author set the research question and the focus (S3 and S4), chose the variables and the structure of the analysis, and reviewed the outputs and requested changes at each step. Methods and decisions were checked against the code by the author.

This is not a peer-reviewed analysis. It is prone to error and open to revision.

## Methods

Design: descriptive **ecological** study. The unit of analysis is the GP practice (or the LSOA, a neighbourhood of about 1,500 people). Only published, aggregated open data are used, so results describe areas and not individual children. Each formula below names the step in `analysis/` that computes it.

**Notation.** p = GP practice; l = LSOA; d = postcode district. For practice p: n_p = children in the cohort (denominator), v_p = children vaccinated (count), D_p = n_p − v_p = children not fully vaccinated, c_p = 100·v_p/n_p = coverage (%). w_pl = patients of practice p who live in LSOA l (NHS Digital registrations, October 2026, all ages).

### 1. Data and outcomes
Source: OHID Fingertips, cohort 2024/25 (practice level also 2021/22 to 2024/25). Practice level is the only level published for GP practices.
- **Age 5** (indicator 93926): children with at least two MMR doses and the pre-school booster (DTaP/IPV: diphtheria, tetanus, pertussis, polio). There is no practice-level data for MMR alone at age 5.
- **18 months** (indicator 93925): children with at least one MMR dose between 1 and 1.5 years.
- **City series** (indicators 30309, 30310, 30311, Sheffield and England, 2010/11 to 2025/26): one dose by age 2, one dose by age 5, two doses by age 5. Dose gap = one dose by age 5 − two doses by age 5, in percentage points.

A child who does not meet the outcome counts as not fully vaccinated, including children who started and did not finish. Area characteristics per LSOA: income deprivation score (IMD 2025 income domain, a rate from 0 to 1; maps show it ×100) and Census 2021 percentages (ethnic group, religion, households with no English-speaking adult, social renting, households with 5 or more people as a crowding proxy, households with dependent children, residents aged 0 to 4).

### 2. Coverage by postcode district — `02_tables.py`, step `districts`
Each practice is assigned to the district at the start of its own postcode ("S3 9DL" is S3). All 74 practices are used, with no minimum size.

$$C_d=100\,\frac{\sum_{p\in d} v_p}{\sum_{p\in d} n_p}$$

This is the average of the practice coverages weighted by n_p. Example, S4: (83 + 57) / (126 + 79) = 68.3%. It measures children registered in practices **located** in the district, not children who **live** there. Sheffield (the reference value) is the same ratio over all practices.

### 3. Practice catchment profile — `02_tables.py`, step `study2`
Coverage belongs to the practice, so each practice is described by the neighbourhoods where its patients live. For an LSOA characteristic x_l:

$$X_p=\frac{\sum_{l} w_{pl}\,x_l}{\sum_{l} w_{pl}}$$

Patients recorded as living outside Sheffield LSOAs (or as "CLOSED") are left out of the weights. A sensitivity version weights by w_pl · (under-5 residents / residents of l); it is used only for the Spearman check (`study2_spearman.csv`).

### 4. Coverage estimate for each LSOA (maps) — `04_figures.py` `maps`, `05_s3s4.py` `s3s4`
The same patient lists are used in the other direction. Over practices q with n_q ≥ 30:

$$\hat C_l=\frac{\sum_{q} w_{ql}\,c_q}{\sum_{q} w_{ql}}$$

The weights are renormalised over the practices kept. **Assumption:** every patient of an LSOA has the coverage of the practice where they are registered, so a practice affects all the LSOAs it serves equally. It is a smoothed area-level estimate, not coverage measured in children. Registrations cover all ages and are dated October 2026, coverage is 2024/25. A neighbourhood receives the coverage of practices anywhere in the city. For these reasons it can disagree with section 2: S3 is 62.2% by practice location and 73.1% as the simple mean of its nine LSOA estimates.

### 5. Population profile of S3, S4 and Sheffield — `05_s3s4.py`, step `s3s4`
Each LSOA belongs to the district polygon that contains its representative point. District values are population-weighted means of the LSOA values:

$$\bar x_d=\frac{\sum_{l\in d} \mathrm{pop}_l\,x_l}{\sum_{l\in d} \mathrm{pop}_l}$$

Correlations between estimated coverage and LSOA characteristics inside S3 and S4 are Pearson correlations over those LSOAs.

### 6. Risk of an incomplete schedule by quintile — `03_models.py`
**Quintiles.** Practices are ranked on a catchment characteristic X_p and split into five groups with equal numbers of practices (not of children); Q_p ∈ {1,…,5}, 1 = lowest value. Included practices: n_p ≥ 30 for the 2024/25 cohort; for the four cohorts pooled (2021/22 to 2024/25, counts summed over years) n ≥ 120 in total and data in all four years (67 practices).

**Model** (steps `risk`, `risk_forest`, `allchildren`). Poisson regression for the count of children not fully vaccinated, with log(n_p) as offset so that it models a rate:

$$\log E[D_p]=\log n_p+\alpha+\sum_{k=2}^{5}\beta_k\,\mathbb{1}(Q_p=k)$$

- Relative risk versus Q1: RR_k = e^{β_k}. Because outcomes are common (up to about 30%), the Poisson model with a log link is used as a "modified Poisson" model: the RR is consistent and the variance is corrected with robust (HC1, sandwich) standard errors. 95% CI = exp(β_k ± 1.96·SE).
- Risk in quintile k: r_k = 100·Σ D_p / Σ n_p over the practices in k (in `risk_forest` it is e^{coefficient} of the model without intercept, which is the same number). Risk difference RD_k = r_k − r_1 in percentage points; its SE uses the delta method (quintiles contain different practices, so no covariance).
- Trend (`risk_forest`): same model with Q_p entered as one numeric variable, log E[D_p] = log n_p + α + β·Q_p. RR per one-quintile step = e^{β}.
- Excess (`risk`, `allchildren`): D_total − N_total · r_1/100 is the number of unvaccinated children that would not exist if every practice had the risk of Q1, and its share of D_total.

**Adjustment** (step `adjusted_rr`). For ethnic group, religion and language the model also holds the catchment income deprivation score I_p, so every RR is adjusted for deprivation:

$$\log E[D_p]=\log n_p+\gamma_0+\gamma_1 I_p+\sum_{k=2}^{5}\delta_k\,\mathbb{1}(Q_p=k),\qquad \mathrm{RR}=e^{\delta_5}$$

For income deprivation itself only its quintiles enter (RR not adjusted). Results are shown as the highest versus the lowest quintile, for the 2024/25 cohort and for the pooled cohorts. No correction was made for multiple comparisons. The figures for S3 and S4 use income deprivation only (step `income_only_figs`, reading the tables of `risk_forest`).

### 7. Weighted regressions and inequality index — `02_tables.py` `study2`, `03_models.py` `report_numbers`
Practices with n_p ≥ 30, coverage c_p as outcome, weights n_p (weighted least squares, WLS):

$$c_p=\theta_0+\theta_1 I_p+\theta_2 X_p+\varepsilon_p$$

(`study2`: one model per characteristic X_p; `report_numbers`: with 95% CI, repeated after removing practices whose Cook's distance exceeds 4/n, i.e. practices with a large influence on the fit; `income` repeats it with net household income from ONS, assigned to LSOAs through their MSOA.) Spearman rank correlations between each characteristic and coverage are in `study2_spearman.csv`.

**Slope Index of Inequality (SII).** Practices are ordered from the most to the least deprived; the ridit of practice p is its cumulative share of children, with half of its own children counted: r_p = (Σ_{j before p} n_j + n_p/2) / Σ n. The SII is the slope θ in a WLS fit of c_p on r_p (weights n_p): the difference in coverage, in percentage points, between the least and the most deprived end.

### 8. Cohorts of other ages — `02_tables.py` `study1`, `03_models.py` `allchildren`, `report_numbers`
Published coverage exists only for ages 2 and 5. Each cohort is taken at its own fifth birthday and cohorts are added: twelve Sheffield cohorts (2013/14 to 2024/25, children now aged about 5 to 16) give a city total of children without two doses, and the practice analysis pools four cohorts. Children who caught up after the age at which they were counted remain counted as not vaccinated, so older cohorts overstate current gaps. The 2015/16 value (dose gap 0.7 points; mean of the other years 7.5, SD 1.1) follows a vaccination campaign and is kept; a sensitivity analysis replaces it by the mean risk of the years either side. Confidence intervals for proportions in `cohorts_fig` are Wilson intervals.

### 9. Missing data and exclusions
No values were imputed. Practices with fewer than 30 children in 2024/25 (8 of 74, holding 174 of 6,336 children) are left out of the models, because percentages of small groups are unstable; they remain in the district coverage (section 2). Census and deprivation values are complete for all 343 LSOAs. The median practice has 99.1% of its list in Sheffield LSOAs (minimum 74.4%).

### 10. Software
Python 3.13 with pandas, numpy, scipy and statsmodels (`GLM` with Poisson family, `WLS`, Wilson interval); geopandas and matplotlib for maps and figures.

## Data sources and links
See section 5 of `S3_S4_resumo.md`.
