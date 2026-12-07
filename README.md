# MMR coverage inequalities in Sheffield, focus on S3 and S4

Open-data analysis for SMP466 Critical Reflections in Global Health (Part 2). Public for verification.

- `S3_S4_resumo.md`: summary of results and data sources with download links (section 5).
- `S3_S4_gap_coverage.md`: working decisions.
- `analysis/`: scripts, numbered in run order (`01_download.py` fetches the raw data into `data/raw/`, which is not in this repo because of size).
- `results/`: output tables. `report/`: report and figures.

Run example: `python analysis/01_download.py .`, then the numbered scripts. Python 3 with pandas, numpy, geopandas, matplotlib, statsmodels, requests.


## AI statement

This repository was built with Claude Code (Anthropic), in a human-in-the-loop process.

Claude Code was used to:
- write the scripts that download the open data, process it and run the analyses (practice and district coverage, neighbourhood estimates, Poisson risk models);
- produce the tables, figures and maps;
- draft the summary (`S3_S4_resumo.md`) and this README, including the methods and the data source links.

The human author set the research question and the focus (S3 and S4), chose the variables and the structure of the analysis, and reviewed the outputs and requested changes at each step. Methods and decisions were checked against the code by the author.

This is not a peer-reviewed analysis. It is prone to error and open to revision.

## Methods

Outcomes are two measures from OHID Fingertips, 2024/25, one count and one denominator per GP practice:
- **Coverage at age 5** (indicator 93926): children with at least two MMR doses and the pre-school booster (DTaP/IPV).
- **First dose** (indicator 93925): children with at least one MMR dose between 1 and 1.5 years.

### 1. District coverage (S1, S2, S3, S4, ...)
Script: `analysis/18_districts.py`.
1. The 74 Sheffield practices in the Fingertips list are located by the postcode of the practice (NHS Spine ODS).
2. Each practice goes to the district given by the start of its postcode ("S3 9DL" is S3).
3. District coverage = sum of vaccinated children / sum of children in the district's practices. This is the average of the practice coverages weighted by the number of children in each practice.
4. All 74 practices are used, with no minimum size.

Example, S4 (2 practices): Page Hall 65.9% of 126 children (about 83 vaccinated) and Upwell Street 72.2% of 79 (about 57). Coverage = 140 / 205 = 68.3%. S3 has 5 practices and 436 children (62.2%).

This measures the children registered in practices **located** in the district. It does not measure the children who **live** there.

### 2. Neighbourhood (LSOA) coverage estimate
Scripts: `analysis/15_maps.py`, `analysis/19_s3s4.py`.
1. Fingertips gives coverage per practice, not per neighbourhood.
2. NHS Digital (GP registrations, October 2026) gives the number of patients of each LSOA registered in each practice.
3. LSOA coverage = average of the practice coverages, weighted by the number of that LSOA's patients registered in each practice.
4. Only practices with at least 30 children in the age-5 denominator are used. Weights are renormalised over those practices.

Assumption: everyone from an LSOA registered in a practice has that practice's coverage, so a practice affects all the LSOAs it serves equally.

Limitations of this estimate:
- **Ecological design.** It is an area-level estimate, not coverage measured in children, and it cannot show differences between groups inside a practice.
- **Weights.** The registrations cover all ages, not only children.
- **Timing.** Registrations are from October 2026 and coverage from 2024/25.
- **Spread.** A neighbourhood gets the coverage of practices anywhere in the city where its residents register, not only those inside its district.

Because of these differences the two measures can disagree: S3 is 62.2% by practice location and 73.1% as the simple mean of its nine LSOAs.

### 3. Population profile
Census 2021 and IMD 2025 values are taken per LSOA. Each LSOA is assigned to a postcode district by the district polygon that contains its representative point. District figures are averages of the LSOAs weighted by LSOA population. Households with 5 or more people are used as a crowding proxy.

### 4. Risk models (all Sheffield practices)
Scripts: `analysis/11_risk_forest.py`, `analysis/16_adjusted_rr.py`, `analysis/20_income_only_figs.py`.
1. **Practice catchment.** The characteristics of a practice (income deprivation, ethnic composition, language) are the average of its patients' LSOAs, weighted by the number of patients in each LSOA.
2. **Quintiles.** Practices are grouped into fifths by the characteristic.
3. **Model.** Poisson regression of the number of children not fully vaccinated, with the log of the number of children as offset and robust (HC1) standard errors. Relative risk is compared with the lowest fifth.
4. **Practices.** Only those with at least 30 children (2024/25) or at least 120 (four cohorts pooled, 2021/22 to 2024/25).
5. **Adjustment.** For ethnic composition and language, the highest versus lowest fifth is estimated adjusting for income deprivation.

Area-level associations do not describe individual families, and the characteristics are correlated with each other.

## Data sources and links
See section 5 of `S3_S4_resumo.md`.
