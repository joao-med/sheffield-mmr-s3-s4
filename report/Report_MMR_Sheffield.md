# Who is least vaccinated? Sociodemographic and ethnic patterns in MMR coverage in Sheffield

*A descriptive ecological study of GP practices and neighbourhoods. SMP466 Critical Reflections in Global Health, Part 2. 13 November 2026.*

## 1. Methodology

### 1.1 Aim and design

The aim was to identify which sociodemographic and ethnic groups live in the areas of Sheffield with the lowest measles, mumps and rubella (MMR) vaccine coverage, to measure how large the gaps are, and to describe how coverage and the gap between the first and second dose have changed over time. The study has two parts that use the same open data. The first is a descriptive time series of coverage for Sheffield as a whole. The second is a cross-sectional ecological study in which the unit of analysis is the GP practice. The study uses only published, aggregated data.

### 1.2 Setting and population

The setting is the city of Sheffield: 74 GP practices (the Sheffield place of South Yorkshire Integrated Care Board, code 03N), 343 lower-layer super output areas (LSOAs, 2021 boundaries) and 70 middle-layer super output areas (MSOAs). The population is children who reached their fifth birthday in the financial years studied. The time series covers 2010/11 to 2025/26. The practice-level analysis covers 2021/22 to 2024/25, the only years published at practice level, with 2024/25 as the main cross-section.

### 1.3 Outcomes

At local authority level the outcomes are the percentage of children with one dose of MMR by age 2, one dose by age 5, and two doses by age 5. The dose gap is one dose at age 5 minus two doses at age 5, in percentage points.

At practice level there are two outcomes. The first is the percentage of children with at least one MMR dose between 1 and 1.5 years. The second is the percentage of children aged 5 who received at least two MMR doses and the pre-school booster against diphtheria, tetanus, pertussis and polio (there is no granular data of MMR uptake for 5-years-old alone). A child who does not meet an outcome is counted as not fully vaccinated for that outcome. This includes children who started the schedule and did not finish it. All indicators come from the Office for Health Improvement and Disparities Fingertips service.

### 1.4 Area characteristics

Characteristics of each LSOA came from two open sources.

- Income deprivation: the income domain score of the English Indices of Deprivation 2025, a rate between 0 and 1 that is higher where more residents are income deprived. Maps show the score multiplied by 100.
- Ethnic group, religion and household language: Census 2021 tables, expressed as percentages of residents or households. Black residents are the sum of all Black, Black British, Black Welsh, Caribbean or African groups. White British residents are those in the group White: English, Welsh, Scottish, Northern Irish or British. Roma and Gypsy or Irish Traveller residents are combined. The language variable is the percentage of households in which no adult has English as a main language.

### 1.5 Linking practices to neighbourhoods

Coverage belongs to the practice and not to a place, so each practice was described by the characteristics of the neighbourhoods where its registered patients live. The NHS Digital file of patients registered at each practice by LSOA (October 2026) gives the number of patients w<sub>pl</sub> of practice p living in LSOA l. The exposure of practice p is the weighted mean of the LSOA value x<sub>l</sub>:

$$
X_p=\frac{\sum_{l} w_{pl}\,x_l}{\sum_{l} w_{pl}}
$$

For mapping, the same patient lists were used in the other direction. The coverage estimate for an LSOA is the average coverage of the practices with which its residents are registered, weighted by the number of residents registered at each (practices with at least 30 children only). It is a smoothed estimate that reflects the services used by the people of a neighbourhood and not a measured coverage for that neighbourhood. Neighbourhood names are the House of Commons Library names for MSOAs.

### 1.6 Statistical analysis

**Time series.** Levels, year-to-year changes and the dose gap are described for Sheffield and for England.

**Association with practice characteristics.** Practices are indexed by p. D<sub>p</sub> is the number of children not fully vaccinated and n<sub>p</sub> the number of children in the practice cohort. Practices were divided into five equal groups (fifths) of each catchment characteristic, from the lowest (1) to the highest (5) value. A Poisson model for D<sub>p</sub>, with the log of n<sub>p</sub> as offset and heteroskedasticity-robust (HC1) standard errors, gives the relative risk (RR) of not being fully vaccinated for practices in the highest fifth compared with the lowest fifth. Each characteristic was entered in its own model together with the catchment income deprivation score I<sub>p</sub>, so every RR for a characteristic is adjusted for income deprivation:

$$
\log E\left[D_p\right]=\log n_p+\gamma_0+\gamma_1 I_p+\sum_{k=2}^{5}\delta_k\,\mathbb{1}\left(Q_p=k\right),\qquad \mathrm{RR}=e^{\delta_5}
$$

For income deprivation itself the model contains only its fifths, and its RR is not adjusted. Results are reported as RR with 95% confidence intervals, for the 2024/25 cohort of 5-year-olds and for the four cohorts of 2021/22 to 2024/25 pooled, at 18 months and at 5 years. No correction was made for multiple comparisons.

**Children of other ages.** Published coverage exists only for children at ages 2 and 5. To describe children of other ages, each cohort was taken at its own fifth birthday and the cohorts were added together. Twelve local authority cohorts (the 2013/14 to 2024/25 fifth birthdays, now aged about 5 to 16) give a city total. At practice level the four cohorts of 2021/22 to 2024/25 were pooled and the risk measures were repeated. Children who caught up after the age at which they were counted remain counted as not fully vaccinated, so older cohorts overstate current gaps.

### 1.7 Outliers and missing data

- **Small practices.** Percentages for practices with few children are unstable. Practices with fewer than 30 children in the 2024/25 cohort were excluded from the cross-sectional analysis: 8 of 74 practices, holding 174 of 6,336 children (2.7%). The pooled analyses required at least 120 children across the four cohorts and data in all four years, which kept 67 practices.
- **2015/16 city value.** The 2015/16 cohort shows two-dose coverage of 95.2% and a dose gap of 0.7 points, far from the other years (gap averaging 7.5 points, standard deviation 1.1). This is a real value that followed a vaccination campaign launched in 2013, so it was kept and not treated as an outlier.
- **Missing data.** No values were imputed. One of the eight small practices also had no exposure data and was excluded with them. The Census and deprivation values were complete for all 343 LSOAs. Patients recorded as closed or living outside Sheffield LSOAs were left out of the weights; the median practice had 99.1% of its list in Sheffield LSOAs (minimum 74.4%). Census counts of zero were kept as published.

### 1.8 Software

Analyses used Python 3.13 with pandas and statsmodels, and maps and figures were drawn with geopandas and matplotlib. All inputs are open data.

## 2. Results

### 2.1 Trend in coverage in Sheffield

Two-dose MMR coverage at age 5 in Sheffield was 88.8% in 2020/21 and has been between 85.2% and 86.2% in each of the five years since (85.3% in 2025/26). It is 1.5 points above the England figure of 83.8%. One dose by age 2 fell from 93.0% in 2020/21 to 88.6% in 2025/26, and one dose by age 5 from 95.9% to 93.4%. Coverage with two doses was below the 95% target in every year except 2015/16 (95.2%), which followed the vaccination campaign launched in 2013 (section 1.7). Since 2016/17 the gap between first and second dose has stayed between 7.0 and 9.7 points (8.1 in 2025/26), close to the England gap (8.3). A stable share of children who receive a first dose therefore do not receive the second.

![Sheffield and England MMR coverage and dose gap, 2010/11 to 2025/26](figures/study1_timeseries.png)

*Figure 1. Left: coverage at age 5 with one dose (blue) and two doses (red), Sheffield (solid) and England (dashed); the grey line is the 95% target and the high two-dose value in 2015/16 followed a vaccination campaign launched in 2013. Right: gap between first and second dose.*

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

Coverage fell steeply with income deprivation. Weighted by cohort size, coverage with two doses and the booster was 94.3% in the least income-deprived fifth of practices and 70.8% in the most deprived fifth. Children in practices of the most deprived fifth had 5.12 times the risk of an incomplete schedule at age 5 (95% CI 3.82 to 6.85); these practices hold 21% of the children (1,306 of 6,162) and 39% of those not fully vaccinated (381 of 980).

Figure 6 shows the RR for each characteristic, comparing the highest with the lowest fifth of practices and adjusting for income deprivation. In 2024/25, higher shares of Black residents (RR 2.69, 95% CI 1.71 to 4.23), Black African residents (2.66, 1.75 to 4.04), Arab residents (1.83, 1.23 to 2.74), Roma or Gypsy/Traveller residents (1.85, 1.21 to 2.81), Pakistani residents (1.46, 1.05 to 2.02) and of households without an English-speaking adult (1.93, 1.28 to 2.92) were associated with a higher risk of an incomplete schedule, and a higher share of White British residents with a lower risk (0.55, 0.36 to 0.85). The intervals for Bangladeshi (1.13, 0.84 to 1.53), Muslim (1.57, 0.98 to 2.51) and Jewish residents (1.48, 0.83 to 2.65) included 1.

With the four cohorts pooled, every characteristic except White British was associated with a higher risk, both for missing the first dose by 18 months and for an incomplete schedule at age 5. For example, the RR for Black residents was 2.67 (95% CI 1.73 to 4.13) at 18 months and 4.29 (3.03 to 6.08) at age 5, for Muslim residents 2.13 (1.51 to 3.01) and 2.33 (1.73 to 3.13), and for households without an English-speaking adult 2.43 (1.70 to 3.46) and 2.86 (2.02 to 4.05). The RR for White British residents was 0.43 (0.30 to 0.62) and 0.37 (0.26 to 0.53). For income deprivation, which is not adjusted, the RR was 4.09 (3.17 to 5.29) at 18 months and 3.16 (2.11 to 4.75) at age 5.

![Relative risk of not being fully vaccinated, highest versus lowest fifth of practices, adjusted for income deprivation](figures/adjusted_rr.png)

*Figure 6. Relative risk (95% CI) of not being fully vaccinated for practices in the highest compared with the lowest fifth of each characteristic, adjusted for catchment income deprivation. The first row, income deprivation, is not adjusted. Red: risk higher and interval above 1; green: risk lower and interval below 1; grey: interval includes 1.*

### 2.5 Cohorts of other ages

Across twelve city cohorts (fifth birthdays between 2013/14 and 2024/25), 80,607 children were counted and 9,766 (12.1%) did not have two MMR doses by age 5. In the four cohorts of 2021/22 to 2024/25, 3,763 of 26,399 children (14.3%) were not fully vaccinated.

In the four cohorts pooled at practice level (67 practices), 2,662 of 22,928 children (11.6%) had not received one dose by 18 months, and 4,107 of 25,613 (16.0%) did not have two doses and the booster at age 5.

## 3. Discussion

### 3.1 Main finding

- Coverage in Sheffield follows deprivation closely. Practices serving the most income-deprived fifth of the city have about five times the risk of an incomplete schedule at age 5 of those serving the least deprived fifth, and a gap of about 23 percentage points in coverage.
- The gradient is already present at the first dose (RR 4.09 at 18 months, 95% CI 3.17 to 5.29, against 3.16 at 5 years, 95% CI 2.11 to 4.75), so the inequality does not begin with the second dose. The two outcomes are defined differently and the intervals overlap, so the data cannot show whether the second dose adds to the gradient.
- The loss between first and second dose is about 7 to 9 points in the city as a whole and has changed little since 2016/17, which makes completion of the schedule, and not only the first dose, a target for action.

### 3.2 Ethnicity and deprivation are intertwined

- Areas with larger Black populations have a higher risk of an incomplete schedule than income deprivation alone explains (adjusted RR 2.69, 95% CI 1.71 to 4.23 in 2024/25). This agrees with national studies that find the lowest coverage in children of Black Caribbean and Black African mothers.
- Areas with a higher share of White British residents have a lower risk at the same level of income deprivation (RR 0.55, 95% CI 0.36 to 0.85), which mirrors the higher risk in areas with larger minority ethnic populations.
- Areas with larger Pakistani populations also had a higher risk (RR 1.46, 95% CI 1.05 to 2.02 in 2024/25; 1.92, 1.41 to 2.60 for four cohorts pooled), and Bangladeshi areas only in the pooled cohorts (1.54, 1.19 to 1.99). The size is smaller than for Black residents. National evidence found coverage of South Asian groups close to that of White British children, so this local area-level result needs checking with individual data.
- These are associations between areas and not measurements of individual families. The ethnic mix of five-year-olds differs from that of all residents, and the variables are strongly correlated with one another, so no RR can be read as an independent effect.

### 3.3 Language and access

- Neighbourhoods with more households in which no adult speaks English as a main language have lower coverage even after adjustment for income (RR 1.93, 95% CI 1.28 to 2.92 in 2024/25; 2.86, 2.02 to 4.05 for four cohorts pooled).
- This is consistent with research on migrants and ethnic minority groups that points to access barriers, such as language, difficulty registering with a GP and few contacts with services, more than to hesitancy.
- It suggests that interpreting services, translated invitations and outreach through trusted community organisations deserve evaluation.

### 3.4 Religion and the gelatine question

- Areas with a larger share of Muslim residents had a higher adjusted risk in the pooled cohorts (RR 2.33, 95% CI 1.73 to 3.13), but the interval in 2024/25 included 1 (1.57, 0.98 to 2.51). The share of Muslim residents is very closely tied to the share of residents from minority ethnic groups, so these data cannot separate religion from ethnicity, language and deprivation.
- The share of Jewish residents was not significantly associated with risk in 2024/25 (RR 1.48, 95% CI 0.83 to 2.65), although it was in the pooled cohorts (2.11, 1.35 to 3.31). The Jewish share is at most 1.1% of residents in any neighbourhood (above 1% in only one of 343), which makes the estimate imprecise.
- The hypothesis that concern about porcine gelatine lowers uptake cannot be tested with area data. UK guidance states that a gelatine-free MMR vaccine can be requested. Whether the new combined measles, mumps, rubella and varicella vaccine contains gelatine must be checked before any message is built on this point.

### 3.5 Implications for the policy brief

- Place-based targeting is supported by the data: the most income-deprived fifth of practices holds 21% of the children but 39% of those not fully vaccinated, so work concentrated there reaches a large share of the gap.
- Because groups overlap with deprivation, actions should be defined by place and by access barriers (language, registration, convenience), and not by ethnic or religious group, to avoid stigma.
- The evidence reviewed for this study supports home visits, health visitor contacts, practice recall and co-located walk-in clinics as options to test, and the stable second-dose loss argues for adding the second dose to recall systems.
- Evaluation should use the same outcomes and the same risk measures reported here, with the first-dose and second-dose steps measured separately.

### 3.6 Strengths and limitations

- **Strengths.** All data are open, every association comes with a confidence interval, and the practice-to-neighbourhood link uses where patients live and not where the practice is.
- **Ecological design.** Area-level associations do not show that the individual families of a group are those who miss doses.
- **Timing and weights.** Patient lists are from October 2026, outcomes from 2021/22 to 2024/25, and the Census from 2021. The list covers all ages.
- **Outcome definition.** The practice-level measure includes the pre-school booster, and cohorts counted at their fifth birthday ignore later catch-up.
- **Inference.** Confidence intervals do not account for clustering of nearby practices, 66 practices is a small number for robust standard errors, 33 models were fitted without correction for multiple testing, and quintile cut-points were set from the same data.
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
- Office for National Statistics. Census 2021 tables on ethnic group, religion and household language, via Nomis.
- Ministry of Housing, Communities and Local Government. English Indices of Deprivation 2025.
- NHS England. Patients registered at a GP practice, October 2026.
