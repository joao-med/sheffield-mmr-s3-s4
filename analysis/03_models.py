"""Risk models: quintile risks, pooled cohorts, forest tables, adjusted RR, numbers quoted in the report.

Usage:  python 03_models.py <project folder> [--only STEP ...]

Steps in this file (each one used to be a separate script; run in this order):
  risk                         Step 8 - Risk of an incomplete MMR schedule by quintile of catchment characteristic.
  allchildren                  Step 9 - Children of all school ages, not only the latest 5-year-old cohort.
  risk_forest                  Step 11 - Full risk tables and "forest" figures for three sets of cohorts.
  report_numbers               Step 12 - Collect the numbers quoted in the written report (Methods and data-quality notes).
  adjusted_rr                  Step 16 - Does each characteristic matter once income deprivation is taken into account?
"""
import argparse
import pathlib
import sys
import json
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm

matplotlib.use("Agg")  # draw figures to files, no window


def step_risk(project_folder, args):
    """Step 8 - Risk of an incomplete MMR schedule by quintile of catchment characteristic.

Question: among 5-year-olds (2024/25), how much more likely is a child to be
not fully vaccinated if their practice serves a high-deprivation (or
high-minority, ...) area compared with the lowest-fifth areas?

Method
  - Practices with at least 30 children (smaller percentages are unstable).
  - For each characteristic, split practices in five equal groups (quintiles).
  - "Not vaccinated" = children without 2 MMR doses + the pre-school booster.
  - RR (relative risk) = risk in quintile q / risk in quintile 1, estimated with
    a Poisson regression of the number of unvaccinated children, with the
    number of children as "offset" (so it models a rate), and robust
    standard errors ("HC1") that stay valid if the Poisson variance is wrong.
  - Risk difference (pp) = difference in risk in percentage points.
  - "excess" row = number of unvaccinated children that would not exist if every
    practice had the risk of quintile 1, and its share of all unvaccinated children.

Reads   results/study2_practice_table.csv (step 4), data/raw/fingertips_93926.csv
Writes  results/study2_risk_measures.csv"""
    raw_folder = project_folder / "data" / "raw"
    results_folder = project_folder / "results"
    practices = pd.read_csv(results_folder / "study2_practice_table.csv", index_col=0)
    fingertips = pd.read_csv(raw_folder / "fingertips_93926.csv")
    fingertips = fingertips[fingertips["Parent Code"].eq("E38000146") & fingertips["Time period"].eq("2024/25")]
    fingertips = fingertips.drop_duplicates("Area Code").set_index("Area Code")
    practices["vaccinated"] = fingertips["Count"]
    practices["children"] = fingertips["Denominator"]
    practices = practices[practices.children >= 30].dropna(subset=["vaccinated", "income_dep"])
    practices["unvaccinated"] = practices.children - practices.vaccinated
    total_unvaccinated = practices.unvaccinated.sum()
    total_children = practices.children.sum()
    print("practices", len(practices), "children", int(total_children), "unvaccinated", int(total_unvaccinated),
          "overall risk %", round(total_unvaccinated / total_children * 100, 1))
    characteristics = [("income_dep", "Income deprivation"), ("pct_black", "% Black"),
                       ("pct_minority", "% non-White-British"),
                       ("pct_hh_no_english_adult", "% households no English adult"), ("pct_muslim", "% Muslim")]
    rows = []
    for column, label in characteristics:
        data = practices.copy()
        data["quintile"] = pd.qcut(data[column], 5, labels=[1, 2, 3, 4, 5]).astype(int)

        # Poisson regression with quintile 2..5 dummies (quintile 1 is the reference group)
        design = sm.add_constant(pd.get_dummies(data.quintile, prefix="Q", drop_first=True).astype(float))
        model = sm.GLM(data.unvaccinated, design, family=sm.families.Poisson(),
                       offset=np.log(data.children)).fit(cov_type="HC1")

        by_quintile = data.groupby("quintile").agg(children=("children", "sum"), unvaccinated=("unvaccinated", "sum"))
        by_quintile["risk"] = by_quintile.unvaccinated / by_quintile.children * 100
        reference_risk = by_quintile.loc[1, "risk"]

        for quintile in range(1, 6):
            if quintile == 1:
                relative_risk, ci_low, ci_high = 1, np.nan, np.nan
            else:
                relative_risk = np.exp(model.params[f"Q_{quintile}"])
                ci_low, ci_high = np.exp(model.conf_int().loc[f"Q_{quintile}"])
            risk = by_quintile.loc[quintile, "risk"]
            rows.append((label, quintile, int(by_quintile.loc[quintile, "children"]), round(risk, 1),
                         round(risk - reference_risk, 1), round(relative_risk, 2), round(ci_low, 2), round(ci_high, 2)))

        excess = total_unvaccinated - total_children * reference_risk / 100
        rows.append((label, "excess", int(round(excess)), round(excess / total_unvaccinated * 100, 1),
                     np.nan, np.nan, np.nan, np.nan))
    table = pd.DataFrame(rows, columns=["exposure", "quintile", "children", "risk_unvaccinated_%",
                                        "risk_diff_pp", "RR_vs_Q1", "RR_lo", "RR_hi"])
    table.to_csv(results_folder / "study2_risk_measures.csv", index=False)
    print(table.to_string(index=False))
    units = {"income_dep": 0.1, "pct_black": 5, "pct_hh_no_english_adult": 5}
    for predictors, label in [(["income_dep"], "income only"),
                              (["income_dep", "pct_black"], "income + % Black"),
                              (["income_dep", "pct_hh_no_english_adult"], "income + % no-English households")]:
        model = sm.GLM(practices.unvaccinated, sm.add_constant(practices[predictors]),
                       family=sm.families.Poisson(), offset=np.log(practices.children)).fit(cov_type="HC1")
        print(label, {name: (round(np.exp(model.params[name] * units[name]), 2),
                             tuple(np.round(np.exp(model.conf_int().loc[name] * units[name]), 2)))
                      for name in predictors})


def step_allchildren(project_folder, args):
    """Step 9 - Children of all school ages, not only the latest 5-year-old cohort.

Each year's group of 5-year-olds is a "cohort". Stacking the cohorts that
reached age 5 in 2013/14-2024/25 describes children aged about 5-16 today.

Part A  Sheffield as a whole (Local Authority level): how many children in each
        cohort did not get the full 2-dose MMR schedule by age 5?
Part B  GP-practice level, four cohorts pooled (2021/22-2024/25), risk of being
        unvaccinated in the highest vs the lowest fifth (quintile) of each
        catchment characteristic. Same method as step 8 (Poisson regression with
        robust standard errors), but only quintiles 1 and 5 are reported.

Reads   data/raw/fingertips_30311 / 93925 / 93926.csv, results/study2_practice_table.csv
Writes  results/allchildren_la_cohorts.csv, results/allchildren_risk_measures.csv"""
    raw_folder = project_folder / "data" / "raw"
    results_folder = project_folder / "results"
    fingertips = pd.read_csv(raw_folder / "fingertips_30311.csv")
    overall_sheffield = fingertips[fingertips["Area Name"].eq("Sheffield") & fingertips["Category Type"].isna()]
    cohorts = overall_sheffield.drop_duplicates("Time period").set_index("Time period")[["Count", "Denominator"]]
    cohorts["incomplete"] = cohorts.Denominator - cohorts.Count            # children without both doses
    cohorts["risk_%"] = cohorts.incomplete / cohorts.Denominator * 100
    cohorts.round(1).to_csv(results_folder / "allchildren_la_cohorts.csv")
    print(cohorts.round(1).to_string())
    all_years = [f"{year}/{str(year + 1)[2:]}" for year in range(2013, 2025)]  # "2013/14" ... "2024/25"
    for label, years in [("cohorts reaching age 5 in 2013/14-2024/25 (aged about 5-16 now)", all_years),
                         ("2021/22-2024/25", ["2021/22", "2022/23", "2023/24", "2024/25"])]:
        selected = cohorts.loc[years]
        print(label, "children", int(selected.Denominator.sum()), "incomplete", int(selected.incomplete.sum()),
              "risk %", round(selected.incomplete.sum() / selected.Denominator.sum() * 100, 1))
    practice_table = pd.read_csv(results_folder / "study2_practice_table.csv", index_col=0)
    def pooled_counts(indicator_id):
        """Sum vaccinated children and cohort sizes over all years, per practice."""
        data = pd.read_csv(raw_folder / f"fingertips_{indicator_id}.csv")
        data = data[data["Parent Code"].eq("E38000146")].drop_duplicates(["Area Code", "Time period"])
        per_practice = data.groupby("Area Code").agg(
            vaccinated=("Count", "sum"), children=("Denominator", "sum"), years=("Time period", "nunique"))
        per_practice["unvaccinated"] = per_practice.children - per_practice.vaccinated
        return per_practice
    characteristics = [("income_dep", "Income deprivation"), ("pct_black", "% Black"),
                       ("pct_hh_no_english_adult", "% households no English adult"), ("pct_muslim", "% Muslim")]
    rows = []
    for indicator_id, outcome_label in [(93925, "MMR1 by 18 months, 4 cohorts"),
                                        (93926, "2 MMR + booster at 5y, 4 cohorts")]:
        practices = pooled_counts(indicator_id).join(practice_table[[column for column, _ in characteristics]])
        # keep practices with data in all 4 years and at least 120 children over those years
        practices = practices[(practices.children >= 120) & (practices.years == 4)].dropna()
        overall_risk = practices.unvaccinated.sum() / practices.children.sum()
        print(outcome_label, "practices", len(practices), "children", int(practices.children.sum()),
              "not vaccinated", int(practices.unvaccinated.sum()), "risk %", round(overall_risk * 100, 1))

        for column, characteristic_label in characteristics:
            data = practices.copy()
            data["quintile"] = pd.qcut(data[column], 5, labels=[1, 2, 3, 4, 5]).astype(int)
            design = sm.add_constant(pd.get_dummies(data.quintile, prefix="Q", drop_first=True).astype(float))
            model = sm.GLM(data.unvaccinated, design, family=sm.families.Poisson(),
                           offset=np.log(data.children)).fit(cov_type="HC1")
            by_quintile = data.groupby("quintile").agg(children=("children", "sum"), unvaccinated=("unvaccinated", "sum"))
            by_quintile["risk"] = by_quintile.unvaccinated / by_quintile.children * 100
            reference_risk = by_quintile.loc[1, "risk"]

            for quintile in (1, 5):
                if quintile == 1:
                    relative_risk, ci_low, ci_high = 1, np.nan, np.nan
                else:
                    relative_risk = np.exp(model.params["Q_5"])
                    ci_low, ci_high = np.exp(model.conf_int().loc["Q_5"])
                risk = by_quintile.loc[quintile, "risk"]
                rows.append((outcome_label, characteristic_label, quintile, int(by_quintile.loc[quintile, "children"]),
                             round(risk, 1), round(risk - reference_risk, 1),
                             round(relative_risk, 2), round(ci_low, 2), round(ci_high, 2)))

            # "excess" = unvaccinated children that would not exist if all practices had quintile-1 risk
            excess = practices.unvaccinated.sum() - practices.children.sum() * reference_risk / 100
            rows.append((outcome_label, characteristic_label, "excess", int(round(excess)),
                         round(excess / practices.unvaccinated.sum() * 100, 1), np.nan, np.nan, np.nan, np.nan))
    table = pd.DataFrame(rows, columns=["outcome", "exposure", "quintile", "children", "risk_%",
                                        "RD_pp", "RR", "lo", "hi"])  # RD = risk difference, RR = relative risk
    table.to_csv(results_folder / "allchildren_risk_measures.csv", index=False)
    print(table.to_string(index=False))


def step_risk_forest(project_folder, args):
    """Step 11 - Full risk tables and "forest" figures for three sets of cohorts.

For each set of cohorts and each catchment characteristic this computes, per
quintile (fifth) of GP practices:
  risk       % of children not (fully) vaccinated, with a 95% CI (confidence interval)
  RR         relative risk versus quintile 1 (the reference), 95% CI
  RD         risk difference versus quintile 1, in percentage points (pp), 95% CI
  trend      relative risk for each one-quintile step up (a single number
             summarising the whole gradient) and its p-value

Method: Poisson regression of the number of unvaccinated children with
log(children) as offset (so it models a rate), robust standard errors
("HC1"). The model has one coefficient per quintile and no intercept, so each
coefficient is that quintile's own risk; contrasts between quintiles are
tested with t_test.

The three cohort sets:
  age5_2024    2 MMR doses + booster at age 5, 2024/25 cohort (practices with >= 30 children)
  pooled_18m   1 MMR dose by 18 months, four cohorts 2021/22-2024/25 (>= 120 children in total)
  pooled_age5  2 MMR doses + booster at age 5, four cohorts (>= 120 children in total)

Reads   results/study2_practice_table.csv (step 4), data/raw/fingertips_93925/93926.csv
Writes  results/risk_measures_full.csv, results/risk_forest_<set>.png"""
    raw_folder = project_folder / "data" / "raw"
    results_folder = project_folder / "results"
    practice_table = pd.read_csv(results_folder / "study2_practice_table.csv", index_col=0)
    characteristics = [("income_dep", "Income deprivation"), ("pct_black", "% Black residents"),
                       ("pct_hh_no_english_adult", "% households, no English-speaking adult"),
                       ("pct_muslim", "% Muslim residents")]
    def counts_per_practice(indicator_id, years):
        """Vaccinated and total children per practice, summed over the chosen years."""
        data = pd.read_csv(raw_folder / f"fingertips_{indicator_id}.csv")
        data = data[data["Parent Code"].eq("E38000146") & data["Time period"].isin(years)]
        data = data.drop_duplicates(["Area Code", "Time period"])
        per_practice = data.groupby("Area Code").agg(
            vaccinated=("Count", "sum"), children=("Denominator", "sum"), years=("Time period", "nunique"))
        per_practice["unvaccinated"] = per_practice.children - per_practice.vaccinated
        return per_practice
    def analyse(practices, set_key):
        """Return (result rows, figure) for one set of cohorts; one column of panels per characteristic."""
        result_rows = []
        figure, axes = plt.subplots(2, 4, figsize=(15.5, 7.2))
        for column_index, (column, label) in enumerate(characteristics):
            data = practices.copy()
            data["quintile"] = pd.qcut(data[column], 5, labels=False) + 1  # 1..5

            # One coefficient per quintile (no intercept): exp(coefficient) = that quintile's risk
            design = pd.get_dummies(data.quintile).astype(float)
            design.columns = range(1, 6)
            offset = np.log(data.children)
            model = sm.GLM(data.unvaccinated, design, family=sm.families.Poisson(), offset=offset).fit(cov_type="HC1")
            coefficients, std_errors = model.params.values, model.bse.values
            risk = np.exp(coefficients) * 100
            risk_low = np.exp(coefficients - 1.96 * std_errors) * 100
            risk_high = np.exp(coefficients + 1.96 * std_errors) * 100

            # Relative risk of quintiles 2..5 against quintile 1: contrast "quintile q minus quintile 1"
            contrasts = np.zeros((4, 5))
            contrasts[:, 0] = -1
            contrasts[range(4), range(1, 5)] = 1
            test = model.t_test(contrasts)
            relative_risk = np.exp(test.effect)
            relative_risk_ci = np.exp(test.conf_int())

            # Risk difference in pp (standard error from the delta method, treating quintiles as independent)
            risk_difference = risk[1:] - risk[0]
            risk_difference_se = np.sqrt((risk[1:] * std_errors[1:]) ** 2 + (risk[0] * std_errors[0]) ** 2)

            # Trend: same model, but with the quintile number as one numeric variable
            trend_model = sm.GLM(data.unvaccinated, sm.add_constant(data.quintile.astype(float)),
                                 family=sm.families.Poisson(), offset=offset).fit(cov_type="HC1")
            trend_rr = np.exp(trend_model.params["quintile"])
            trend_ci = np.exp(trend_model.conf_int().loc["quintile"])
            trend_p = trend_model.pvalues["quintile"]

            by_quintile = data.groupby("quintile").agg(
                children=("children", "sum"), events=("unvaccinated", "sum"), practices=("children", "size"))
            for quintile in range(1, 6):
                k = quintile - 2  # position in the arrays that start at quintile 2
                is_reference = quintile == 1
                result_rows.append((
                    set_key, label, quintile, int(by_quintile.children[quintile]), int(by_quintile.events[quintile]),
                    int(by_quintile.practices[quintile]),
                    round(risk[quintile - 1], 1), round(risk_low[quintile - 1], 1), round(risk_high[quintile - 1], 1),
                    1.0 if is_reference else round(relative_risk[k], 2),
                    np.nan if is_reference else round(relative_risk_ci[k, 0], 2),
                    np.nan if is_reference else round(relative_risk_ci[k, 1], 2),
                    0.0 if is_reference else round(risk_difference[k], 1),
                    np.nan if is_reference else round(risk_difference[k] - 1.96 * risk_difference_se[k], 1),
                    np.nan if is_reference else round(risk_difference[k] + 1.96 * risk_difference_se[k], 1),
                    round(trend_rr, 2), round(trend_ci[0], 2), round(trend_ci[1], 2), round(trend_p, 4)))

            # Top panel: risk in each quintile
            top = axes[0, column_index]
            top.errorbar(range(1, 6), risk, yerr=[risk - risk_low, risk_high - risk], fmt="o", color="#1f4e79", capsize=3)
            top.set_xticks(range(1, 6))
            top.set_ylim(0, max(45, risk_high.max() + 3))
            top.set_title(label, fontsize=10)
            top.set_ylabel("Not vaccinated, % (95% CI)" if column_index == 0 else "")
            top.set_xlabel("Catchment quintile (1 = lowest)", fontsize=8)
            top.text(.03, .96, f"RD Q5 vs Q1: {risk_difference[3]:.1f} pp "
                               f"({risk_difference[3] - 1.96 * risk_difference_se[3]:.1f} to "
                               f"{risk_difference[3] + 1.96 * risk_difference_se[3]:.1f})",
                     transform=top.transAxes, fontsize=7.5, va="top")

            # Bottom panel: relative risk versus quintile 1 (log scale)
            bottom = axes[1, column_index]
            bottom.errorbar(range(2, 6), relative_risk,
                            yerr=[relative_risk - relative_risk_ci[:, 0], relative_risk_ci[:, 1] - relative_risk],
                            fmt="s", color="#9c2b2b", capsize=3)
            bottom.axhline(1, color="grey", linewidth=1, linestyle="--")
            bottom.set_yscale("log")
            bottom.set_yticks([.5, 1, 2, 4, 8])
            bottom.set_yticklabels(["0.5", "1", "2", "4", "8"])
            bottom.set_ylim(.4, 10)
            bottom.set_xticks(range(1, 6))
            bottom.set_xlim(.6, 5.4)
            bottom.set_ylabel("Relative risk vs Q1 (95% CI, log scale)" if column_index == 0 else "")
            bottom.set_xlabel("Catchment quintile", fontsize=8)
            p_text = "<0.001" if trend_p < .001 else f"{trend_p:.3f}"
            bottom.text(.03, .96, f"per quintile step: RR {trend_rr:.2f} ({trend_ci[0]:.2f}-{trend_ci[1]:.2f}), p {p_text}",
                        transform=bottom.transAxes, fontsize=7.5, va="top")
            for quintile, rr_value, low, high in zip(range(2, 6), relative_risk,
                                                     relative_risk_ci[:, 0], relative_risk_ci[:, 1]):
                bottom.text(quintile, high * 1.12, f"{rr_value:.1f}\n({low:.1f}-{high:.1f})", ha="center", fontsize=6.5)
        return result_rows, figure
    four_years = ["2021/22", "2022/23", "2023/24", "2024/25"]
    cohort_sets = {
        "age5_2024": (93926, ["2024/25"], 30, 1, "Two MMR doses + booster at age 5, 2024/25 cohort"),
        "pooled_18m": (93925, four_years, 120, 4, "MMR1 by 18 months, four cohorts pooled (2021/22-2024/25)"),
        "pooled_age5": (93926, four_years, 120, 4, "Two MMR doses + booster at age 5, four cohorts pooled (2021/22-2024/25)"),
    }
    column_names = ["cohort_set", "exposure", "quintile", "children", "not_vaccinated", "practices",
                    "risk_pct", "risk_lo", "risk_hi", "RR", "RR_lo", "RR_hi", "RD_pp", "RD_lo", "RD_hi",
                    "trend_RR_per_quintile", "trend_lo", "trend_hi", "trend_p"]
    all_rows = []
    for set_key, (indicator_id, years, minimum_children, years_required, title) in cohort_sets.items():
        practices = counts_per_practice(indicator_id, years).join(practice_table[[c for c, _ in characteristics]])
        practices = practices[(practices.children >= minimum_children) & (practices.years == years_required)].dropna()
        rows, figure = analyse(practices, set_key)
        all_rows += rows
        figure.suptitle(f"{title}: {len(practices)} practices, {int(practices.children.sum()):,} children, "
                        f"{int(practices.unvaccinated.sum()):,} not fully vaccinated "
                        f"({practices.unvaccinated.sum() / practices.children.sum() * 100:.1f}%)", fontsize=10.5)
        figure.tight_layout(rect=[0, 0, 1, .96])
        figure.savefig(results_folder / f"risk_forest_{set_key}.png", dpi=190)
        plt.close(figure)
    table = pd.DataFrame(all_rows, columns=column_names)
    table.to_csv(results_folder / "risk_measures_full.csv", index=False)
    print(table[table.quintile.isin([1, 5])].to_string(index=False))


def step_report_numbers(project_folder, args):
    """Step 12 - Collect the numbers quoted in the written report (Methods and data-quality notes).

Everything is saved in one file, results/report_numbers.json, so every figure
in the report text can be traced to this script.

Blocks
  1. The Sheffield 2015/16 anomaly: the gap between "1 dose by age 5" and
     "2 doses by age 5" is unusually small in 2015/16; how many standard
     deviations away is it from the other years (z-score)?
     Also the number of children in the stacked cohorts, with and without a
     replacement of 2015/16 by the average risk of its neighbouring years.
  2. How many GP practices there are, how many were left out for having fewer
     than 30 children, and how much of each practice's list lives in Sheffield.
  3. The main weighted regression (coverage ~ income deprivation) and the
     effect of each additional characteristic, also after removing practices
     with a large influence on the fit ("Cook's distance" above 4/n).
  4. Slope Index of Inequality (SII): coverage difference, in percentage
     points, between the most and the least deprived end of the practice ranking.

Reads   data/raw/fingertips_30310/30311/93926.csv, data/raw/gp_lsoa_all.csv,
        results/study2_practice_table.csv (step 4)
Writes  results/report_numbers.json, results/report_adjusted_models.csv"""
    raw_folder = project_folder / "data" / "raw"
    results_folder = project_folder / "results"
    numbers = {}  # everything we quote in the report goes in here
    def sheffield_series(indicator_id):
        """Sheffield's overall yearly series (no sub-group rows) for one Fingertips indicator."""
        data = pd.read_csv(raw_folder / f"fingertips_{indicator_id}.csv")
        data = data[data["Area Name"].eq("Sheffield") & data["Category Type"].isna()]
        return data.drop_duplicates("Time period").set_index("Time period")
    two_doses_by_5 = sheffield_series(30311)
    one_dose_by_5 = sheffield_series(30310)
    dose_gap = one_dose_by_5.Value - two_doses_by_5.Value  # percentage points per year
    other_years = dose_gap.drop("2015/16")
    numbers["gap_mean_others"] = round(other_years.mean(), 2)
    numbers["gap_sd_others"] = round(other_years.std(), 2)
    numbers["gap_z_2015"] = round((dose_gap["2015/16"] - other_years.mean()) / other_years.std(), 1)
    two_doses_by_5["incomplete"] = two_doses_by_5.Denominator - two_doses_by_5.Count
    cohort_years = [f"{year}/{str(year + 1)[2:]}" for year in range(2013, 2025)]
    stacked = two_doses_by_5.loc[cohort_years]
    numbers["coh_n"] = int(stacked.Denominator.sum())
    numbers["coh_inc"] = int(stacked.incomplete.sum())
    numbers["coh_pct"] = round(stacked.incomplete.sum() / stacked.Denominator.sum() * 100, 1)
    risk_neighbours = (two_doses_by_5.loc["2014/15", "incomplete"] / two_doses_by_5.loc["2014/15", "Denominator"]
                       + two_doses_by_5.loc["2016/17", "incomplete"] / two_doses_by_5.loc["2016/17", "Denominator"]) / 2
    replacement = risk_neighbours * two_doses_by_5.loc["2015/16", "Denominator"]
    incomplete_replaced = stacked.incomplete.sum() - two_doses_by_5.loc["2015/16", "incomplete"] + replacement
    numbers["coh_inc_repl"] = int(round(incomplete_replaced))
    numbers["coh_pct_repl"] = round(incomplete_replaced / stacked.Denominator.sum() * 100, 1)
    practice_table = pd.read_csv(results_folder / "study2_practice_table.csv", index_col=0)
    fingertips = pd.read_csv(raw_folder / "fingertips_93926.csv")
    fingertips = fingertips[fingertips["Parent Code"].eq("E38000146") & fingertips["Time period"].eq("2024/25")]
    fingertips = fingertips.drop_duplicates("Area Code").set_index("Area Code")
    numbers["practices_listed"] = len(fingertips)
    numbers["practices_with_exposure"] = int(practice_table.imd.notna().sum())
    small_practices = fingertips[fingertips.Denominator < 30]
    numbers["practices_lt30"] = len(small_practices)
    numbers["children_lt30"] = int(small_practices.Denominator.sum())
    numbers["children_all"] = int(fingertips.Denominator.sum())
    numbers["den_min"] = int(fingertips.Denominator.min())
    numbers["den_median"] = int(fingertips.Denominator.median())
    numbers["den_max"] = int(fingertips.Denominator.max())
    numbers["share_sheffield_lsoa_median"] = round(practice_table.share_in_sheffield_lsoas.median(), 1)
    numbers["share_sheffield_lsoa_min"] = round(practice_table.share_in_sheffield_lsoas.min(), 1)
    patients = pd.read_csv(raw_folder / "gp_lsoa_all.csv")
    numbers["closed_rows"] = int((patients.LSOA_CODE == "CLOSED").sum())  # patients whose area NHS Digital hides
    main_sample = practice_table[practice_table.den2 >= 30].dropna(subset=["mmr2_booster", "income_dep"]).copy()
    numbers["n_main"] = len(main_sample)
    def weighted_regression(predictors, data):
        """Coverage ~ predictors, each practice weighted by its number of children."""
        return sm.WLS(data.mmr2_booster, sm.add_constant(data[predictors]), weights=data.den2).fit()
    def cooks_distance(predictors, data):
        """Cook's distance per practice: how much one practice changes the fit.

        A weighted fit equals an ordinary fit on data multiplied by sqrt(weight),
        so we run the ordinary influence calculation on that scaled data.
        """
        scale = np.sqrt(data.den2.values)
        design = sm.add_constant(data[predictors]).values * scale[:, None]
        return sm.OLS(data.mmr2_booster.values * scale, design).fit().get_influence().cooks_distance[0]
    income_only = weighted_regression(["income_dep"], main_sample)
    numbers["A_coef"] = [round(income_only.params["income_dep"], 1),
                         *[round(x, 1) for x in income_only.conf_int().loc["income_dep"]]]
    numbers["A_R2"] = round(income_only.rsquared, 2)
    influence = cooks_distance(["income_dep"], main_sample)
    numbers["cooks_flagged_A"] = len(main_sample.index[influence > 4 / len(main_sample)])
    additional_characteristics = [
        ("pct_black", "% Black"), ("pct_black_african", "% Black African"), ("pct_arab", "% Arab"),
        ("pct_hh_no_english_adult", "% households, no English-speaking adult"), ("pct_pakistani", "% Pakistani"),
        ("pct_bangladeshi", "% Bangladeshi"), ("pct_roma_traveller", "% Roma or Gypsy/Traveller"),
        ("pct_muslim", "% Muslim"), ("pct_jewish", "% Jewish"), ("pct_social_rent", "% social renters")]
    rows = []
    for column, label in additional_characteristics:
        full_fit = weighted_regression(["income_dep", column], main_sample)
        full_ci = full_fit.conf_int().loc[column]
        influence = cooks_distance(["income_dep", column], main_sample)
        kept = main_sample.index[influence <= 4 / len(main_sample)]  # practices that are not high-influence
        trimmed_fit = weighted_regression(["income_dep", column], main_sample.loc[kept])
        trimmed_ci = trimmed_fit.conf_int().loc[column]
        rows.append((label, round(full_fit.params[column], 2), round(full_ci[0], 2), round(full_ci[1], 2),
                     round(full_fit.pvalues[column], 4), round(full_fit.rsquared, 2), len(kept),
                     round(trimmed_fit.params[column], 2), round(trimmed_ci[0], 2), round(trimmed_ci[1], 2),
                     round(trimmed_fit.pvalues[column], 4)))
    adjusted = pd.DataFrame(rows, columns=["variable", "coef", "lo", "hi", "p", "R2", "n_after_cooks",
                                           "coef_cooks", "lo_cooks", "hi_cooks", "p_cooks"])
    adjusted.to_csv(results_folder / "report_adjusted_models.csv", index=False)
    print(adjusted.to_string(index=False))
    main_sample = main_sample.sort_values("income_dep", ascending=False)
    cumulative_children = main_sample.den2.cumsum()
    main_sample["ridit"] = (cumulative_children - main_sample.den2 / 2) / main_sample.den2.sum()  # rank position 0..1
    sii_model = sm.WLS(main_sample.mmr2_booster, sm.add_constant(main_sample.ridit), weights=main_sample.den2).fit()
    numbers["SII"] = [round(sii_model.params["ridit"], 1), *[round(x, 1) for x in sii_model.conf_int().loc["ridit"]]]
    numbers["min_cov_main"] = round(main_sample.mmr2_booster.min(), 1)
    numbers["max_cov_main"] = round(main_sample.mmr2_booster.max(), 1)
    json.dump(numbers, open(results_folder / "report_numbers.json", "w"), indent=1)
    print(json.dumps(numbers, indent=1))


def step_adjusted_rr(project_folder, args):
    """Step 16 - Does each characteristic matter once income deprivation is taken into account?

For three sets of cohorts and each community characteristic (e.g. % Black
residents, % Muslim residents, ...):
  - practices are split in five equal groups (quintiles) by that characteristic;
  - a Poisson regression of the number of unvaccinated children, with
    log(children) as offset, compares the highest with the lowest quintile
    ("RR" = relative risk), ADJUSTING for the practice's income deprivation;
  - the first row of each set is income deprivation itself, not adjusted.
Standard errors are robust ("HC1"). CI = 95% confidence interval.

Why: poorer areas are also more ethnically diverse, so a raw difference by
ethnicity would mostly reflect deprivation. An RR near 1 after adjustment
means the characteristic adds little beyond deprivation.

Reads   results/study2_practice_table.csv (step 4), data/raw/fingertips_93925/93926.csv
Writes  results/adjusted_rr.csv, report/figures/adjusted_rr.png"""
    raw_folder = project_folder / "data" / "raw"
    results_folder = project_folder / "results"
    figures_folder = project_folder / "report" / "figures"
    practice_table = pd.read_csv(results_folder / "study2_practice_table.csv", index_col=0)
    characteristics = [
        ("pct_white_british", "White British residents"), ("pct_black", "Black residents"),
        ("pct_black_african", "Black African residents"), ("pct_arab", "Arab residents"),
        ("pct_pakistani", "Pakistani residents"), ("pct_bangladeshi", "Bangladeshi residents"),
        ("pct_roma_traveller", "Roma or Gypsy/Traveller residents"), ("pct_muslim", "Muslim residents"),
        ("pct_jewish", "Jewish residents"), ("pct_hh_no_english_adult", "Households with no English-speaking adult")]
    def practices_for(indicator_id, years, minimum_children, years_required):
        """Counts per practice (summed over `years`) joined with catchment characteristics."""
        data = pd.read_csv(raw_folder / f"fingertips_{indicator_id}.csv")
        data = data[data["Parent Code"].eq("E38000146") & data["Time period"].isin(years)]
        data = data.drop_duplicates(["Area Code", "Time period"])
        per_practice = data.groupby("Area Code").agg(
            vaccinated=("Count", "sum"), children=("Denominator", "sum"), years=("Time period", "nunique"))
        per_practice["unvaccinated"] = per_practice.children - per_practice.vaccinated
        keep = (per_practice.children >= minimum_children) & (per_practice.years == years_required)
        return per_practice[keep].join(practice_table[["income_dep"] + [c for c, _ in characteristics]]).dropna()
    four_years = ["2021/22", "2022/23", "2023/24", "2024/25"]
    cohort_sets = {  # name -> (indicator, years, minimum children, years required)
        "Two doses + booster at age 5, 2024/25 cohort": (93926, ["2024/25"], 30, 1),
        "One dose by 18 months, four cohorts pooled": (93925, four_years, 120, 4),
        "Two doses + booster at age 5, four cohorts pooled": (93926, four_years, 120, 4)}
    def fit_poisson(data, predictors):
        """Poisson regression of unvaccinated children with log(children) as offset, robust errors."""
        design = sm.add_constant(data[predictors].astype(float))
        return sm.GLM(data.unvaccinated, design, family=sm.families.Poisson(),
                      offset=np.log(data.children)).fit(cov_type="HC1")
    rows = []
    for set_name, (indicator_id, years, minimum_children, years_required) in cohort_sets.items():
        practices = practices_for(indicator_id, years, minimum_children, years_required)
        practice_count = len(practices)

        # (a) income deprivation, highest vs lowest quintile, nothing else adjusted
        data = practices.copy()
        data["quintile"] = pd.qcut(data.income_dep, 5, labels=False) + 1
        dummies = pd.get_dummies(data.quintile, prefix="q", drop_first=True)  # q_2 .. q_5, reference = quintile 1
        model = fit_poisson(pd.concat([data, dummies], axis=1), list(dummies.columns))
        ci = np.exp(model.conf_int().loc["q_5"])
        rows.append((set_name, practice_count, "Income deprivation (not adjusted)",
                     np.exp(model.params["q_5"]), ci[0], ci[1], model.pvalues["q_5"]))

        # (b) every other characteristic, adjusted for income deprivation
        for column, label in characteristics:
            data = practices.copy()
            try:
                data["quintile"] = pd.qcut(data[column], 5, labels=False) + 1
            except ValueError:  # many identical values: break the ties by rank so we still get 5 groups
                data["quintile"] = pd.qcut(data[column].rank(method="first"), 5, labels=False) + 1
            dummies = pd.get_dummies(data.quintile, prefix="q", drop_first=True)
            model = fit_poisson(pd.concat([data, dummies], axis=1), ["income_dep"] + list(dummies.columns))
            ci = np.exp(model.conf_int().loc["q_5"])
            rows.append((set_name, practice_count, label, np.exp(model.params["q_5"]), ci[0], ci[1],
                         model.pvalues["q_5"]))
    table = pd.DataFrame(rows, columns=["outcome", "practices", "characteristic", "RR", "lo", "hi", "p"])
    table.to_csv(results_folder / "adjusted_rr.csv", index=False)
    print(table.round(2).to_string(index=False))
    figure, axes = plt.subplots(1, 3, figsize=(15, 4.9), sharey=True)
    labels = list(dict.fromkeys(table.characteristic))[::-1]  # reversed so the first row is drawn on top
    for axis, (set_name, rows_of_set) in zip(axes, table.groupby("outcome", sort=False)):
        rows_of_set = rows_of_set.set_index("characteristic").loc[labels]
        for height, (characteristic, row) in enumerate(rows_of_set.iterrows()):
            # grey-black = unadjusted; red = clearly higher risk; green = clearly lower; grey = unclear
            if "not adjusted" in characteristic:
                colour = "#444"
            elif row.lo > 1:
                colour = "#c0392b"
            elif row.hi < 1:
                colour = "#2e7d32"
            else:
                colour = "#888"
            axis.errorbar(row.RR, height, xerr=[[row.RR - row.lo], [row.hi - row.RR]], fmt="o", color=colour, capsize=3)
            axis.text(max(row.hi * 1.08, 1), height, f"{row.RR:.2f} ({row.lo:.2f}-{row.hi:.2f})", va="center", fontsize=7.5)
        axis.axvline(1, color="grey", linestyle="--", linewidth=1)  # RR = 1 means no difference
        axis.set_xscale("log")
        axis.set_xticks([.25, .5, 1, 2, 4, 8])
        axis.set_xticklabels(["0.25", "0.5", "1", "2", "4", "8"])
        axis.set_xlim(.2, 40)
        axis.set_yticks(range(len(labels)))
        axis.set_yticklabels(labels, fontsize=8.5)
        axis.set_title(f"{set_name}\n({rows_of_set.practices.iloc[0]} practices)", fontsize=9.5)
        axis.set_xlabel("Relative risk of not being fully vaccinated (95% CI, log scale)", fontsize=8)
    figure.suptitle("Highest versus lowest fifth of practices for each characteristic, adjusted for income deprivation",
                    fontsize=10.5)
    figure.tight_layout(rect=[0, 0, 1, .95])
    figure.savefig(figures_folder / "adjusted_rr.png", dpi=190)


STEPS = {
    "risk": step_risk,
    "allchildren": step_allchildren,
    "risk_forest": step_risk_forest,
    "report_numbers": step_report_numbers,
    "adjusted_rr": step_adjusted_rr,
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("project_folder", type=pathlib.Path)
    parser.add_argument("--only", nargs="+", choices=list(STEPS), help="run only these steps")
    args = parser.parse_args()
    for name in args.only or STEPS:
        print("=== step", name)
        STEPS[name](args.project_folder, args)
