"""Build the analysis tables: city series, practice and neighbourhood tables, income, map data, districts.

Usage:  python 02_tables.py <project folder> [--only STEP ...] [--msoa-names PATH] [--postcode-polygons PATH]

Steps in this file (each one used to be a separate script; run in this order):
  study1                       Step 3 - Study 1: MMR vaccination coverage over time, Sheffield vs England.
  study2                       Step 4 - Study 2: link GP-practice vaccination coverage to the neighbourhoods they serve.
  income                       Step 7 - Add household income to the practice table and test it as an alternative to deprivation.
  map_data                     Step 14 - Data for the maps: place names, boundaries and GP practice locations.
  districts                    Step 18 - Coverage by postcode district (S1, S2, S3, S4, ...).
"""
import argparse
import pathlib
import sys
from scipy.stats import spearmanr
import geopandas as gpd
import json
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
import statsmodels.api as sm
import time

matplotlib.use("Agg")  # draw figures to files, no window


def step_study1(project_folder, args):
    """Step 3 - Study 1: MMR vaccination coverage over time, Sheffield vs England.

MMR = measles, mumps and rubella vaccine (2 doses are recommended).
Fingertips indicators used (see 01_download.py):
  30309 = 1 dose by age 2,  30310 = 1 dose by age 5,  30311 = 2 doses by age 5.

Outputs (in <project folder>/results):
  study1_la_timeseries.csv      coverage per year for Sheffield and England
  study1_timeseries.png         figure of the same
  study1_practice_<id>.csv      how GP-practice coverage varies within Sheffield, per year"""
    raw_folder = project_folder / "data" / "raw"
    results_folder = project_folder / "results"
    def coverage_by_year(indicator_id, area_name):
        """Yearly coverage (%) of one indicator for one area (e.g. 'Sheffield' or 'England')."""
        data = pd.read_csv(raw_folder / f"fingertips_{indicator_id}.csv")
        # "Category Type" is empty for the overall figure; other rows are sub-groups (e.g. by sex)
        overall = data[data["Area Name"].eq(area_name) & data["Category Type"].isna()]
        return overall.drop_duplicates("Time period").set_index("Time period")["Value"]
    columns = {}
    for label, indicator_id in [("MMR1 age 2", 30309), ("MMR1 age 5", 30310), ("MMR2 age 5", 30311)]:
        columns[f"Sheffield {label}"] = coverage_by_year(indicator_id, "Sheffield")
        columns[f"England {label}"] = coverage_by_year(indicator_id, "England")
    table = pd.DataFrame(columns)
    table["Sheffield dose gap (MMR1 age5 - MMR2 age5)"] = table["Sheffield MMR1 age 5"] - table["Sheffield MMR2 age 5"]
    table["England dose gap"] = table["England MMR1 age 5"] - table["England MMR2 age 5"]
    table.round(1).to_csv(results_folder / "study1_la_timeseries.csv")
    print(table.round(1).to_string())
    figure, axes = plt.subplots(1, 2, figsize=(13, 4.6))
    for label, colour in [("MMR1 age 5", "#1f77b4"), ("MMR2 age 5", "#d62728")]:
        axes[0].plot(table.index, table[f"Sheffield {label}"], color=colour, marker="o", label=f"Sheffield {label}")
        axes[0].plot(table.index, table[f"England {label}"], color=colour, linestyle="--", alpha=.6, label=f"England {label}")
    axes[0].axhline(95, color="gray", linewidth=.8)  # 95% is the WHO (World Health Organization) target for measles
    axes[0].text(0, 95.2, "95% target", fontsize=8)
    axes[0].set_ylabel("% of children aged 5")
    axes[0].set_title("MMR coverage at age 5")
    axes[0].legend(fontsize=7)
    axes[1].plot(table.index, table["Sheffield dose gap (MMR1 age5 - MMR2 age5)"], color="k", marker="o", label="Sheffield")
    axes[1].plot(table.index, table["England dose gap"], color="k", linestyle="--", alpha=.6, label="England")
    axes[1].set_title("Gap between first and second dose (percentage points)")
    axes[1].legend()
    for axis in axes:
        axis.tick_params(axis="x", rotation=60)
    plt.tight_layout()
    plt.savefig(results_folder / "study1_timeseries.png", dpi=200)
    for indicator_id in (93925, 93926):  # 93925 = 1 dose by 18 months, 93926 = 2 doses + booster at age 5
        data = pd.read_csv(raw_folder / f"fingertips_{indicator_id}.csv")
        in_sheffield = data["Parent Code"].eq("E38000146") | data["Parent Name"].astype(str).str.contains("03N")
        per_year = data[in_sheffield].groupby("Time period")["Value"].agg(
            n="count", median="median", min="min", max="max",
            below90=lambda values: (values < 90).sum(),   # practices under 90% coverage
            below85=lambda values: (values < 85).sum())   # practices under 85% coverage
        print(indicator_id, "\n", per_year.round(1).to_string())
        per_year.round(1).to_csv(results_folder / f"study1_practice_{indicator_id}.csv")


def step_study2(project_folder, args):
    """Step 4 - Study 2: link GP-practice vaccination coverage to the neighbourhoods they serve.

Idea
  Fingertips gives coverage per GP practice but nothing about who the children
  are. NHS Digital gives how many patients each practice has from each LSOA
  (a small neighbourhood of ~1,500 people). For every practice we therefore
  average the neighbourhood characteristics (deprivation, ethnic mix, ...)
  of the LSOAs its patients live in, weighting by number of patients.
  This is an "ecological" design: it describes areas, not individual children.

Glossary: LSOA = Lower layer Super Output Area; IMD = Index of Multiple
Deprivation; MMR = measles, mumps, rubella vaccine; GP = general practitioner
(family doctor); WLS = weighted least squares; CI = confidence interval.

Outputs (in <project folder>/results):
  study2_lsoa_table.csv       one row per Sheffield LSOA (deprivation + census %)
  study2_practice_table.csv   one row per GP practice (coverage + catchment profile)
  study2_practice_exposures_u5weighted.csv   same profile, weighting by under-5 population
  study2_spearman.csv, study2_income_quintiles.csv, study2_regressions.csv"""
    raw_folder = project_folder / "data" / "raw"
    results_folder = project_folder / "results"
    imd = pd.read_csv(raw_folder / "imd2025_lsoa.csv")
    imd = imd[imd["Local Authority District name (2024)"].eq("Sheffield")]
    lsoa = imd[["LSOA code (2021)", "LSOA name (2021)",
                "Index of Multiple Deprivation (IMD) Score", "Income Score (rate)"]].copy()
    lsoa.columns = ["lsoa", "name", "imd", "income_dep"]  # income_dep = share of people in income deprivation
    lsoa = lsoa.set_index("lsoa")
    def census_table(table_name):
        """Read a Census file and return (counts per category, total) for each LSOA."""
        data = pd.read_csv(raw_folder / f"census_{table_name}.csv")
        category_column = [c for c in data.columns if c.startswith("C2021") and c.endswith("NAME")][0]
        counts = data.pivot_table(index="GEOGRAPHY_CODE", columns=category_column, values="OBS_VALUE", aggfunc="first")
        total = counts[[c for c in counts.columns if c.startswith("Total")][0]]
        return counts, total
    counts, total = census_table("ethnic")
    black_group = "Black, Black British, Black Welsh, Caribbean or African"
    lsoa["pct_white_british"] = counts["White: English, Welsh, Scottish, Northern Irish or British"] / total * 100
    lsoa["pct_minority"] = 100 - lsoa["pct_white_british"]  # "minority" here = everyone who is not White British
    lsoa["pct_pakistani"] = counts["Asian, Asian British or Asian Welsh: Pakistani"] / total * 100
    lsoa["pct_bangladeshi"] = counts["Asian, Asian British or Asian Welsh: Bangladeshi"] / total * 100
    lsoa["pct_black"] = counts[black_group] / total * 100
    lsoa["pct_black_african"] = counts[black_group + ": African"] / total * 100
    lsoa["pct_black_caribbean"] = counts[black_group + ": Caribbean"] / total * 100
    lsoa["pct_roma_traveller"] = (counts["White: Roma"] + counts["White: Gypsy or Irish Traveller"]) / total * 100
    lsoa["pct_other_white"] = counts["White: Other White"] / total * 100
    lsoa["pct_arab"] = counts["Other ethnic group: Arab"] / total * 100
    counts, total = census_table("religion")
    lsoa["pct_muslim"] = counts["Muslim"] / total * 100
    lsoa["pct_jewish"] = counts["Jewish"] / total * 100
    lsoa["pct_christian"] = counts["Christian"] / total * 100
    lsoa["pct_no_religion"] = counts["No religion"] / total * 100
    counts, total = census_table("language")
    no_english_columns = [c for c in counts.columns if c.startswith("No ")]
    lsoa["pct_hh_no_english_adult"] = counts[no_english_columns].sum(axis=1) / total * 100
    counts, total = census_table("tenure")
    lsoa["pct_social_rent"] = counts["Social rented"] / total * 100
    lsoa["pct_private_rent"] = counts["Private rented"] / total * 100
    counts, total = census_table("age5")
    lsoa["pop"] = total
    lsoa["under5"] = counts["Aged 4 years and under"]
    lsoa = lsoa.dropna(subset=["imd"])
    lsoa.round(2).to_csv(results_folder / "study2_lsoa_table.csv")
    patients = pd.read_csv(raw_folder / "gp_lsoa_all.csv")  # patients per practice per LSOA
    def practice_outcome(indicator_id):
        """Coverage of one Fingertips indicator for Sheffield practices, year 2024/25."""
        data = pd.read_csv(raw_folder / f"fingertips_{indicator_id}.csv")
        data = data[data["Parent Code"].eq("E38000146") & data["Time period"].eq("2024/25")]
        return data.drop_duplicates("Area Code").set_index("Area Code")[["Area Name", "Value", "Denominator"]]
    practice = practice_outcome(93926).rename(columns={"Value": "mmr2_booster", "Denominator": "den2"})
    practice = practice.join(practice_outcome(93925)[["Value", "Denominator"]].rename(
        columns={"Value": "mmr1_18m", "Denominator": "den1"}))
    patients = patients[patients.PRACTICE_CODE.isin(practice.index)]
    list_size = patients.groupby("PRACTICE_CODE").NUMBER_OF_PATIENTS.sum()
    patients_in_sheffield = patients[patients.LSOA_CODE.isin(lsoa.index)].copy()  # drop patients living outside Sheffield
    practice["list_size"] = list_size
    practice["share_in_sheffield_lsoas"] = patients_in_sheffield.groupby("PRACTICE_CODE").NUMBER_OF_PATIENTS.sum() / list_size * 100
    exposure_columns = [c for c in lsoa.columns if c not in ("name", "pop", "under5")]
    def catchment_profile(weight_by):
        """Average each LSOA characteristic over a practice's patients.

        weight_by = "all": weight each LSOA by the practice's patients living there (all ages).
        weight_by = "u5" : same, scaled by the share of under-5s in that LSOA.
        """
        merged = patients_in_sheffield.merge(lsoa, left_on="LSOA_CODE", right_index=True)
        merged["weight"] = merged.NUMBER_OF_PATIENTS
        if weight_by == "u5":
            merged["weight"] = merged.NUMBER_OF_PATIENTS * (merged["under5"] / merged["pop"])
        return merged.groupby("PRACTICE_CODE").apply(
            lambda rows: pd.Series({c: np.average(rows[c], weights=rows["weight"]) for c in exposure_columns}),
            include_groups=False)
    profile_all_ages = catchment_profile("all")
    practice = practice.join(profile_all_ages)
    practice.round(2).to_csv(results_folder / "study2_practice_table.csv")
    profile_under5 = catchment_profile("u5")
    profile_under5.round(2).to_csv(results_folder / "study2_practice_exposures_u5weighted.csv")
    practice = practice.dropna(subset=["mmr2_booster", "imd"])
    practice["dropoff"] = practice["mmr1_18m"] - practice["mmr2_booster"]  # coverage lost between 18 months and age 5
    print("practices", len(practice), "median share of list in Sheffield LSOAs", round(practice.share_in_sheffield_lsoas.median(), 1))
    large = practice[practice.den2 >= 30]
    print("practices with denominator >= 30:", len(large))
    rows = []
    for exposure in exposure_columns:
        for outcome in ("mmr2_booster", "mmr1_18m", "dropoff"):
            d = large.dropna(subset=[exposure, outcome])
            rho, p_value = spearmanr(d[exposure], d[outcome])
            rho_under5 = spearmanr(profile_under5.loc[d.index, exposure], d[outcome])[0]
            rows.append((exposure, outcome, len(d), round(rho, 2), round(p_value, 3), round(rho_under5, 2)))
    spearman = pd.DataFrame(rows, columns=["exposure", "outcome", "n", "spearman", "p", "spearman_u5weighted"])
    spearman.to_csv(results_folder / "study2_spearman.csv", index=False)
    print(spearman[spearman.outcome == "mmr2_booster"].sort_values("spearman").to_string(index=False))
    large = large.copy()
    large["q"] = pd.qcut(large["income_dep"], 5, labels=["Q1 least deprived", "Q2", "Q3", "Q4", "Q5 most deprived"])
    def weighted_mean_by_children(rows, column):
        """Mean of a column weighted by the number of children in the 5-year-old cohort."""
        return np.average(rows[column], weights=rows["den2"])
    quintile_summary = large.groupby("q", observed=True).apply(lambda rows: pd.Series({
        "practices": len(rows),
        "children(den)": rows.den2.sum(),
        "MMR2+booster %": weighted_mean_by_children(rows, "mmr2_booster"),
        "MMR1 by 18m %": np.average(rows["mmr1_18m"], weights=rows["den1"]),
        "dropoff pp": weighted_mean_by_children(rows, "dropoff"),
        "% minority": weighted_mean_by_children(rows, "pct_minority")}), include_groups=False)
    print(quintile_summary.round(1).to_string())
    quintile_summary.round(1).to_csv(results_folder / "study2_income_quintiles.csv")
    large = large.sort_values("income_dep", ascending=False)  # most deprived first
    cumulative_children = large.den2.cumsum()
    large["ridit"] = (cumulative_children - large.den2 / 2) / large.den2.sum()  # rank position, 0..1
    sii_model = sm.WLS(large.mmr2_booster, sm.add_constant(large.ridit), weights=large.den2).fit()
    print("SII MMR2+booster (ridit 0=most deprived .. 1=least):", round(sii_model.params["ridit"], 1),
          "pp, 95% CI", sii_model.conf_int().loc["ridit"].round(1).tolist())
    regressions = []
    for exposure in [c for c in exposure_columns if c not in ("income_dep", "imd")]:
        d = large.dropna(subset=[exposure])
        model = sm.WLS(d.mmr2_booster, sm.add_constant(d[["income_dep", exposure]]), weights=d.den2).fit()
        regressions.append((exposure, round(model.params[exposure], 3), round(model.pvalues[exposure], 3),
                            round(model.params["income_dep"], 3), round(model.rsquared, 2)))
    income_only = sm.WLS(large.mmr2_booster, sm.add_constant(large[["income_dep"]]), weights=large.den2).fit()
    print("income_dep alone: coef", round(income_only.params["income_dep"], 3),
          "p", round(income_only.pvalues["income_dep"], 4), "R2", round(income_only.rsquared, 2))
    regression_table = pd.DataFrame(regressions, columns=["added_variable", "coef", "p", "income_dep_coef", "R2"])
    regression_table.to_csv(results_folder / "study2_regressions.csv", index=False)
    print(regression_table.to_string(index=False))
    print(lsoa[["income_dep", "pct_minority", "pct_black", "pct_pakistani", "pct_muslim",
                "pct_hh_no_english_adult", "pct_social_rent"]].corr(method="spearman").round(2).to_string())


def step_income(project_folder, args):
    """Step 7 - Add household income to the practice table and test it as an alternative to deprivation.

Source: ONS "small area income estimates" (net annual household income, year
ending 2023). It is published per MSOA (Middle layer Super Output Area, ~7,500
people), which is larger than an LSOA, so each LSOA receives the income of
the MSOA that contains it (matched through the area name: the LSOA name is the
MSOA name plus one trailing letter, e.g. "Sheffield 012B" -> "Sheffield 012").

Then, like in step 4, each practice gets the patient-weighted mean income of
the LSOAs where its patients live.

Reads   data/raw/ons_income_fye2023.xlsx, data/raw/gp_lsoa_all.csv,
        results/study2_lsoa_table.csv and study2_practice_table.csv (step 4)
Writes  adds a "net_income" column to results/study2_practice_table.csv
        and results/study2_netincome_quintiles.csv"""
    raw_folder = project_folder / "data" / "raw"
    results_folder = project_folder / "results"
    income_file = pd.read_excel(raw_folder / "ons_income_fye2023.xlsx", sheet_name="Net annual income", header=3)
    income_file.columns = ["msoa_code", "msoa_name", "la_code", "la_name", "region_code", "region_name",
                           "income", "upper_limit", "lower_limit", "interval_width"]
    income_by_msoa_name = income_file[income_file.la_name.eq("Sheffield")].set_index("msoa_name").income
    lsoa_table = pd.read_csv(results_folder / "study2_lsoa_table.csv").set_index("lsoa")
    lsoa_table["net_income"] = lsoa_table["name"].str[:-1].map(income_by_msoa_name)  # drop trailing letter
    assert lsoa_table.net_income.notna().all(), "some LSOAs did not match an MSOA name"
    patients = pd.read_csv(raw_folder / "gp_lsoa_all.csv")
    practices = pd.read_csv(results_folder / "study2_practice_table.csv", index_col=0)
    patients = patients[patients.PRACTICE_CODE.isin(practices.index) & patients.LSOA_CODE.isin(lsoa_table.index)]
    patients = patients.merge(lsoa_table[["net_income"]], left_on="LSOA_CODE", right_index=True)
    practices["net_income"] = patients.groupby("PRACTICE_CODE").apply(
        lambda rows: np.average(rows.net_income, weights=rows.NUMBER_OF_PATIENTS), include_groups=False)
    practices.round(2).to_csv(results_folder / "study2_practice_table.csv")
    main_sample = practices[practices.den2 >= 30].dropna(subset=["mmr2_booster", "net_income"]).copy()
    print("n", len(main_sample), "income range", int(main_sample.net_income.min()), int(main_sample.net_income.max()))
    print("spearman net_income vs mmr2", spearmanr(main_sample.net_income, main_sample.mmr2_booster),
          " vs income_dep", round(spearmanr(main_sample.net_income, main_sample.income_dep)[0], 2))
    main_sample["q"] = pd.qcut(main_sample.net_income, 5,
                               labels=["Q1 lowest income", "Q2", "Q3", "Q4", "Q5 highest"])
    quintile_summary = main_sample.groupby("q", observed=True).apply(lambda rows: pd.Series({
        "practices": len(rows),
        "mean net income": rows.net_income.mean(),
        "MMR2+booster %": np.average(rows.mmr2_booster, weights=rows.den2)}), include_groups=False)
    print(quintile_summary.round(1).to_string())
    quintile_summary.round(1).to_csv(results_folder / "study2_netincome_quintiles.csv")
    for predictors in (["net_income"], ["income_dep"], ["net_income", "income_dep"],
                       ["net_income", "pct_black"], ["net_income", "pct_hh_no_english_adult"]):
        model = sm.WLS(main_sample.mmr2_booster, sm.add_constant(main_sample[predictors]),
                       weights=main_sample.den2).fit()
        print(predictors, "R2", round(model.rsquared, 2),
              {name: (round(value, 4), round(model.pvalues[name], 3))
               for name, value in model.params.items() if name != "const"})


def step_map_data(project_folder, args):
    """Step 14 - Data for the maps: place names, boundaries and GP practice locations.

Builds three things:
  1. A place name for each Sheffield LSOA (from the House of Commons Library
     list of MSOA names; the LSOA name is the MSOA name plus one letter).
  2. LSOA boundary polygons in latitude/longitude (WGS84) with the numbers
     each map needs, saved as one GeoJSON file.
  3. For each GP practice: name and postcode (NHS "ODS" organisation
     directory), latitude/longitude (postcodes.io), and its 2024/25 coverage.

Glossary: LSOA / MSOA = small / medium statistical area; ODS = Organisation
Data Service (NHS list of organisations); WGS84 = the latitude/longitude system.

Reads   results/study2_lsoa_table.csv, results/study2_practice_table.csv,
        data/raw/ons_income_fye2023.xlsx, data/raw/fingertips_93925/93926.csv
Writes  data/raw/lsoa21_sheffield_wgs84.geojson, results/map_practices.csv,
        results/map_lsoa_table.csv"""
    msoa_names_folder = pathlib.Path(args.msoa_names)
    raw_folder = project_folder / "data" / "raw"
    results_folder = project_folder / "results"
    request_headers = {"User-Agent": "Mozilla/5.0"}
    lsoa_table = pd.read_csv(results_folder / "study2_lsoa_table.csv")
    practice_table = pd.read_csv(results_folder / "study2_practice_table.csv", index_col=0)
    msoa_names = pd.read_csv(msoa_names_folder / "msoa_names.csv")
    msoa_names = msoa_names[msoa_names.Laname.eq("Sheffield")].set_index("msoa11nm")
    income_file = pd.read_excel(raw_folder / "ons_income_fye2023.xlsx", sheet_name="Net annual income",
                                header=3).iloc[:, :2]
    income_file.columns = ["code", "name"]
    income_file = income_file.set_index("name")
    codes_agree = all(income_file.loc[name, "code"] == msoa_names.loc[name, "msoa11cd"] for name in msoa_names.index)
    print("MSOA codes agree between name file and income file:", codes_agree, len(msoa_names))
    lsoa_table["msoa"] = lsoa_table["name"].str[:-1]  # drop the trailing letter
    lsoa_table["place"] = lsoa_table.msoa.map(msoa_names.msoa11hclnm)
    print("LSOAs without place name:", int(lsoa_table.place.isna().sum()))
    boundary_service = ("https://services-eu1.arcgis.com/LofPdYS1FbUP0Hf1/arcgis/rest/services/"
                        "Lower_layer_Super_Output_Areas_December_2021_Boundaries_EW_BGC_V5__7203918579177758597/"
                        "FeatureServer/0/query")
    lsoa_codes = ",".join(f"'{code}'" for code in lsoa_table.lsoa)
    response = requests.post(boundary_service, headers=request_headers, timeout=180, data={
        "where": f"LSOA21CD IN ({lsoa_codes})", "outFields": "LSOA21CD", "outSR": 4326,
        "maxAllowableOffset": 0.0002, "geometryPrecision": 5,  # simplify the outline so the file stays small
        "f": "geojson"})
    geojson = response.json()
    print("polygons", len(geojson["features"]))
    lsoa_by_code = lsoa_table.set_index("lsoa")
    for feature in geojson["features"]:
        code = feature["properties"]["LSOA21CD"]
        row = lsoa_by_code.loc[code]
        feature["properties"] = {
            "code": code, "lsoa": row["name"], "place": row.place,
            "imd": round(row.imd, 1),
            "inc": round(row.income_dep * 100, 1),  # income deprivation shown as a percentage
            "black": round(row.pct_black, 1), "noeng": round(row.pct_hh_no_english_adult, 1),
            "muslim": round(row.pct_muslim, 1), "minority": round(row.pct_minority, 1), "pop": int(row["pop"])}
    (raw_folder / "lsoa21_sheffield_wgs84.geojson").write_text(json.dumps(geojson), encoding="utf-8")
    def practice_from_directory(practice_code):
        """Ask the NHS organisation directory for (name, postcode, first address line)."""
        for attempt in range(3):
            try:
                url = f"https://directory.spineservices.nhs.uk/ORD/2-0-0/organisations/{practice_code}"
                organisation = requests.get(url, headers=request_headers, timeout=60).json()["Organisation"]
                location = organisation["GeoLoc"]["Location"]
                return organisation["Name"].title(), location.get("PostCode"), location.get("AddrLn1", "")
            except Exception:
                time.sleep(2)
        return None, None, None
    rows = []
    for practice_code in practice_table.index:
        name, postcode, address_line = practice_from_directory(practice_code)
        rows.append((practice_code, name, postcode, address_line))
    practices = pd.DataFrame(rows, columns=["code", "name", "postcode", "addr"]).set_index("code")
    print("practices with postcode:", int(practices.postcode.notna().sum()), "of", len(practices))
    postcodes = list(practices.postcode.dropna().unique())
    coordinates = {}
    for start in range(0, len(postcodes), 100):
        reply = requests.post("https://api.postcodes.io/postcodes", json={"postcodes": postcodes[start:start + 100]},
                              timeout=60).json()
        for item in reply["result"]:
            if item["result"]:
                coordinates[item["query"]] = (item["result"]["latitude"], item["result"]["longitude"])
    practices["lat"] = practices.postcode.map(lambda p: coordinates.get(p, (np.nan, np.nan))[0])
    practices["lon"] = practices.postcode.map(lambda p: coordinates.get(p, (np.nan, np.nan))[1])
    print("geocoded:", int(practices.lat.notna().sum()))
    def practice_indicator(indicator_id):
        """2024/25 values of one Fingertips indicator for Sheffield practices."""
        data = pd.read_csv(raw_folder / f"fingertips_{indicator_id}.csv")
        data = data[data["Parent Code"].eq("E38000146") & data["Time period"].eq("2024/25")]
        return data.drop_duplicates("Area Code").set_index("Area Code")
    age5 = practice_indicator(93926)
    age18_months = practice_indicator(93925)
    practices["cov"] = age5.Value.round(1)           # % with 2 MMR doses + booster at age 5
    practices["n"] = age5.Denominator                # children in that cohort
    practices["cov18"] = age18_months.Value.round(1) # % with 1 MMR dose by 18 months
    for column in ["income_dep", "pct_black", "pct_hh_no_english_adult"]:
        practices[column] = practice_table[column].round(2)
    practices["excluded"] = practices.n < 30         # too few children for a stable percentage
    practices.to_csv(results_folder / "map_practices.csv")
    lsoa_table.to_csv(results_folder / "map_lsoa_table.csv", index=False)
    print(practices.head(3).to_string())


def step_districts(project_folder, args):
    """Step 18 - Coverage by postcode district (S1, S2, S3, S4, ...).

A postcode district is the first part of a postcode (e.g. "S3" in "S3 7XX").
Each GP practice is assigned to the district of its own postcode and the
practices of a district are pooled:

    district coverage = sum of vaccinated children / sum of children
                        over all practices located in the district

All 74 practices are used (no minimum size), so this measures children
registered at practices *located* in the district, which can differ from
children *living* there (see the LSOA estimate in step 15).

It also builds the district polygons and a lookup "LSOA -> district" used by
the maps and the S3/S4 scripts. The district outlines come from the public
repository https://github.com/missinglink/uk-postcode-polygons (file
geojson/S.geojson, the "S" = Sheffield postcode area). Download that file
yourself and pass its path as the second argument.

Reads   results/map_practices.csv (step 14), data/raw/fingertips_93925/93926.csv,
        data/raw/lsoa21_sheffield_wgs84.geojson
Writes  results/district_summary.csv, data/raw/districts_sheffield.geojson,
        data/raw/lsoa_district.json"""
    district_polygons_file = pathlib.Path(args.postcode_polygons)
    raw_folder = project_folder / "data" / "raw"
    results_folder = project_folder / "results"
    practices = pd.read_csv(results_folder / "map_practices.csv", index_col=0)  # all 74 practices, no size filter
    practices["district"] = practices.postcode.str.extract(r"^(S\d+)")  # "S3 7XX" -> "S3"
    def practice_counts(indicator_id):
        """2024/25 vaccinated count and cohort size per practice."""
        data = pd.read_csv(raw_folder / f"fingertips_{indicator_id}.csv")
        data = data[data["Parent Code"].eq("E38000146") & data["Time period"].eq("2024/25")]
        return data.drop_duplicates("Area Code").set_index("Area Code")
    age5 = practice_counts(93926)           # 2 MMR doses + booster at age 5
    age18_months = practice_counts(93925)   # 1 MMR dose by 18 months
    practices["vacc5"], practices["n5"] = age5.Count, age5.Denominator
    practices["vacc18"], practices["n18"] = age18_months.Count, age18_months.Denominator
    rows = []
    for district, group in practices.groupby("district"):
        by_coverage = group.sort_values("cov")  # lowest coverage first
        rows.append({
            "district": district,
            "practices": len(group),
            "small_practices_lt30": int((group.n5 < 30).sum()),
            "children": int(group.n5.sum()),
            "not_fully_vaccinated": int((group.n5 - group.vacc5).sum()),
            "cov_2doses_booster_pct": round(group.vacc5.sum() / group.n5.sum() * 100, 1),
            "cov_1dose_18m_pct": round(group.vacc18.sum() / group.n18.sum() * 100, 1),
            "lowest_practice": by_coverage.iloc[0]["name"] + f" ({group['cov'].min():.0f}%)",
            "practice_list": "; ".join(f"{row['name']} ({row['cov']:.0f}%, n={int(row.n5)})"
                                       for _, row in by_coverage.iterrows())})
    summary = pd.DataFrame(rows)
    summary["sort"] = summary.district.str[1:].astype(int)  # S2 before S10
    summary = summary.sort_values("sort").drop(columns="sort")
    summary.to_csv(results_folder / "district_summary.csv", index=False)
    print(summary[["district", "practices", "small_practices_lt30", "children",
                   "cov_2doses_booster_pct", "cov_1dose_18m_pct"]].to_string(index=False))
    print("totals:", int(summary.practices.sum()), "practices,", int(summary.children.sum()), "children")
    district_polygons = gpd.GeoDataFrame.from_features(json.load(open(district_polygons_file))["features"], crs=4326)
    district_polygons["geometry"] = district_polygons.geometry.buffer(0)  # repair invalid shapes
    lsoas = gpd.GeoDataFrame.from_features(json.load(open(raw_folder / "lsoa21_sheffield_wgs84.geojson"))["features"],
                                           crs=4326)
    lsoas["geometry"] = lsoas.geometry.buffer(0)
    centre_points = lsoas.copy()
    centre_points["geometry"] = lsoas.geometry.representative_point()
    joined = gpd.sjoin(centre_points, district_polygons[["name", "geometry"]], how="left", predicate="within")
    lsoa_to_district = dict(zip(joined.code, joined["name"]))
    lsoas_per_district = joined.groupby("name").size()
    kept_districts = set(summary.district) | set(lsoas_per_district[lsoas_per_district >= 3].index)
    district_polygons = district_polygons[district_polygons["name"].isin(kept_districts)].copy()
    by_district = summary.set_index("district")
    features = []
    for _, polygon in district_polygons.iterrows():
        stats = by_district.loc[polygon["name"]] if polygon["name"] in by_district.index else None  # None = no practice
        properties = {
            "d": polygon["name"],
            "prac": int(stats.practices) if stats is not None else 0,
            "kids": int(stats.children) if stats is not None else 0,
            "nfv": int(stats.not_fully_vaccinated) if stats is not None else 0,
            "cov": float(stats.cov_2doses_booster_pct) if stats is not None else None,
            "cov18": float(stats.cov_1dose_18m_pct) if stats is not None else None,
            "low": stats.lowest_practice if stats is not None else "",
            "list": stats.practice_list if stats is not None else "",
            "nl": int(lsoas_per_district.get(polygon["name"], 0))}
        geometry = json.loads(gpd.GeoSeries([polygon.geometry]).to_json())["features"][0]["geometry"]
        features.append({"type": "Feature", "properties": properties, "geometry": geometry})
    (raw_folder / "districts_sheffield.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": features}), encoding="utf-8")
    (raw_folder / "lsoa_district.json").write_text(json.dumps(lsoa_to_district), encoding="utf-8")
    print("districts kept:", sorted(kept_districts, key=lambda name: int(name[1:])))
    print("LSOAs without a district:", sum(1 for value in lsoa_to_district.values() if not isinstance(value, str)))


STEPS = {
    "study1": step_study1,
    "study2": step_study2,
    "income": step_income,
    "map_data": step_map_data,
    "districts": step_districts,
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("project_folder", type=pathlib.Path)
    parser.add_argument("--only", nargs="+", choices=list(STEPS), help="run only these steps")
    parser.add_argument("--msoa-names", type=pathlib.Path, help="folder with msoa_names.csv")
    parser.add_argument("--postcode-polygons", type=pathlib.Path, help="path to S.geojson (postcode district polygons)")
    args = parser.parse_args()
    for name in args.only or STEPS:
        print("=== step", name)
        STEPS[name](args.project_folder, args)
