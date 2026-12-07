# Who is least vaccinated? Sociodemographic and ethnic patterns in MMR coverage in Sheffield

*A descriptive ecological study of GP practices and neighbourhoods. SMP466 Critical Reflections in Global Health, Part 2.*

## 1. Methodology

- **Design.** Descriptive ecological study of Sheffield with open data only: a city time series (2010/11 to 2025/26) and a cross-section of GP practices (66 analysed in 2024/25, and four cohorts pooled, 2021/22 to 2024/25).
- **Outcomes.** City level: MMR with one dose at ages 2 and 5 and two doses at age 5. Practice level: one dose by 18 months, and two doses plus the pre-school booster at age 5.
- **Area characteristics.** Each practice is described by the neighbourhoods where its patients live: income deprivation (IMD 2025), and ethnic group, religion and household language (Census 2021).
- **Association.** Relative risk of not being fully vaccinated in the highest compared with the lowest fifth of practices: first for income deprivation alone, then for each characteristic adjusted for income deprivation.
- **Maps.** Neighbourhood coverage is estimated from the practices its residents use.
- **Data handling.** Practices with fewer than 30 children were excluded and no values were imputed. The 2015/16 city value is real, after a 2013 campaign, and was kept.

## 2. Results

### 2.1 Trend in coverage in Sheffield

![Sheffield and England MMR coverage and dose gap, 2010/11 to 2025/26](figures/study1_timeseries.png)

*Figure 1. MMR coverage at age 5 (left) and gap between first and second dose (right), Sheffield and England.*

### 2.2 Where coverage is lowest, and where deprivation, ethnicity and language are concentrated

![Estimated MMR coverage at age 5 by neighbourhood, with GP practices](figures/map_cov.png)

*Figure 2. Estimated coverage with two MMR doses and the booster at age 5, 2024/25.*

![Income deprivation score by neighbourhood](figures/map_inc.png)

*Figure 3. Income deprivation score (IMD 2025), by LSOA.*

![Black residents by neighbourhood](figures/map_black.png)

*Figure 4. Black residents (%), by LSOA.*

![Households with no English-speaking adult by neighbourhood](figures/map_noeng.png)

*Figure 5. Households with no English-speaking adult (%), by LSOA.*

### 2.3 Association with deprivation and ethnic composition

![Relative risk of not being fully vaccinated, highest versus lowest fifth of practices, adjusted for income deprivation](figures/adjusted_rr.png)

*Figure 6. Relative risk (95% CI), highest versus lowest fifth of practices, adjusted for income deprivation (first row not adjusted).*

## 3. Discussion

### 3.1 Main finding

- Deprivation is the main finding. Practices serving the most income-deprived fifth have about five times the risk of an incomplete schedule at age 5 (RR 5.12, 95% CI 3.82 to 6.85).
- The gradient is already present at the first dose (RR 4.09, 95% CI 3.17 to 5.29), so inequality does not begin with the second dose. About 7 to 9 points of children are lost between first and second dose, with little change since 2016/17.

### 3.2 Ethnicity, language and religion

- Deprivation overlaps strongly with ethnic composition and household language. After adjustment, areas with larger Black populations (RR 2.69, 95% CI 1.71 to 4.23) and more households without an English-speaking adult (1.93, 1.28 to 2.92) still had higher risk; areas with more White British residents had lower risk (0.55, 0.36 to 0.85).
- These are area-level associations, not measurements of individual families, and the variables are correlated with one another, so no RR is an independent effect.
- Religion cannot be separated from ethnicity, language and deprivation, and the porcine gelatine hypothesis cannot be tested with area data. Whether the new MMRV vaccine contains gelatine must be checked first.

### 3.3 Implications

- Targeting by place is supported: the most deprived fifth of practices holds 21% of the children but 39% of those not fully vaccinated.
- Actions should address place and access barriers (language, registration, convenience), not ethnic or religious groups, to avoid stigma.

### 3.4 Strengths and limitations

- **Strengths.** All data are open, every association comes with a confidence interval, and the practice-to-neighbourhood link uses where patients live and not where the practice is.
- **Ecological design.** Area-level associations do not show that the individual families of a group are those who miss doses.
- **Timing and weights.** Patient lists are from October 2026, outcomes from 2021/22 to 2024/25, and the Census from 2021. The list covers all ages.
- **Outcome definition.** The practice-level measure includes the pre-school booster, and cohorts counted at their fifth birthday ignore later catch-up.
- **Inference.** Confidence intervals do not account for clustering of nearby practices, 66 practices is a small number for robust standard errors, 33 models were fitted without correction for multiple testing, and quintile cut-points were set from the same data.
- **Schedule change.** A change to the schedule in 2026, which must be confirmed, may break the comparability of the age-5 indicator for children born after the change.
