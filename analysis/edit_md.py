import re
p = "report/Report_MMR_Sheffield.md"
s = open(p, encoding="utf-8").read()


def rep(a, b):
    global s
    assert a in s, "missing: " + a[:70]
    s = s.replace(a, b, 1)


def block(start, end, new):
    global s
    i = s.index(start)
    j = s.index(end, i)
    s = s[:i] + new + s[j:]


# 1.4 sources
rep("Characteristics of each LSOA came from five open sources.", "Characteristics of each LSOA came from two open sources.")
rep("- Ethnic group, religion, household language and tenure: Census 2021 tables for ethnic group, religion, household language and tenure, expressed as percentages of residents or households. Black residents are the sum of all Black, Black British, Black Welsh, Caribbean or African groups. Roma and Gypsy or Irish Traveller residents are combined. The language variable is the percentage of households in which no adult has English as a main language.\n- Household income: the Office for National Statistics model-based estimate of net annual household income for the year ending March 2023, available for MSOAs.\n",
    "- Ethnic group, religion and household language: Census 2021 tables, expressed as percentages of residents or households. Black residents are the sum of all Black, Black British, Black Welsh, Caribbean or African groups. White British residents are those in the group White: English, Welsh, Scottish, Northern Irish or British. Roma and Gypsy or Irish Traveller residents are combined. The language variable is the percentage of households in which no adult has English as a main language.\n")
rep("Household income, available at MSOA level, was assigned to each LSOA through the MSOA name, and all 70 Sheffield MSOAs were matched.\n\n", "")

# 1.6 association block
block("**Association with practice characteristics.**", "**Children of other ages.**", r"""**Association with practice characteristics.** Practices are indexed by p. D<sub>p</sub> is the number of children not fully vaccinated and n<sub>p</sub> the number of children in the practice cohort. Practices were divided into five equal groups (fifths) of each catchment characteristic, from the lowest (1) to the highest (5) value. A Poisson model for D<sub>p</sub>, with the log of n<sub>p</sub> as offset and heteroskedasticity-robust (HC1) standard errors, gives the relative risk (RR) of not being fully vaccinated for practices in the highest fifth compared with the lowest fifth. Each characteristic was entered in its own model together with the catchment income deprivation score I<sub>p</sub>, so every RR for a characteristic is adjusted for income deprivation:

$$
\log E\left[D_p\right]=\log n_p+\gamma_0+\gamma_1 I_p+\sum_{k=2}^{5}\delta_k\,\mathbb{1}\left(Q_p=k\right),\qquad \mathrm{RR}=e^{\delta_5}
$$

For income deprivation itself the model contains only its fifths, and its RR is not adjusted. Results are reported as RR with 95% confidence intervals, for the 2024/25 cohort of 5-year-olds and for the four cohorts of 2021/22 to 2024/25 pooled, at 18 months and at 5 years. No correction was made for multiple comparisons.

""")

# 1.7
rep("- **Implausible value in the city series.** The 2015/16 cohort shows two-dose coverage of 95.2% and a dose gap of 0.7 points. In the other years the gap averages 7.5 points (standard deviation 1.1), so this value lies 6.0 standard deviations from the mean, and England shows no similar change. It was kept in the figure, flagged as probably an error in the data or its definition, and not interpreted. City totals of unvaccinated children are given as published and again with this cohort replaced by the average rate of the years on either side.\n- **Influential practices.** Cook's distance was computed for each weighted model, and practices above the threshold 4/n (3 to 8 practices per model) were excluded in a sensitivity analysis. Results with and without these practices are reported side by side.\n",
    "- **2015/16 city value.** The 2015/16 cohort shows two-dose coverage of 95.2% and a dose gap of 0.7 points, far from the other years (gap averaging 7.5 points, standard deviation 1.1). This is a real value that followed a vaccination campaign launched in 2013, so it was kept and not treated as an outlier.\n")
rep("pandas, SciPy and statsmodels", "pandas and statsmodels")

# 2.1
rep("Coverage with two doses was below the 95% target in every year; the one exception, 2015/16, is the flagged value described in section 1.7.", "Coverage with two doses was below the 95% target in every year except 2015/16 (95.2%), which followed the vaccination campaign launched in 2013 (section 1.7).")
rep("the high two-dose value in 2015/16 is the flagged value.", "the high two-dose value in 2015/16 followed a vaccination campaign launched in 2013.")

# 2.4 and 2.5 -> new 2.4
block("### 2.4 Association with deprivation and ethnic composition", "### 2.6 Cohorts of other ages", r"""### 2.4 Association with deprivation and ethnic composition

Coverage fell steeply with income deprivation. Weighted by cohort size, coverage with two doses and the booster was 94.3% in the least income-deprived fifth of practices and 70.8% in the most deprived fifth. Children in practices of the most deprived fifth had 5.12 times the risk of an incomplete schedule at age 5 (95% CI 3.82 to 6.85); these practices hold 21% of the children (1,306 of 6,162) and 39% of those not fully vaccinated (381 of 980).

Figure 6 shows the RR for each characteristic, comparing the highest with the lowest fifth of practices and adjusting for income deprivation. In 2024/25, higher shares of Black residents (RR 2.69, 95% CI 1.71 to 4.23), Black African residents (2.66, 1.75 to 4.04), Arab residents (1.83, 1.23 to 2.74), Roma or Gypsy/Traveller residents (1.85, 1.21 to 2.81), Pakistani residents (1.46, 1.05 to 2.02) and of households without an English-speaking adult (1.93, 1.28 to 2.92) were associated with a higher risk of an incomplete schedule, and a higher share of White British residents with a lower risk (0.55, 0.36 to 0.85). The intervals for Bangladeshi (1.13, 0.84 to 1.53), Muslim (1.57, 0.98 to 2.51) and Jewish residents (1.48, 0.83 to 2.65) included 1.

With the four cohorts pooled, every characteristic except White British was associated with a higher risk, both for missing the first dose by 18 months and for an incomplete schedule at age 5. For example, the RR for Black residents was 2.67 (95% CI 1.73 to 4.13) at 18 months and 4.29 (3.03 to 6.08) at age 5, for Muslim residents 2.13 (1.51 to 3.01) and 2.33 (1.73 to 3.13), and for households without an English-speaking adult 2.43 (1.70 to 3.46) and 2.86 (2.02 to 4.05). The RR for White British residents was 0.43 (0.30 to 0.62) and 0.37 (0.26 to 0.53). For income deprivation, which is not adjusted, the RR was 4.09 (3.17 to 5.29) at 18 months and 3.16 (2.11 to 4.75) at age 5.

![Relative risk of not being fully vaccinated, highest versus lowest fifth of practices, adjusted for income deprivation](figures/adjusted_rr.png)

*Figure 6. Relative risk (95% CI) of not being fully vaccinated for practices in the highest compared with the lowest fifth of each characteristic, adjusted for catchment income deprivation. The first row, income deprivation, is not adjusted. Red: risk higher and interval above 1; green: risk lower and interval below 1; grey: interval includes 1.*

""")

# 2.6 -> 2.5
rep("### 2.6 Cohorts of other ages", "### 2.5 Cohorts of other ages")
rep(" Replacing the flagged 2015/16 cohort raises this to 10,271 (12.7%).", "")
block("In the four cohorts pooled at practice level (67 practices)", "## 3. Discussion", "In the four cohorts pooled at practice level (67 practices), 2,662 of 22,928 children (11.6%) had not received one dose by 18 months, and 4,107 of 25,613 (16.0%) did not have two doses and the booster at age 5.\n\n")

# 3.1
rep("- The gradient is already present at the first dose (RR 4.09 at 18 months, 95% CI 3.17 to 5.29), so the inequality does not begin with the second dose. The absolute difference is larger at age 5 (18.0 against 15.6 points), but the confidence intervals overlap, and the two outcomes are defined differently, so we cannot attribute the extra difference to the second dose.",
    "- The gradient is already present at the first dose (RR 4.09 at 18 months, 95% CI 3.17 to 5.29, against 3.16 at 5 years, 95% CI 2.11 to 4.75), so the inequality does not begin with the second dose. The two outcomes are defined differently and the intervals overlap, so the data cannot show whether the second dose adds to the gradient.")

# 3.2
rep("- Neighbourhoods with larger Black populations have lower coverage than income deprivation alone predicts (-1.75 points per percentage point after adjustment; 95% CI -2.34 to -1.17). This agrees with national studies that find the lowest coverage in children of Black Caribbean and Black African mothers.\n- Pakistani and Bangladeshi shares were not significantly associated with coverage after adjustment for income, which agrees with national evidence that South Asian groups are close to White British children.\n- These are associations between areas and not measurements of individual families. The ethnic mix of five-year-olds differs from that of all residents, and the variables are strongly correlated with one another, so no coefficient can be read as an independent effect.",
    "- Areas with larger Black populations have a higher risk of an incomplete schedule than income deprivation alone explains (adjusted RR 2.69, 95% CI 1.71 to 4.23 in 2024/25). This agrees with national studies that find the lowest coverage in children of Black Caribbean and Black African mothers.\n- Areas with a higher share of White British residents have a lower risk at the same level of income deprivation (RR 0.55, 95% CI 0.36 to 0.85), which mirrors the higher risk in areas with larger minority ethnic populations.\n- Areas with larger Pakistani populations also had a higher risk (RR 1.46, 95% CI 1.05 to 2.02 in 2024/25; 1.92, 1.41 to 2.60 for four cohorts pooled), and Bangladeshi areas only in the pooled cohorts (1.54, 1.19 to 1.99). The size is smaller than for Black residents. National evidence found coverage of South Asian groups close to that of White British children, so this local area-level result needs checking with individual data.\n- These are associations between areas and not measurements of individual families. The ethnic mix of five-year-olds differs from that of all residents, and the variables are strongly correlated with one another, so no RR can be read as an independent effect.")

# 3.3
rep("even after adjustment for income (-0.75 points per percentage point; 95% CI -1.07 to -0.42).", "even after adjustment for income (RR 1.93, 95% CI 1.28 to 2.92 in 2024/25; 2.86, 2.02 to 4.05 for four cohorts pooled).")

# 3.4
rep("- The share of Muslim residents was associated with lower coverage after adjustment (-0.26 points per percentage point; 95% CI -0.43 to -0.08), but the association is small, and the share of Muslim residents is very closely tied to the share of residents from minority ethnic groups, so these data cannot separate religion from ethnicity, language and deprivation.\n- The share of Jewish residents was not significantly associated with coverage (95% CI of the coefficient -52.95 to 9.05), and the Jewish share is at most 1.1% of residents in any neighbourhood (above 1% in only one of 343), which makes the estimate imprecise.",
    "- Areas with a larger share of Muslim residents had a higher adjusted risk in the pooled cohorts (RR 2.33, 95% CI 1.73 to 3.13), but the interval in 2024/25 included 1 (1.57, 0.98 to 2.51). The share of Muslim residents is very closely tied to the share of residents from minority ethnic groups, so these data cannot separate religion from ethnicity, language and deprivation.\n- The share of Jewish residents was not significantly associated with risk in 2024/25 (RR 1.48, 95% CI 0.83 to 2.65), although it was in the pooled cohorts (2.11, 1.35 to 3.31). The Jewish share is at most 1.1% of residents in any neighbourhood (above 1% in only one of 343), which makes the estimate imprecise.")

# 3.6
rep("every association comes with a confidence interval, results hold with different weights and after removing influential practices, and the practice-to-neighbourhood", "every association comes with a confidence interval, and the practice-to-neighbourhood")
rep("The list covers all ages, although an under-five weighting gave similar results.", "The list covers all ages.")
rep("about 17 models were fitted without correction for multiple testing", "33 models were fitted without correction for multiple testing")

# references
rep("Census 2021 tables on ethnic group, religion, household language, tenure and age, via Nomis; small area income estimates for MSOAs, year ending March 2023.", "Census 2021 tables on ethnic group, religion and household language, via Nomis.")

open(p, "w", encoding="utf-8").write(s)
print("ok", len(s))
