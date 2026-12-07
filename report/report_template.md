# Who is least vaccinated? Sociodemographic and ethnic patterns in MMR coverage in Sheffield

*A descriptive ecological study of GP practices and neighbourhoods. SMP466 Critical Reflections in Global Health, Part 2. 13 November 2026.*

## 1. Methodology

### 1.1 Aim and design

The aim was to identify which sociodemographic and ethnic groups live in the areas of Sheffield with the lowest measles, mumps and rubella (MMR) vaccine coverage, to measure how large the gaps are, and to describe how coverage and the gap between the first and second dose have changed over time. The study has two parts that use the same open data. The first is a descriptive time series of coverage for Sheffield as a whole. The second is a cross-sectional ecological study in which the unit of analysis is the GP practice. The study uses only published, aggregated data and follows the STROBE reporting guideline for cross-sectional studies.

### 1.2 Setting and population

The setting is the city of Sheffield: 74 GP practices (the Sheffield place of South Yorkshire Integrated Care Board, code 03N), 343 lower-layer super output areas (LSOAs, 2021 boundaries) and 70 middle-layer super output areas (MSOAs). The population is children who reached their fifth birthday in the financial years studied. The time series covers 2010/11 to 2025/26. The practice-level analysis covers 2021/22 to 2024/25, the only years published at practice level, with 2024/25 as the main cross-section.

### 1.3 Outcomes

At local authority level the outcomes are the percentage of children with one dose of MMR by age 2, one dose by age 5, and two doses by age 5. The dose gap is one dose at age 5 minus two doses at age 5, in percentage points.

At practice level there are two outcomes. The first is the percentage of children with at least one MMR dose between 1 and 1.5 years. The second is the percentage of children aged 5 who received at least two MMR doses and the pre-school booster against diphtheria, tetanus, pertussis and polio. The second outcome is therefore stricter than two doses of MMR alone and gives lower values. A child who does not meet an outcome is counted as not fully vaccinated for that outcome; this includes children who started the schedule and did not finish it. All indicators come from the Office for Health Improvement and Disparities Fingertips service.

### 1.4 Area characteristics

Characteristics of each LSOA came from five open sources.

- Income deprivation: the income domain score of the English Indices of Deprivation 2025, a rate between 0 and 1 that is higher where more residents are income deprived. Maps show the score multiplied by 100.
- Ethnic group, religion, household language and tenure: Census 2021 tables for ethnic group, religion, household language and tenure, expressed as percentages of residents or households. Black residents are the sum of all Black, Black British, Black Welsh, Caribbean or African groups. Roma and Gypsy or Irish Traveller residents are combined. The language variable is the percentage of households in which no adult has English as a main language.
- Age: Census 2021 count of children aged 0 to 4, used for an alternative weighting.
- Household income: the Office for National Statistics model-based estimate of net annual household income for the year ending March 2023, available for MSOAs.

### 1.5 Linking practices to neighbourhoods

Coverage belongs to the practice and not to a place, so each practice was described by the characteristics of the neighbourhoods where its registered patients live. The NHS Digital file of patients registered at each practice by LSOA (October 2026) gives the number of patients w<sub>pl</sub> of practice p living in LSOA l. The exposure of practice p is the weighted mean of the LSOA value x<sub>l</sub>:

$$eq1$$

Only LSOAs in Sheffield were used. In a sensitivity analysis the weight was multiplied by the share of the LSOA population aged 0 to 4. Household income, available at MSOA level, was assigned to each LSOA through the MSOA name, and all 70 Sheffield MSOAs were matched.

For mapping, the same patient lists were used in the other direction. The coverage estimate for an LSOA is the average coverage of the practices with which its residents are registered, weighted by the number of residents registered at each (practices with at least 30 children only). It is a smoothed estimate that reflects the services used by the people of a neighbourhood and not a measured coverage for that neighbourhood. Neighbourhood names are the House of Commons Library names for MSOAs.

### 1.6 Statistical analysis

**Time series.** Levels, year-to-year changes and the dose gap are described for Sheffield and for England; no model was fitted to the series.

**Association with practice characteristics.** Practices are indexed by p. The outcome y<sub>p</sub> is the percentage of children aged 5 with two MMR doses and the booster in 2024/25, I<sub>p</sub> is the catchment income deprivation score, and X<sub>p</sub> is one other catchment characteristic. Two weighted least squares models were fitted, with the number of children in the practice cohort n<sub>p</sub> as the weight:

$$eq2$$

$$eq3$$

Model B was run once for each characteristic, so each coefficient is adjusted for income deprivation and for nothing else. Coefficients are reported with 95% confidence intervals. A coefficient for income deprivation is per one unit of the score, so that a coefficient of -47 means 4.7 percentage points lower coverage for each 0.1 increase. The slope index of inequality (SII) is the predicted difference in coverage between the least and the most deprived end of the practice distribution, with r<sub>p</sub> the relative rank of the practice in deprivation (0 for the most deprived, 1 for the least):

$$eq4$$

Spearman rank correlations, unweighted, describe the strength of each bivariate association. No correction was made for multiple comparisons.

**Risk measures.** Practices were divided into five groups (quintiles) of each catchment characteristic, with the first quintile as reference. For each group the risk is the percentage of children not fully vaccinated. The relative risk (RR) of quintile k against quintile 1 comes from a Poisson model for the number of children not fully vaccinated D<sub>p</sub>, with the log of the cohort size as offset and heteroskedasticity-robust (HC1) standard errors. A second model with the quintile as a single numeric term gives the RR per one-quintile step, with a trend test:

$$eq5$$

The risk difference (RD) between a quintile and quintile 1 is given in percentage points, with a 95% confidence interval from the delta method:

$$eq6$$

**Children of other ages.** Published coverage exists only for children at ages 2 and 5. To describe children of other ages, each cohort was taken at its own fifth birthday and the cohorts were added together. Twelve local authority cohorts (the 2013/14 to 2024/25 fifth birthdays, now aged about 5 to 16) give a city total. At practice level the four cohorts of 2021/22 to 2024/25 were pooled and the risk measures were repeated. Children who caught up after the age at which they were counted remain counted as not fully vaccinated, so older cohorts overstate current gaps.

### 1.7 Outliers and missing data

- **Small practices.** Percentages for practices with few children are unstable. Practices with fewer than 30 children in the 2024/25 cohort were excluded from the cross-sectional analysis: 8 of 74 practices, holding 174 of 6,336 children (2.7%). The pooled analyses required at least 120 children across the four cohorts and data in all four years, which kept 67 practices.
- **Implausible value in the city series.** The 2015/16 cohort shows two-dose coverage of 95.2% and a dose gap of 0.7 points. In the other years the gap averages 7.5 points (standard deviation 1.1), so this value lies 6.0 standard deviations from the mean, and England shows no similar change. It was kept in the figure, flagged as probably an error in the data or its definition, and not interpreted. City totals of unvaccinated children are given as published and again with this cohort replaced by the average rate of the years on either side.
- **Influential practices.** Cook's distance was computed for each weighted model, and practices above the threshold 4/n (3 to 8 practices per model) were excluded in a sensitivity analysis. Results with and without these practices are reported side by side.
- **Missing data.** No values were imputed. One of the eight small practices also had no exposure data and was excluded with them. The Census and deprivation values were complete for all 343 LSOAs. Patients recorded as closed or living outside Sheffield LSOAs were left out of the weights; the median practice had 99.1% of its list in Sheffield LSOAs (minimum 74.4%). Census counts of zero were kept as published.

### 1.8 Software

Analyses used Python 3.13 with pandas, SciPy and statsmodels, and maps and figures were drawn with geopandas and matplotlib. All inputs are open data.

## 2. Results

### 2.1 Trend in coverage in Sheffield

Two-dose MMR coverage at age 5 in Sheffield was 88.8% in 2020/21 and has been between 85.2% and 86.2% in each of the five years since (85.3% in 2025/26). It is 1.5 points above the England figure of 83.8%. One dose by age 2 fell from 93.0% in 2020/21 to 88.6% in 2025/26, and one dose by age 5 from 95.9% to 93.4%. Coverage with two doses was below the 95% target in every year; the one exception, 2015/16, is the flagged value described in section 1.7. Since 2016/17 the gap between first and second dose has stayed between 7.0 and 9.7 points (8.1 in 2025/26), close to the England gap (8.3). A stable share of children who receive a first dose therefore do not receive the second.

![Sheffield and England MMR coverage and dose gap, 2010/11 to 2025/26](figures/study1_timeseries.png)

*Figure 1. Left: coverage at age 5 with one dose (blue) and two doses (red), Sheffield (solid) and England (dashed); the grey line is the 95% target and the high two-dose value in 2015/16 is the flagged value. Right: gap between first and second dose.*

### 2.2 Practices in 2024/25

Among the 74 practices, median coverage with two doses and the booster at age 5 was 87.0% (range 50.0% to 98.0%); 45 practices were below 90% and 34 below 85%. Median coverage with one dose by 18 months was 89.6% (range 64.0% to 100%), with 38 practices below 90%. The median stayed between 86.7% and 87.0% in the four years. The main sample of 66 practices holds 6,162 children, of whom 980 (15.9%) were not fully vaccinated.

### 2.3 Where coverage is lowest, and where deprivation, ethnicity and language are concentrated

The estimated coverage with two doses and the booster ranged from 64.7% to 96.8% across the 343 neighbourhoods (LSOAs). Only 22 of the 343 reached the 95% target, while 20 were below 70% and 74 were below 80%. The lowest values are in an inner north-east and east area of the city. Averaged over the MSOAs, the lowest estimates are in Crabtree & Fir Vale (66%), Firth Park (67%), Shirecliffe & Parkwood Springs (67%) and Burngreave & Grimesthorpe (68%), followed by Devonshire Quarter (72%) and Southey Green East (73%). The five practices with the lowest coverage among those with at least 30 children are Forge Health Group (59%, 198 children), Devonshire Green Medical Centre (60%, 70 children), Firth Park Surgery (64%, 138 children), Page Hall Medical Centre (66%, 126 children) and The Burngreave Surgery (68%, 123 children). An interactive version of these maps, with all neighbourhood and practice names, accompanies this report.

![Estimated MMR coverage at age 5 by neighbourhood, with GP practices](figures/map_cov.png)

*Figure 2. Estimated percentage of 5-year-olds with two MMR doses and the booster, by LSOA, 2024/25, in fixed classes in which 95%, the target for protection of the population, is the top class. GP practices are circles sized by the number of children (practices with fewer than 30 children are not drawn). The map shows the urban core.*

Income deprivation is highest in Darnall, Burngreave & Grimesthorpe, Tinsley & Carbrook, Firth Park, Arbourthorne and Crabtree & Fir Vale. The share of Black residents is highest in Burngreave & Grimesthorpe (22% of residents on average across its LSOAs), Firth Park (14%) and Shirecliffe & Parkwood Springs (12%). The share of households with no English-speaking adult is highest in Burngreave & Grimesthorpe (29%), Cathedral & Kelham (27%), Tinsley & Carbrook (24%), Devonshire Quarter (23%) and Darnall (23%). The areas of low coverage overlap with those of high deprivation, but they do not coincide exactly: coverage is also low in areas such as Devonshire Quarter that rank lower on income deprivation.

![Income deprivation score by neighbourhood](figures/map_inc.png)

*Figure 3. Income deprivation score (IMD 2025 income domain, multiplied by 100), by LSOA.*

![Black residents by neighbourhood](figures/map_black.png)

*Figure 4. Percentage of Black residents (Census 2021), by LSOA.*

![Households with no English-speaking adult by neighbourhood](figures/map_noeng.png)

*Figure 5. Percentage of households in which no adult has English as a main language (Census 2021), by LSOA.*

### 2.4 Association with deprivation and ethnic composition

Coverage with two doses and the booster fell steeply with income deprivation. Weighted by cohort size, it was 94.3% in the least income-deprived fifth of practices and 70.8% in the most deprived fifth. The slope index of inequality was 26.5 percentage points (95% CI 20.6 to 32.5). In Model A, each 0.1 increase in the income deprivation score was associated with 4.7 points lower coverage (coefficient -47.0, 95% CI -57.7 to -36.3), and the model explained 55% of the variation between practices. Coverage was also strongly related to the share of Black residents (Spearman -0.79), to the share of social renters (-0.76), to households without an English-speaking adult (-0.69) and to the share of Muslim residents (-0.62); it was positively related to the share of White British residents (+0.63). All of these correlations had p < 0.001. Practice net household income correlated at 0.67 with coverage and -0.91 with the deprivation score, explained only 32% of the variation alone, and added nothing once income deprivation was in the model (p = 0.53).

![Practice coverage against income deprivation, share of Black residents and share of non-White-British residents](figures/study2_scatter.png)

*Figure 6. Each point is a practice (66 practices with at least 30 children), sized by cohort; the line is the weighted fit.*

After adjustment for income deprivation, the share of Black residents (-1.75 points per percentage point, 95% CI -2.34 to -1.17), of Black African residents, of Arab residents and of households without an English-speaking adult remained strongly negative, and the model including the share of Black residents explained 71% of the variation. The share of Muslim residents had a smaller association (-0.26, 95% CI -0.43 to -0.08). Shares of Pakistani, Bangladeshi, Roma or Traveller and Jewish residents and the share of social renters were not significantly associated with coverage once income deprivation was in the model.

**Table 1. Association of catchment characteristics with coverage, adjusted for income deprivation (66 practices)**

{{TABLE1}}

The conclusions are the same when influential practices are removed, with two differences: the Pakistani share becomes weakly negative and significant (-0.31, 95% CI -0.57 to -0.05), and the Roma or Traveller share changes from -0.86 to -4.39 points per percentage point without becoming significant, so that estimate is unstable. Weighting by the number of children under five gave the same picture (income deprivation alone, 57% of the variation explained; share of Black residents -1.52, 95% CI -2.08 to -0.97; share of Muslim residents -0.22, 95% CI -0.38 to -0.07; share of Pakistani residents -0.22, 95% CI -0.49 to 0.05).

### 2.5 Risk of an incomplete schedule at age 5, 2024/25

Practices in the most income-deprived fifth had 5.12 times the risk of an incomplete schedule of those in the least deprived fifth (95% CI 3.82 to 6.85); the risk was 29.2% (95% CI 24.4% to 34.9%) against 5.7% (95% CI 4.5% to 7.2%), a difference of 23.5 percentage points (95% CI 18.1 to 28.8). For the highest against the lowest fifth of Black residents the risk was 30.9% against 8.5%, RR 3.62 (95% CI 2.67 to 4.89), difference 22.3 points (95% CI 17.3 to 27.4). For households without an English-speaking adult the RR was 2.87 (95% CI 2.11 to 3.89) and the difference 17.9 points (95% CI 11.1 to 24.8), and for the share of Muslim residents the RR was 2.99 (95% CI 2.32 to 3.85) and the difference 18.9 points (95% CI 13.3 to 24.6). The most income-deprived fifth of practices holds 21% of the children (1,306 of 6,162) and 39% of those not fully vaccinated (381 of 980). The risk rose by a factor of 1.42 for each step up in income deprivation (95% CI 1.31 to 1.54), 1.50 for the share of Black residents (1.38 to 1.62), 1.42 for households without English (1.30 to 1.56) and 1.38 for the share of Muslim residents (1.27 to 1.50); p < 0.001 for all four. The relation was not uniform for the ethnic and language variables: the second fifth had a risk no higher than the first (RR 0.82, 95% CI 0.59 to 1.13 for Black residents; 0.76, 95% CI 0.59 to 0.99 for households without English).

![Risk and relative risk of an incomplete schedule at age 5 by quintile of practice catchment, 2024/25](figures/risk_forest_age5_2024.png)

*Figure 7. Top: percentage of 5-year-olds without two MMR doses and the booster, by quintile, with 95% CI and the risk difference between quintiles 5 and 1. Bottom: relative risk against quintile 1 (log scale, 95% CI) and per quintile step with p for trend.*

### 2.6 Cohorts of other ages

Across twelve city cohorts (fifth birthdays between 2013/14 and 2024/25), 80,607 children were counted and 9,766 (12.1%) did not have two MMR doses by age 5. Replacing the flagged 2015/16 cohort raises this to 10,271 (12.7%). In the four cohorts of 2021/22 to 2024/25, 3,763 of 26,399 children (14.3%) were not fully vaccinated.

In the four cohorts pooled at practice level (67 practices), 2,662 of 22,928 children (11.6%) had not received one dose by 18 months, and 4,107 of 25,613 (16.0%) did not have two doses and the booster at age 5. Between the most and least income-deprived fifth of practices, the relative risk of missing the first dose by 18 months was 4.09 (95% CI 3.17 to 5.29; risk 20.6% against 5.0%; difference 15.6 points, 95% CI 12.1 to 19.1), and the relative risk of not having two doses and the booster at age 5 was 3.16 (95% CI 2.11 to 4.75; risk 26.3% against 8.3%; difference 18.0 points, 95% CI 12.6 to 23.4). For the share of Black residents the relative risks were 3.56 (95% CI 2.63 to 4.81) at 18 months and 3.92 (95% CI 3.19 to 4.82) at age 5, with differences of 15.4 points (95% CI 11.8 to 19.0) and 21.9 points (95% CI 17.9 to 25.8). The results for households without an English-speaking adult (RR 3.33, 95% CI 2.50 to 4.43; and 3.28, 95% CI 2.60 to 4.15) and for the share of Muslim residents (RR 3.35, 95% CI 2.57 to 4.36; and 3.30, 95% CI 2.68 to 4.06) were similar.

![Risk and relative risk of missing the first MMR dose by 18 months, four cohorts pooled, by quintile](figures/risk_forest_pooled_18m.png)

*Figure 8. One dose of MMR by 18 months, four cohorts pooled (2021/22 to 2024/25), 67 practices. Same layout as Figure 7.*

![Risk and relative risk of an incomplete schedule at age 5, four cohorts pooled, by quintile](figures/risk_forest_pooled_age5.png)

*Figure 9. Two MMR doses and the booster at age 5, four cohorts pooled, same practices as Figure 8.*

## 3. Discussion

### 3.1 Main finding

- Coverage in Sheffield follows deprivation closely. Practices serving the most income-deprived fifth of the city have about five times the risk of an incomplete schedule at age 5 of those serving the least deprived fifth, and a gap of about 23 percentage points in coverage.
- The gradient is already present at the first dose (RR 4.09 at 18 months, 95% CI 3.17 to 5.29), so the inequality does not begin with the second dose. The absolute difference is larger at age 5 (18.0 against 15.6 points), but the confidence intervals overlap, and the two outcomes are defined differently, so we cannot attribute the extra difference to the second dose.
- The loss between first and second dose is about 7 to 9 points in the city as a whole and has changed little since 2016/17, which makes completion of the schedule, and not only the first dose, a target for action.

### 3.2 Ethnicity and deprivation are intertwined

- Neighbourhoods with larger Black populations have lower coverage than income deprivation alone predicts (-1.75 points per percentage point after adjustment; 95% CI -2.34 to -1.17). This agrees with national studies that find the lowest coverage in children of Black Caribbean and Black African mothers.
- Pakistani and Bangladeshi shares were not significantly associated with coverage after adjustment for income, which agrees with national evidence that South Asian groups are close to White British children.
- These are associations between areas and not measurements of individual families. The ethnic mix of five-year-olds differs from that of all residents, and the variables are strongly correlated with one another, so no coefficient can be read as an independent effect.

### 3.3 Language and access

- Neighbourhoods with more households in which no adult speaks English as a main language have lower coverage even after adjustment for income (-0.75 points per percentage point; 95% CI -1.07 to -0.42).
- This is consistent with research on migrants and ethnic minority groups that points to access barriers, such as language, difficulty registering with a GP and few contacts with services, more than to hesitancy.
- It suggests that interpreting services, translated invitations and outreach through trusted community organisations deserve evaluation.

### 3.4 Religion and the gelatine question

- The share of Muslim residents was associated with lower coverage after adjustment (-0.26 points per percentage point; 95% CI -0.43 to -0.08), but the association is small, and the share of Muslim residents is very closely tied to the share of residents from minority ethnic groups, so these data cannot separate religion from ethnicity, language and deprivation.
- The share of Jewish residents was not significantly associated with coverage (95% CI of the coefficient -52.95 to 9.05), and the Jewish share is at most 1.1% of residents in any neighbourhood (above 1% in only one of 343), which makes the estimate imprecise.
- The hypothesis that concern about porcine gelatine lowers uptake cannot be tested with area data. UK guidance states that a gelatine-free MMR vaccine can be requested. Whether the new combined measles, mumps, rubella and varicella vaccine contains gelatine must be checked before any message is built on this point.

### 3.5 Implications for the policy brief

- Place-based targeting is supported by the data: the most income-deprived fifth of practices holds 21% of the children but 39% of those not fully vaccinated, so work concentrated there reaches a large share of the gap.
- Because groups overlap with deprivation, actions should be defined by place and by access barriers (language, registration, convenience), and not by ethnic or religious group, to avoid stigma.
- The evidence reviewed for this study supports home visits, health visitor contacts, practice recall and co-located walk-in clinics as options to test, and the stable second-dose loss argues for adding the second dose to recall systems.
- Evaluation should use the same outcomes and the same risk measures reported here, with the first-dose and second-dose steps measured separately.

### 3.6 Strengths and limitations

- **Strengths.** All data are open, every association comes with a confidence interval, results hold with different weights and after removing influential practices, and the practice-to-neighbourhood link uses where patients live and not where the practice is.
- **Ecological design.** Area-level associations do not show that the individual families of a group are those who miss doses.
- **Timing and weights.** Patient lists are from October 2026, outcomes from 2021/22 to 2024/25, and the Census from 2021. The list covers all ages, although an under-five weighting gave similar results.
- **Outcome definition.** The practice-level measure includes the pre-school booster, and cohorts counted at their fifth birthday ignore later catch-up.
- **Inference.** Confidence intervals do not account for clustering of nearby practices, 66 practices is a small number for robust standard errors, about 17 models were fitted without correction for multiple testing, and quintile cut-points were set from the same data.
- **Schedule change.** A change to the schedule in 2026, which must be confirmed, may break the comparability of the age-5 indicator for children born after the change.

### 3.7 Further work

- Linked individual-level records held by the city or the integrated care board would allow analysis by each child's ethnicity and address.
- A spatial model, with the practice-level results mapped to neighbourhoods, would take account of nearby areas.
- Coverage should be re-estimated once data under the new schedule are available.

## References and data sources

- Flatt et al. Inequalities in childhood vaccination in England, 2019 to 2023. BMJ, 2024.
- Zhang et al. Ethnic inequities in routine childhood vaccinations in England 2006 to 2021: an observational cohort study using electronic health records. EClinicalMedicine, 2023.
- Crawshaw et al. Determinants of undervaccination in migrants in Europe. Lancet Infectious Diseases, 2022.
- Jary et al. Measles outbreak in Birmingham, 2023 to 2024. Eurosurveillance, 2025.
- Bell et al. Measles in Romanian and Roma Romanian communities in three English cities. BMC Public Health, 2020.
- Jackson et al. Barriers and facilitators to vaccination in Gypsy, Roma and Traveller communities. BMC Public Health, 2017.
- UK Health Security Agency. Vaccines and porcine gelatine.
- von Elm et al. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement. 2007.
- Office for Health Improvement and Disparities. Fingertips public health data, MMR indicators for local authorities and GP practices.
- Office for National Statistics. Census 2021 tables on ethnic group, religion, household language, tenure and age, via Nomis; small area income estimates for MSOAs, year ending March 2023.
- Ministry of Housing, Communities and Local Government. English Indices of Deprivation 2025.
- NHS England. Patients registered at a GP practice, October 2026.
