# S3 and S4: data summary

Focus: Sheffield postcode districts S3 and S4. Data for 2024/25 unless stated, the same data used in the report. Script: `analysis/19_s3s4.py`. Tables: `results/s3s4_*.csv` and `results/s3s4_numbers.json`.

Coverage = two MMR doses plus the pre-school booster at age 5. Sheffield coverage here is the sum of all 74 practices (83.8%).

## 1. General analysis

### 1.1 Time series: Sheffield and England, 2010/11 to 2025/26

![Sheffield and England MMR coverage and dose gap](report/figures/study1_timeseries.png)

*Figure 1. MMR coverage at age 5 (left) and gap between first and second dose (right).*

- MMR1 at age 5 in Sheffield peaked at 96.7% in 2017/18 and has been below the 95% target since 2021/22 (93.4% in 2025/26).
- MMR2 at age 5 fell from 88.8% in 2020/21 to 85.3% in 2025/26 (England 83.8%).
- The gap between first and second dose is 7 to 9 points, with little change since 2016/17.
- The 2015/16 point (MMR2 95.2%, gap 0.7) is real, after a 2013 catch-up campaign, and was kept.
- The city series hides the local picture: S3 and S4 are far below it (section 1.2).

### 1.2 S3 and S4 versus the Sheffield average

| | S3 | S4 | S3+S4 | Sheffield |
|---|---|---|---|---|
| Children (age 5) | 436 | 205 | 641 | |
| Coverage at age 5 | 62.2% | 68.3% | 64.1% | 83.8% |
| One dose by 18 months | 69.6% | 71.0% | | |

- S3+S4 hold 10.1% of the city's children but 22.4% of those not fully vaccinated.
- S3 has the lowest coverage of any district. S4 is second among districts with more than one practice.

![Coverage by district](report/figures/s3s4_districts.png)

*Figure 2. Coverage by postcode district; S3 and S4 in red.*

### 1.3 Population profile (weighted by LSOA population; Census 2021 and IMD 2025)

| | S3 | S4 | Sheffield |
|---|---|---|---|
| Income deprivation (mean score) | 0.27 | 0.66 | 0.28 |
| % White British | 37.4 | 19.8 | 74.5 |
| % Pakistani | 6.7 | 25.7 | 5.0 |
| % Black | 12.6 | 17.0 | 4.6 |
| % Roma/Traveller | 0.7 | 6.6 | 0.5 |
| % Other White | 8.3 | 5.3 | 3.6 |
| % Arab | 7.5 | 8.5 | 1.6 |
| % households with no English-speaking adult | 24.5 | 27.2 | 6.8 |
| % social rent | 28.1 | 31.4 | 22.3 |
| % crowded households (5+ people) | 9.1 | 22.9 | 7.5 |
| % households with dependent children | 17.5 | 43.1 | 27.4 |

![Ethnic composition](report/figures/s3s4_ethnic_mix.png)

*Figure 3. Ethnic composition (Census 2021).*

- S4 is deprived (0.66) and diverse: Pakistani and Roma/Traveller residents are a large share.
- S3's mean deprivation is close to the Sheffield mean (0.28), but it mixes student areas (around Devonshire Green and the university) with deprived areas (Burngreave, Pitsmoor). The mean hides the gap.
- S3 is more mixed (Black, Arab, Other White) with no single dominant community.

## 2. Risk models (all Sheffield practices)

These models use all Sheffield practices (66 in the 2024/25 cohort), not only S3 and S4. They give the city-wide pattern that S3 and S4 sit inside. Practices are grouped into fifths (quintiles) of the characteristics of the neighbourhoods their patients live in. Risk = share of children not fully vaccinated.

### 2.1 Income deprivation, 2024/25 cohort

![Risk by income deprivation quintile, two doses + booster at age 5, 2024/25](report/figures/s3s4_income_age5_2024.png)

*Figure 4. Not fully vaccinated at age 5, by income deprivation quintile of practice catchment (left: risk; right: relative risk versus the least deprived fifth).*

- Income deprivation: 29.2% not fully vaccinated in the most deprived fifth versus 5.7% in the least deprived. RR 5.12 (95% CI 3.82 to 6.85), risk difference 23.5 points.
- The most deprived fifth of practices holds 21% of the children but 39% of those not fully vaccinated.
- Each step up a fifth multiplies the risk by 1.42 (1.31 to 1.54).
- Risk rises at every step: the more deprived the catchment, the lower the coverage (dose-response).

### 2.2 Income deprivation, first dose and four cohorts pooled

![Risk by income deprivation quintile, one dose by 18 months, four cohorts pooled](report/figures/s3s4_income_pooled_18m.png)

*Figure 5. Not having one dose by 18 months, by income deprivation quintile, four cohorts pooled (2021/22 to 2024/25).*

![Risk by income deprivation quintile, two doses + booster at age 5, four cohorts pooled](report/figures/s3s4_income_pooled_age5.png)

*Figure 6. Not fully vaccinated at age 5, by income deprivation quintile, four cohorts pooled.*

- One dose by 18 months: 20.6% versus 5.0%, RR 4.09 (3.17 to 5.29). The gradient is already present at the first dose, so inequality does not start with the second dose.
- Two doses plus booster at age 5, pooled: 26.3% versus 8.3%, RR 3.16 (2.11 to 4.75).

### 2.3 Ethnic composition and language, adjusted for income deprivation

![Adjusted relative risk](report/figures/adjusted_rr.png)

*Figure 7. Relative risk (95% CI), highest versus lowest fifth, adjusted for income deprivation (first row not adjusted).*

| Characteristic (adjusted RR, 95% CI) | Age 5, 2024/25 | 18 months, pooled | Age 5, pooled |
|---|---|---|---|
| Income deprivation (not adjusted) | 5.12 (3.82 to 6.85) | 4.09 (3.17 to 5.29) | 3.16 (2.11 to 4.75) |
| White British residents | 0.55 (0.36 to 0.85) | 0.43 (0.30 to 0.62) | 0.37 (0.26 to 0.53) |
| Black residents | 2.69 (1.71 to 4.23) | 2.67 (1.73 to 4.13) | 4.29 (3.03 to 6.08) |
| Arab residents | 1.83 (1.23 to 2.74) | 2.11 (1.47 to 3.02) | 2.51 (1.78 to 3.54) |
| Pakistani residents | 1.46 (1.05 to 2.02) | 1.73 (1.24 to 2.41) | 1.92 (1.41 to 2.60) |
| Bangladeshi residents | 1.13 (0.84 to 1.53) | 1.51 (1.16 to 1.97) | 1.54 (1.19 to 1.99) |
| Roma or Gypsy/Traveller residents | 1.85 (1.21 to 2.81) | 2.32 (1.60 to 3.37) | 2.91 (1.99 to 4.27) |
| Households with no English-speaking adult | 1.93 (1.28 to 2.92) | 2.43 (1.70 to 3.46) | 2.86 (2.02 to 4.05) |

- Deprivation is the main finding. After adjustment, areas with more Black residents, Arab residents, Roma/Traveller residents and households with no English-speaking adult still have higher risk, and areas with more White British residents have lower risk.
- These are area-level associations, not measurements of individual families, and the variables are correlated with each other, so no RR is an independent effect. This is why the gap has to be read community by community inside S3 and S4 (section 3).

## 3. Specific analysis: S3 and S4

### 3.1 Practices

![S3 and S4 practices](report/figures/s3s4_practices.png)

*Figure 8. One dose by 18 months (blue) and full schedule at age 5 (red).*

| Practice | District | n | 18 months | Age 5 | Gap to Sheffield (pp) |
|---|---|---|---|---|---|
| Forge Health Group | S3 | 198 | 64.6 | 59.1 | -24.7 |
| Devonshire Green | S3 | 70 | 70.1 | 60.0 | -23.8 |
| Page Hall | S4 | 126 | 64.0 | 65.9 | -17.9 |
| Burngreave Surgery | S3 | 123 | 72.7 | 67.5 | -16.3 |
| Upwell Street | S4 | 79 | 82.7 | 72.2 | -11.6 |
| Sheffield Medical Centre | S3 | 23 | 75.0 | 78.3 | -5.5 |
| University Health Service | S3 | 22 | 86.7 | 50.0 | -33.8 |

- Dose gap (18 months minus age 5): 5 to 10 points at Forge, Burngreave, Devonshire Green and Upwell Street. Page Hall has almost no dose gap because it already starts from a low first dose (64%).
- Sheffield Medical Centre and University Health Service have 22 and 23 children, so their percentages move a lot with a few children.

### 3.2 Neighbourhoods (LSOA) inside S3 and S4

![S3 and S4 maps](report/figures/s3s4_maps.png)

*Figure 9. Estimated coverage, % minority ethnic and income deprivation for the 16 LSOAs (black outline = district boundaries).*

![Coverage against ethnicity and deprivation](report/figures/s3s4_lsoa_scatter.png)

*Figure 10. Estimated coverage by LSOA against % minority ethnic (left) and income deprivation (right). Dashed line = Sheffield.*

- Inside S3/S4, estimated coverage runs from about 65% to 80%, and every neighbourhood is below the Sheffield average.
- Correlation with coverage (16 LSOAs): income deprivation -0.80; % households with 5+ people -0.80; % households with dependent children -0.78; % minority ethnic -0.68; % households with no English-speaking adult -0.17.
- Deprivation and household crowding explain more than ethnic group. Neighbourhoods with a similar minority share (about 60 to 75%) have very different coverage (65% to 78%), so the gap varies by community and place, not by ethnicity itself.

## 4. Limits of this reading

- LSOA coverage is an estimate: the mean of the practices where residents are registered, weighted by patients (practices with at least 30 children only). It is not coverage measured in children.
- There is no vaccination data by the child's ethnic group. What we show is the ethnic composition of the area (Census 2021).
- Only 16 LSOAs and 5 practices with at least 30 children. The correlations are descriptive and have no confidence interval.
- Patient lists are from October 2026, vaccination from 2024/25, Census from 2021.

## 5. Data sources

**MMR data: OHID Fingertips**
- City and England time series (30309, 30310, 30311): https://fingertips.phe.org.uk/api/all_data/csv/by_indicator_id?indicator_ids=30311&child_area_type_id=502&parent_area_type_id=15
- Practice-level, one dose by 18 months (93925): https://fingertips.phe.org.uk/api/all_data/csv/by_indicator_id?indicator_ids=93925&child_area_type_id=7&parent_area_type_id=66
- Practice-level, two doses + booster at age 5 (93926): https://fingertips.phe.org.uk/api/all_data/csv/by_indicator_id?indicator_ids=93926&child_area_type_id=7&parent_area_type_id=66

**Geography data**
- LSOA boundaries, December 2021 (ONS Open Geography Portal): https://services-eu1.arcgis.com/LofPdYS1FbUP0Hf1/arcgis/rest/services/Lower_layer_Super_Output_Areas_December_2021_Boundaries_EW_BGC_V5__7203918579177758597/FeatureServer/0
- Postcode district polygons: https://github.com/missinglink/uk-postcode-polygons
- Practice locations (NHS Spine ODS): https://directory.spineservices.nhs.uk/ORD/2-0-0/organisations/{ODS code}
- Postcode coordinates (postcodes.io): https://api.postcodes.io/postcodes
- GP registrations by LSOA, October 2026 (NHS Digital): https://files.digital.nhs.uk/BA/5E0F32/gp-reg-pat-prac-lsoa-male-female-Oct-26.zip

**Demography and socioeconomic data**
- Census 2021 via NOMIS (`https://www.nomisweb.co.uk/api/v01/dataset/<id>.data.csv?geography=<LSOA codes>&measures=20100`): ethnic group NM_2041_1, religion NM_2049_1, language NM_2044_1, tenure NM_2072_1, household size NM_2037_1, household composition NM_2023_1, age NM_2020_1
- English Indices of Deprivation 2025, IMD scores: https://assets.publishing.service.gov.uk/media/691ded56d140bbbaa59a2a7d/File_7_IoD2025_All_Ranks_Scores_Deciles_Population_Denominators.csv
- English Indices of Deprivation 2025, IDACI and IDAOPI: https://assets.publishing.service.gov.uk/media/691ded0a21ef5aaa6543efe9/File_3_IoD2025_Supplementary_Indices_IDACI_and_IDAOPI.xlsx
- ONS small-area net income estimates, FYE 2023: https://www.ons.gov.uk/file?uri=/employmentandlabourmarket/peopleinwork/earningsandworkinghours/datasets/smallareaincomeestimatesformiddlelayersuperoutputareasenglandandwales/financialyearending2023/datasetfinal.xlsx
