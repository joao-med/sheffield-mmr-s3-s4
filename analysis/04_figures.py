"""Figures and maps for the main report and the S3/S4 income figures.

Usage:  python 04_figures.py <project folder> [--only STEP ...]

Steps in this file (each one used to be a separate script; run in this order):
  figs                         Step 5 - Figures for Study 2: GP-practice coverage against catchment characteristics.
  maps                         Step 6 - First draft maps of Sheffield neighbourhoods (LSOAs).
  riskfigs                     Step 10 - Risk figures: how risk of not being fully vaccinated changes across catchment quintiles.
  maps                         Step 15 - Final maps: four static PNG maps and one interactive HTML map.
  cohorts_fig                  Step 17 - Figure: children of other school ages are also under-vaccinated.
  income_only_figs             Step 20 - Risk figures for income deprivation only (no ethnicity), for the S3/S4 summary.
"""
import argparse
import pathlib
import sys
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from statsmodels.stats.proportion import proportion_confint
import geopandas as gpd
import json
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests

matplotlib.use("Agg")  # draw figures to files, no window


def step_figs(project_folder, args):
    """Step 5 - Figures for Study 2: GP-practice coverage against catchment characteristics.

Reads  results/study2_practice_table.csv and results/study2_income_quintiles.csv (from step 4).
Writes results/study2_scatter.png and results/study2_quintiles.png.

MMR = measles, mumps, rubella vaccine. IMD = Index of Multiple Deprivation.
"Catchment" = the neighbourhoods (LSOAs) where a practice's patients live.
Only practices with at least 30 children in the age-5 cohort are drawn,
because the percentage of a smaller group is too unstable."""
    results_folder = project_folder / "results"
    practices = pd.read_csv(results_folder / "study2_practice_table.csv")
    practices = practices[practices.den2 >= 30].dropna(subset=["mmr2_booster", "income_dep"])
    characteristics = [
        ("income_dep", "Income deprivation score (IMD 2025, catchment-weighted)"),
        ("pct_black", "% Black residents in catchment"),
        ("pct_minority", "% non-White-British residents in catchment"),
    ]
    figure, axes = plt.subplots(1, 3, figsize=(15, 4.6), sharey=True)
    for axis, (column, x_label) in zip(axes, characteristics):
        # each bubble is a practice; its area is proportional to the number of children
        axis.scatter(practices[column], practices.mmr2_booster, s=practices.den2 / 2, alpha=.55,
                     color="#1f6fb4", edgecolor="w")
        # red line = straight-line fit, giving larger practices more weight (sqrt of children)
        slope_and_intercept = np.polyfit(practices[column], practices.mmr2_booster, 1, w=np.sqrt(practices.den2))
        x_values = np.linspace(practices[column].min(), practices[column].max(), 50)
        axis.plot(x_values, np.polyval(slope_and_intercept, x_values), color="#d62728")
        axis.axhline(95, color="gray", linewidth=.8, linestyle=":")  # 95% coverage target
        axis.set_xlabel(x_label, fontsize=8)
    axes[0].set_ylabel("% age 5 with 2 MMR doses + pre-school booster, 2024/25")
    plt.suptitle("Sheffield GP practices (n=%d with at least 30 children); bubble size = children in cohort"
                 % len(practices), fontsize=10)
    plt.tight_layout()
    plt.savefig(results_folder / "study2_scatter.png", dpi=200)
    quintiles = pd.read_csv(results_folder / "study2_income_quintiles.csv")
    figure, axis = plt.subplots(figsize=(6.5, 4))
    axis.bar(quintiles.q, quintiles["MMR2+booster %"], color="#1f6fb4")
    axis.axhline(95, color="gray", linestyle=":")
    axis.set_ylim(60, 100)
    for position, value in enumerate(quintiles["MMR2+booster %"]):
        axis.text(position, value + .5, f"{value:.0f}%", ha="center")
    axis.set_ylabel("% 2 MMR doses + booster, age 5")
    axis.set_title("By quintile of practice-catchment income deprivation", fontsize=9)
    axis.tick_params(axis="x", labelsize=7)
    plt.tight_layout()
    plt.savefig(results_folder / "study2_quintiles.png", dpi=200)


def step_draft_maps(project_folder, args):
    """Step 6 - First draft maps of Sheffield neighbourhoods (LSOAs).

Downloads the LSOA boundary polygons from the ONS Geoportal (ArcGIS service)
for Sheffield's LSOAs, saves them, and draws three maps:
income deprivation, % Black residents, % households with no English-speaking adult.
(The final, nicer maps are made by 15_maps.py; this one is the first version.)

Reads   results/study2_lsoa_table.csv (step 4)
Writes  data/raw/lsoa21_sheffield.geojson and results/study2_lsoa_maps.png"""
    raw_folder = project_folder / "data" / "raw"
    results_folder = project_folder / "results"
    lsoa_table = pd.read_csv(results_folder / "study2_lsoa_table.csv")
    boundary_service = ("https://services-eu1.arcgis.com/LofPdYS1FbUP0Hf1/arcgis/rest/services/"
                        "Lower_layer_Super_Output_Areas_December_2021_Boundaries_EW_BGC_V5__7203918579177758597/"
                        "FeatureServer/0/query")
    lsoa_codes = ",".join(f"'{code}'" for code in lsoa_table.lsoa)
    response = requests.post(boundary_service, timeout=180, data={
        "where": f"LSOA21CD IN ({lsoa_codes})",
        "outFields": "LSOA21CD",
        "outSR": 27700,  # 27700 = British National Grid (metres), a map projection for Great Britain
        "f": "geojson"})
    (raw_folder / "lsoa21_sheffield.geojson").write_text(response.text)
    geojson = json.loads((raw_folder / "lsoa21_sheffield.geojson").read_text())
    polygons = gpd.GeoDataFrame.from_features(geojson["features"])
    print(len(polygons), "LSOA polygons")
    polygons = polygons.merge(lsoa_table, left_on="LSOA21CD", right_on="lsoa")
    maps = [("income_dep", "Income deprivation score (IMD 2025)", "Reds"),
            ("pct_black", "% Black residents (Census 2021)", "Purples"),
            ("pct_hh_no_english_adult", "% households with no English-speaking adult", "Blues")]
    figure, axes = plt.subplots(1, 3, figsize=(16, 5.6))
    for axis, (column, title, colour_map) in zip(axes, maps):
        polygons.plot(column=column, cmap=colour_map, ax=axis, legend=True, linewidth=.1, edgecolor="grey",
                      legend_kwds={"shrink": .6})
        axis.set_title(title, fontsize=10)
        axis.axis("off")
    plt.tight_layout()
    plt.savefig(results_folder / "study2_lsoa_maps.png", dpi=200)


def step_riskfigs(project_folder, args):
    """Step 10 - Risk figures: how risk of not being fully vaccinated changes across catchment quintiles.

Figure 1 (risk_quintiles_2024.png): for the 2024/25 five-year-olds, risk of an
incomplete schedule in each quintile (fifth) of four catchment characteristics,
with the relative risk (RR) above each bar, compared with quintile 1.
Figure 2 (risk_allcohorts.png): the same comparison for four cohorts pooled
(2021/22-2024/25), only quintile 1 (blue) vs quintile 5 (red).

Reads   results/study2_risk_measures.csv (step 8), results/allchildren_risk_measures.csv (step 9)
Writes  results/risk_quintiles_2024.png, results/risk_allcohorts.png"""
    results_folder = project_folder / "results"
    characteristics = ["Income deprivation", "% Black", "% households no English adult", "% Muslim"]
    measures = pd.read_csv(results_folder / "study2_risk_measures.csv")
    measures = measures[measures.quintile != "excess"].copy()  # the "excess" rows are not quintiles
    measures["quintile"] = measures.quintile.astype(int)
    figure, axes = plt.subplots(1, 4, figsize=(15, 4), sharey=True)
    for axis, characteristic in zip(axes, characteristics):
        rows = measures[measures.exposure == characteristic].sort_values("quintile")
        axis.bar(rows.quintile, rows["risk_unvaccinated_%"], color=["#9ecae1"] * 4 + ["#d62728"])  # quintile 5 in red
        for quintile, risk, relative_risk in zip(rows.quintile, rows["risk_unvaccinated_%"], rows.RR_vs_Q1):
            label = f"{risk:.0f}%" + ("" if quintile == 1 else f"\nRR {relative_risk:.1f}")
            axis.text(quintile, risk + .6, label, ha="center", fontsize=8)
        axis.set_title(characteristic, fontsize=10)
        axis.set_xlabel("Quintile of practice catchment (1 = lowest)", fontsize=8)
        axis.set_ylim(0, 40)
    axes[0].set_ylabel("% of 5-year-olds without 2 MMR + booster")
    plt.suptitle("Risk of an incomplete schedule at age 5, Sheffield practices, 2024/25 (66 practices, 6,162 children)",
                 fontsize=10)
    plt.tight_layout()
    plt.savefig(results_folder / "risk_quintiles_2024.png", dpi=200)
    plt.close()
    pooled = pd.read_csv(results_folder / "allchildren_risk_measures.csv")
    pooled = pooled[pooled.quintile != "excess"].copy()
    pooled["quintile"] = pooled.quintile.astype(int)
    figure, axes = plt.subplots(1, 2, figsize=(13, 4), sharex=True)
    panel_titles = ["MMR1 by 18 months", "2 MMR doses + booster at age 5"]
    for axis, outcome, title in zip(axes, pooled.outcome.unique(), panel_titles):
        rows = pooled[pooled.outcome == outcome]
        for height, characteristic in enumerate(characteristics[::-1]):  # reversed so the first one is on top
            subset = rows[rows.exposure == characteristic]
            quintile_1 = subset[subset.quintile == 1].iloc[0]
            quintile_5 = subset[subset.quintile == 5].iloc[0]
            axis.plot([quintile_1["risk_%"], quintile_5["risk_%"]], [height, height], color="grey", linewidth=2)
            axis.scatter(quintile_1["risk_%"], height, color="#9ecae1", s=70, zorder=3)
            axis.scatter(quintile_5["risk_%"], height, color="#d62728", s=70, zorder=3)
            axis.text(quintile_5["risk_%"] + .8, height,
                      f"RR {quintile_5.RR:.1f} ({quintile_5.lo:.1f}-{quintile_5.hi:.1f})", va="center", fontsize=8)
        axis.set_yticks(range(4))
        axis.set_yticklabels(characteristics[::-1], fontsize=8)
        axis.set_title(title, fontsize=10)
        axis.set_xlim(0, 40)
        axis.set_xlabel("% of children not vaccinated (blue = quintile 1, red = quintile 5)", fontsize=8)
    plt.suptitle("Four cohorts pooled, 2021/22 to 2024/25 (67 practices): lowest versus highest catchment quintile",
                 fontsize=10)
    plt.tight_layout()
    plt.savefig(results_folder / "risk_allcohorts.png", dpi=200)


def step_maps(project_folder, args):
    """Step 15 - Final maps: four static PNG maps and one interactive HTML map.

Main idea: an estimate of MMR coverage for each LSOA (small neighbourhood).
  LSOA coverage estimate = average coverage of the GP practices where the
  LSOA's residents are registered, each practice weighted by the number of
  patients it has from that LSOA. Only practices with >= 30 children in the
  age-5 cohort are used. This assumes every practice affects all the LSOAs it
  serves equally (an "ecological" limitation: it describes areas, not children).

Also adds to each LSOA polygon (saved back to the GeoJSON file for the
interactive map): coverage estimates, postcode district, ethnic group counts,
% of residents aged 0-4, % of households with 5+ people and % of households
with dependent children (all Census 2021).

Reads   data/raw/lsoa21_sheffield_wgs84.geojson, lsoa_district.json, districts_sheffield.geojson,
        data/raw/gp_lsoa_all.csv, census_*.csv, results/map_practices.csv, map_lsoa_table.csv
        (steps 1, 2, 14, 18), analysis/map_template.html
Writes  report/figures/map_cov.png, map_inc.png, map_black.png, map_noeng.png,
        report/Sheffield_MMR_interactive_map.html, results/map_msoa_means.csv"""
    raw_folder = project_folder / "data" / "raw"
    results_folder = project_folder / "results"
    figures_folder = project_folder / "report" / "figures"
    geojson = json.loads((raw_folder / "lsoa21_sheffield_wgs84.geojson").read_text(encoding="utf-8"))
    practices = pd.read_csv(results_folder / "map_practices.csv", index_col=0)
    lsoa_table = pd.read_csv(results_folder / "map_lsoa_table.csv").set_index("lsoa")
    patients = pd.read_csv(raw_folder / "gp_lsoa_all.csv")
    patients = patients[patients.LSOA_CODE.isin(lsoa_table.index) & patients.PRACTICE_CODE.isin(practices.index)]
    large_practices = practices[practices.n >= 30]  # n = children in the age-5 cohort
    def lsoa_estimate(coverage_column):
        """Patient-weighted mean of the practices' coverage, for each LSOA."""
        rows = patients[patients.PRACTICE_CODE.isin(large_practices.index)].copy()
        rows["practice_coverage"] = rows.PRACTICE_CODE.map(large_practices[coverage_column])
        return rows.groupby("LSOA_CODE").apply(
            lambda group: np.average(group.practice_coverage, weights=group.NUMBER_OF_PATIENTS), include_groups=False)
    coverage_age5 = lsoa_estimate("cov")        # 2 MMR doses + booster at age 5
    coverage_18_months = lsoa_estimate("cov18")  # 1 MMR dose by 18 months
    ethnic_counts = pd.read_csv(raw_folder / "census_ethnic.csv")
    ethnic_counts = ethnic_counts.pivot_table(index="GEOGRAPHY_CODE", columns="C2021_ETH_20_NAME",
                                              values="OBS_VALUE", aggfunc="first")
    black_group = "Black, Black British, Black Welsh, Caribbean or African"
    asian_group = "Asian, Asian British or Asian Welsh"
    ethnic_groups = pd.DataFrame({
        "wb": ethnic_counts["White: English, Welsh, Scottish, Northern Irish or British"],  # White British
        "ow": (ethnic_counts["White: Irish"] + ethnic_counts["White: Gypsy or Irish Traveller"]
               + ethnic_counts["White: Roma"] + ethnic_counts["White: Other White"]),        # Other White
        "pk": ethnic_counts[asian_group + ": Pakistani"],
        "bd": ethnic_counts[asian_group + ": Bangladeshi"],
        "oa": (ethnic_counts[asian_group + ": Indian"] + ethnic_counts[asian_group + ": Chinese"]
               + ethnic_counts[asian_group + ": Other Asian"]),                              # Other Asian
        "bk": ethnic_counts[black_group],
        "mx": ethnic_counts["Mixed or Multiple ethnic groups"],
        "ar": ethnic_counts["Other ethnic group"]})                                          # includes Arab
    assert (ethnic_groups.sum(axis=1) == ethnic_counts["Total: All usual residents"]).all(), \
        "ethnic groups do not add up to the total"
    def census_counts(table_name):
        """Census table as counts: one row per LSOA, one column per category."""
        data = pd.read_csv(raw_folder / f"census_{table_name}.csv")
        category_column = [c for c in data.columns if c.startswith("C2021") and c.endswith("NAME")][0]
        return data.pivot_table(index="GEOGRAPHY_CODE", columns=category_column, values="OBS_VALUE", aggfunc="first")
    age_counts = census_counts("age5")
    household_size = census_counts("hhsize")
    household_composition = census_counts("hhcomp")
    pct_aged_0_to_4 = age_counts["Aged 4 years and under"] / age_counts["Total"] * 100
    pct_households_5_plus = (household_size["5 people in household"] + household_size["6 people in household"]
                             + household_size["7 people in household"]
                             + household_size["8 or more people in household"]) / household_size["Total: All households"] * 100
    pct_households_with_dependent_children = (
        household_composition["Single family household: Married or civil partnership couple: Dependent children"]
        + household_composition["Single family household: Cohabiting couple family: With dependent children"]
        + household_composition["Single family household: Lone parent family: With dependent children"]
        + household_composition["Other household types: With dependent children"]
    ) / household_composition["Total: All households"] * 100
    lsoa_to_district = json.loads((raw_folder / "lsoa_district.json").read_text(encoding="utf-8"))
    for feature in geojson["features"]:
        code = feature["properties"]["code"]
        properties = feature["properties"]
        properties["cov"] = round(float(coverage_age5.get(code, np.nan)), 1)
        properties["cov18"] = round(float(coverage_18_months.get(code, np.nan)), 1)
        properties["dist"] = lsoa_to_district.get(code, "")
        properties["eth"] = [int(x) for x in ethnic_groups.loc[code].values]
        properties["k04"] = round(float(pct_aged_0_to_4[code]), 1)
        properties["hh5"] = round(float(pct_households_5_plus[code]), 1)
        properties["dk"] = round(float(pct_households_with_dependent_children[code]), 1)
    (raw_folder / "lsoa21_sheffield_wgs84.geojson").write_text(json.dumps(geojson), encoding="utf-8")
    lsoas = gpd.GeoDataFrame.from_features(geojson["features"], crs=4326)
    lsoas["msoa"] = lsoas.lsoa.str[:-1]
    lsoas["geometry"] = lsoas.geometry.buffer(0)  # simplified outlines can have slivers; repair before merging
    print("LSOAs with coverage estimate:", int(lsoas["cov"].notna().sum()), "of", len(lsoas),
          "| range", lsoas["cov"].min(), lsoas["cov"].max())
    msoas = lsoas.dissolve(by="msoa", aggfunc={"place": "first", "cov": "mean", "inc": "mean",
                                               "black": "mean", "noeng": "mean"})
    msoas["label_point"] = msoas.geometry.representative_point()
    msoas[["place", "cov", "inc", "black", "noeng"]].round(1).to_csv(results_folder / "map_msoa_means.csv")
    maps = {
        "cov": ("Two MMR doses + booster at age 5, 2024/25 (%)", "RdYlGn",
                "% of 5-year-olds (estimate from practices serving each LSOA)", True),
        "inc": ("Income deprivation score x100 (IMD 2025 income domain)", "Reds", "income deprivation score x100", False),
        "black": ("Black residents (% of residents, Census 2021)", "Purples", "% Black residents", False),
        "noeng": ("Households with no English-speaking adult (%, Census 2021)", "Blues", "% households", False)}
    coverage_colours = ["#a50026", "#f46d43", "#fee08b", "#a6d96a", "#006837"]
    coverage_breaks = [0, 70, 80, 90, 95, 100]
    coverage_labels = ["under 70", "70 to under 80", "80 to under 90", "90 to under 95", "95 or more (target met)"]
    def coverage_class_colours(values):
        """Colour of the class each coverage value falls in (NaN falls in the lowest class)."""
        return [coverage_colours[min(int(np.digitize(x, coverage_breaks[1:-1])), 4)] for x in values]
    def draw_static_map(metric):
        title, colour_map, legend_label, low_is_bad = maps[metric]
        figure, axis = plt.subplots(figsize=(13, 6.2) if metric == "cov" else (10.5, 6.2))
        if metric == "cov":
            lsoas.plot(ax=axis, color=coverage_class_colours(lsoas["cov"]), linewidth=.15, edgecolor="#777")
            handles = [Patch(fc=colour, ec="#555", label=label) for colour, label in zip(coverage_colours, coverage_labels)]
            handles.append(Line2D([], [], marker="o", linestyle="", mfc="none", mec="k", ms=8,
                                  label="GP practice (size = children in cohort)"))
            axis.legend(handles=handles, loc="upper center", ncol=6, fontsize=8.5, title_fontsize=8.5, frameon=False,
                        bbox_to_anchor=(.5, -.01),
                        title="% of 5-year-olds with two MMR doses + booster (estimate from practices serving each LSOA); "
                              "fixed classes, 95% is the target")
        else:
            lsoas.plot(column=metric, cmap=colour_map, ax=axis, linewidth=.15, edgecolor="#777", legend=True,
                       legend_kwds={"shrink": .6, "label": legend_label}, missing_kwds={"color": "#ddd"})
        axis.set_aspect(1 / np.cos(np.radians(53.4)))  # correct for latitude so shapes are not stretched
        axis.axis("off")
        axis.set_title(title, fontsize=12)
        # Zoom to the urban core of the city, where the gradient is; the sides leave room for labels
        x_min, x_max, y_min, y_max = -1.60, -1.30, 53.32, 53.47
        axis.set_xlim(x_min - (.12 if metric == "cov" else 0), x_max + .13)
        axis.set_ylim(y_min, y_max)

        def label_column(items, x_position, colour):
            """Labels stacked in a column and joined to their points by a line, so none overlap."""
            items = sorted(items, key=lambda item: -item[2])  # north to south
            y_positions = np.linspace(y_max - .012, y_min + .02, len(items))
            for (text, x, y), label_y in zip(items, y_positions):
                axis.annotate(text, (x, y), xytext=(x_position, label_y), fontsize=7.8, color=colour, va="center",
                              arrowprops=dict(arrowstyle="-", color=colour, linewidth=.6),
                              bbox=dict(boxstyle="round,pad=.2", fc="white", ec=colour, linewidth=.5))

        extreme = msoas.sort_values(metric, ascending=low_is_bad).head(8)  # the 8 worst neighbourhoods
        label_column([(f"{row.place} ({row[metric]:.0f}{'' if metric == 'inc' else '%'})",
                       row.label_point.x, row.label_point.y) for _, row in extreme.iterrows()], x_max + .005, "k")

        if metric == "cov":
            shown = practices[practices.n >= 30]
            axis.scatter(shown.lon, shown.lat, s=shown.n / 3, c="none", edgecolors="k", linewidths=.7)
            lowest = shown.sort_values("cov").head(5)  # the 5 practices with the lowest coverage, labelled on the left
            for position, (_, row) in enumerate(lowest.iterrows()):
                axis.annotate(f"{row['name'][:30]}\n{row['cov']:.0f}% ({int(row.n)} children)", (row.lon, row.lat),
                              xytext=(x_min - .115, 53.44 - .028 * position), fontsize=7.2, color="#7a0000", va="center",
                              arrowprops=dict(arrowstyle="-", color="#7a0000", linewidth=.6),
                              bbox=dict(boxstyle="round,pad=.2", fc="white", ec="#7a0000", linewidth=.5))
        note = ("Right: the 8 neighbourhoods (MSOA) with the " + ("lowest" if low_is_bad else "highest") + " mean value. "
                + ("Left, red: the 5 practices with the lowest coverage. " if metric == "cov" else "")
                + "Map shows the urban core; the interactive map covers the whole city.")
        axis.text(0.0, -0.14 if metric == "cov" else -0.04, note, fontsize=7.5, transform=axis.transAxes)
        figure.tight_layout()
        figure.savefig(figures_folder / f"map_{metric}.png", dpi=190, bbox_inches="tight")
        plt.close(figure)
    for metric in maps:
        draw_static_map(metric)
    def quintile_breaks(column):
        """Class limits that put a fifth of the LSOAs in each class."""
        values = lsoas[column].dropna().values
        return [float(np.round(x, 1)) for x in np.quantile(values, [0, .2, .4, .6, .8, 1])]
    palettes = {"cov": coverage_colours,
                "inc": ["#fee5d9", "#fcae91", "#fb6a4a", "#de2d26", "#a50f15"],
                "black": ["#f2f0f7", "#cbc9e2", "#9e9ac8", "#756bb1", "#54278f"],
                "noeng": ["#eff3ff", "#bdd7e7", "#6baed6", "#3182bd", "#08519c"]}
    map_settings = {metric: {"title": maps[metric][0], "breaks": quintile_breaks(metric), "pal": palettes[metric]}
                    for metric in maps}
    extra_layers = {
        "k04": ("Residents aged 0 to 4 (% of residents, Census 2021)", ["#fff5eb", "#fdd0a2", "#fdae6b", "#f16913", "#a63603"]),
        "hh5": ("Households with 5 or more people (%, Census 2021)", ["#f6f1e7", "#e6d3a3", "#d4a959", "#b97b2b", "#7a4a12"]),
        "dk": ("Households with dependent children (%, Census 2021)", ["#f0f9e8", "#bae4bc", "#7bccc4", "#43a2ca", "#0868ac"])}
    for metric, (title, palette) in extra_layers.items():
        map_settings[metric] = {"title": title, "breaks": quintile_breaks(metric), "pal": palette}
    map_settings["cov"]["breaks"] = coverage_breaks
    map_settings["cov"]["labels"] = coverage_labels
    map_settings["dist"] = {"title": "Postcode district (S1, S2, ...): two MMR doses + booster, practices pooled (%)",
                            "breaks": coverage_breaks, "pal": coverage_colours, "labels": coverage_labels}
    practice_points = [{"c": code, "n": row["name"], "pc": row.postcode, "lat": row.lat, "lon": row.lon,
                        "cov": None if pd.isna(row["cov"]) else row["cov"],
                        "cov18": None if pd.isna(row.cov18) else row.cov18,
                        "den": None if pd.isna(row.n) else int(row.n),
                        "inc": row.income_dep, "black": row.pct_black, "noeng": row.pct_hh_no_english_adult}
                       for code, row in practices.iterrows()]
    place_labels = [{"p": row.place, "lat": row.label_point.y, "lon": row.label_point.x} for _, row in msoas.iterrows()]
    page = (project_folder / "analysis" / "map_template.html").read_text(encoding="utf-8")
    page = (page.replace("__GEO__", json.dumps(geojson)).replace("__CFG__", json.dumps(map_settings))
            .replace("__PRAC__", json.dumps(practice_points)).replace("__LAB__", json.dumps(place_labels))
            .replace("__DIST__", (raw_folder / "districts_sheffield.geojson").read_text(encoding="utf-8")))
    (project_folder / "report" / "Sheffield_MMR_interactive_map.html").write_text(page, encoding="utf-8")
    print("html bytes", len(page))


def step_cohorts_fig(project_folder, args):
    """Step 17 - Figure: children of other school ages are also under-vaccinated.

Left panel : % of each Sheffield cohort without two MMR doses by age 5,
             cohort by cohort (2013/14 to 2024/25). The shaded years are the
             12 cohorts stacked into "children aged about 5-16 today".
             2015/16 is marked because the figure is unusual that year (see
             step 12, "anomaly").
Right panel: GP-practice level, four cohorts pooled (67 practices): % not
             fully vaccinated with a Wilson 95% confidence interval.
             Counts below were taken from the pooled practice tables (steps 9 and 11):
             one dose by 18 months -> 2,662 of 22,928 children;
             two doses + booster at age 5 -> 4,107 of 25,613 children.

Reads   results/allchildren_la_cohorts.csv (step 9)
Writes  report/figures/cohorts_other_ages.png"""
    results_folder = project_folder / "results"
    figures_folder = project_folder / "report" / "figures"
    cohorts = pd.read_csv(results_folder / "allchildren_la_cohorts.csv", index_col=0)
    cohorts["pct"] = cohorts.incomplete / cohorts.Denominator * 100
    figure, axes = plt.subplots(1, 2, figsize=(13, 4.6), gridspec_kw={"width_ratios": [2.3, 1]})
    positions = np.arange(len(cohorts))
    first = list(cohorts.index).index("2013/14")
    last = list(cohorts.index).index("2024/25")
    axes[0].axvspan(first - .5, last + .5, color="#eef3fa")  # shaded = cohorts counted as "children aged 5-16"
    axes[0].plot(positions, cohorts.pct, "o-", color="#c0392b")
    axes[0].set_ylabel("% without two MMR doses by age 5")
    axes[0].set_ylim(0, 18)
    axes[0].set_xticks(positions)
    axes[0].set_xticklabels(cohorts.index, rotation=60, fontsize=8)
    axes[0].set_title("Sheffield, cohort by cohort (local authority)", fontsize=10)
    axes[0].annotate("2015/16: after the\n2013 campaign", (list(cohorts.index).index("2015/16"), cohorts.pct["2015/16"]),
                     xytext=(6.6, 5.3), fontsize=8, arrowprops=dict(arrowstyle="-", linewidth=.6))
    shaded = cohorts.loc["2013/14":"2024/25"]
    axes[0].text(first, 16.8,
                 f"Shaded: 12 cohorts, {int(shaded.Denominator.sum()):,} children,\n"
                 f"{int(shaded.incomplete.sum()):,} ({shaded.incomplete.sum() / shaded.Denominator.sum() * 100:.1f}%) "
                 "without two doses", fontsize=8.5, va="top")
    pooled_counts = [("One dose by 18 months", 2662, 22928), ("Two doses + booster\nat age 5", 4107, 25613)]
    for row, (label, events, total) in enumerate(pooled_counts):
        percent = events / total * 100
        low, high = proportion_confint(events, total, method="wilson")  # 95% confidence interval for a proportion
        axes[1].errorbar(percent, 1 - row, xerr=[[percent - low * 100], [high * 100 - percent]],
                         fmt="o", color="#1f4e79", capsize=4)
        axes[1].text(percent, 1 - row + .17, f"{percent:.1f}% ({events:,} of {total:,})", ha="center", fontsize=8.5)
    axes[1].set_yticks([1, 0])
    axes[1].set_yticklabels([label for label, _, _ in pooled_counts], fontsize=9)
    axes[1].set_ylim(-.6, 1.6)
    axes[1].set_xlim(8, 20)
    axes[1].set_xlabel("% not fully vaccinated (95% CI)")
    axes[1].set_title("67 practices, four cohorts pooled", fontsize=10)
    figure.tight_layout()
    figure.savefig(figures_folder / "cohorts_other_ages.png", dpi=190)
    print(shaded.Denominator.sum(), shaded.incomplete.sum())


def step_income_only_figs(project_folder, args):
    """Step 20 - Risk figures for income deprivation only (no ethnicity), for the S3/S4 summary.

Takes the numbers already computed in step 11 (results/risk_measures_full.csv)
and draws, for each of the three cohort sets, two panels:
  left : risk of not being vaccinated in each quintile (fifth) of practices by
         income deprivation of their catchment, with the risk difference
         (RD, percentage points) between quintile 5 and quintile 1;
  right: relative risk (RR) of each quintile versus quintile 1 on a log scale,
         with the trend per one-quintile step.
Nothing is re-estimated here.

Reads   results/risk_measures_full.csv (step 11)
Writes  report/figures/s3s4_income_age5_2024.png, s3s4_income_pooled_18m.png, s3s4_income_pooled_age5.png"""
    results_folder = project_folder / "results"
    figures_folder = project_folder / "report" / "figures"
    measures = pd.read_csv(results_folder / "risk_measures_full.csv")
    measures = measures[measures.exposure == "Income deprivation"]
    titles = {"age5_2024": "Two MMR doses + booster at age 5, 2024/25 cohort",
              "pooled_18m": "One MMR dose by 18 months, four cohorts pooled (2021/22-2024/25)",
              "pooled_age5": "Two MMR doses + booster at age 5, four cohorts pooled (2021/22-2024/25)"}
    for cohort_set, title in titles.items():
        rows = measures[measures.cohort_set == cohort_set].set_index("quintile")
        figure, axes = plt.subplots(1, 2, figsize=(9, 3.8))

        # Left: risk per quintile
        axes[0].errorbar(rows.index, rows.risk_pct, yerr=[rows.risk_pct - rows.risk_lo, rows.risk_hi - rows.risk_pct],
                         fmt="o", color="#1f4e79", capsize=3)
        axes[0].set_ylim(0, 45)
        axes[0].set_ylabel("Not vaccinated, % (95% CI)")
        axes[0].text(.03, .96, f"RD Q5 vs Q1: {rows.RD_pp[5]:.1f} pp ({rows.RD_lo[5]:.1f} to {rows.RD_hi[5]:.1f})",
                     transform=axes[0].transAxes, fontsize=8, va="top")

        # Right: relative risk per quintile versus quintile 1 (quintile 1 itself is the reference, so it is skipped)
        versus_q1 = rows.iloc[1:]
        axes[1].errorbar(versus_q1.index, versus_q1.RR, yerr=[versus_q1.RR - versus_q1.RR_lo, versus_q1.RR_hi - versus_q1.RR],
                         fmt="s", color="#9c2b2b", capsize=3)
        axes[1].axhline(1, color="grey", linestyle="--", linewidth=1)
        axes[1].set_yscale("log")
        axes[1].set_yticks([.5, 1, 2, 4, 8])
        axes[1].set_yticklabels(["0.5", "1", "2", "4", "8"])
        axes[1].set_ylim(.4, 10)
        axes[1].set_xlim(.6, 5.4)
        axes[1].set_ylabel("Relative risk vs Q1 (95% CI, log scale)")
        for quintile, row in versus_q1.iterrows():
            axes[1].text(quintile, row.RR_hi * 1.12, f"{row.RR:.1f}\n({row.RR_lo:.1f}-{row.RR_hi:.1f})",
                         ha="center", fontsize=7)
        axes[1].text(.03, .96, f"per quintile step: RR {rows.trend_RR_per_quintile.iloc[0]:.2f} "
                               f"({rows.trend_lo.iloc[0]:.2f}-{rows.trend_hi.iloc[0]:.2f}), p <0.001",
                     transform=axes[1].transAxes, fontsize=8, va="top")  # p < 0.001 in all three sets (see step 11 output)

        for axis in axes:
            axis.set_xticks(range(1, 6))
            axis.set_xlabel("Income deprivation quintile of practice catchment (1 = least deprived)", fontsize=8)
        figure.suptitle(f"{title}\n{int(rows.practices.sum())} practices, {int(rows.children.sum()):,} children", fontsize=9.5)
        figure.tight_layout()
        figure.savefig(figures_folder / f"s3s4_income_{cohort_set}.png", dpi=170)
        plt.close(figure)


STEPS = {
    "figs": step_figs,
    "draft_maps": step_draft_maps,
    "riskfigs": step_riskfigs,
    "maps": step_maps,
    "cohorts_fig": step_cohorts_fig,
    "income_only_figs": step_income_only_figs,
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("project_folder", type=pathlib.Path)
    parser.add_argument("--only", nargs="+", choices=list(STEPS), help="run only these steps")
    args = parser.parse_args()
    for name in args.only or STEPS:
        print("=== step", name)
        STEPS[name](args.project_folder, args)
