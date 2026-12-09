"""Postcode districts S3 and S4: summary figures, exploratory figures, heterogeneity, maps.

Usage:  python 05_s3s4.py <project folder> [--only STEP ...]

Steps in this file (each one used to be a separate script; run in this order):
  s3s4                         Step 19 - Summary figures and numbers for postcode districts S3 and S4.
  s3s4_practices_ethnicity     Step 21 - Exploratory figures for S3 and S4: map, practices, ethnic mix, other characteristics.
  heterogeneity                Step 22 - Same deprivation, different populations (heterogeneity among the poorest areas).
  maps_s3s4                    Step 23 - Two maps for postcode districts S3 and S4.
"""
import argparse
import pathlib
import sys
from matplotlib.lines import Line2D
from matplotlib.patches import ConnectionPatch, Patch
from matplotlib.patches import Patch
from matplotlib.patches import Patch, Wedge
from shapely import affinity
from statsmodels.stats.proportion import proportion_confint
import geopandas as gpd
import json
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

matplotlib.use("Agg")  # draw figures to files, no window


def step_s3s4(project_folder, args):
    """Step 19 - Summary figures and numbers for postcode districts S3 and S4.

General view : S3 and S4 compared with Sheffield as a whole (coverage by
               district, ethnic mix, household context).
Specific view: the practices located in S3/S4 and the LSOAs (small
               neighbourhoods) inside S3/S4.

Important definitions
  - Sheffield (the "city" line) = all children registered at Sheffield practices.
  - "Profile" numbers (ethnic mix, deprivation, households) are averages over
    the LSOAs of a district, each LSOA weighted by its population (Census 2021;
    deprivation from IMD 2025, the English Indices of Multiple Deprivation).
  - LSOA coverage estimate: average coverage of the practices where the LSOA's
    residents are registered, weighted by patients (practices with >= 30
    children only). It is an area-level estimate, not measured on children.
  - Households with 5+ people is a proxy for crowded homes.

This script only reads: it writes only files whose names start with s3s4_.

Reads   results/map_practices.csv, map_lsoa_table.csv, district_summary.csv,
        data/raw/gp_lsoa_all.csv, census_hhsize.csv, census_hhcomp.csv,
        lsoa_district.json, lsoa21_sheffield_wgs84.geojson
Writes  report/figures/s3s4_{districts,ethnic_mix,households,practices,lsoa_scatter,maps}.png,
        results/s3s4_profile.csv, s3s4_practices.csv, s3s4_numbers.json"""
    raw_folder = project_folder / "data" / "raw"
    results_folder = project_folder / "results"
    figures_folder = project_folder / "report" / "figures"
    practices = pd.read_csv(results_folder / "map_practices.csv", index_col=0)
    practices["district"] = practices.postcode.str.extract(r"^(S\d+)")[0]
    lsoa_table = pd.read_csv(results_folder / "map_lsoa_table.csv").set_index("lsoa")
    def household_percentage(file_name, category_column, category_codes):
        """% of households in the listed categories. Code "0" is the total of all households."""
        counts = pd.read_csv(raw_folder / file_name, dtype={category_column + "_CODE": str})
        counts = counts.pivot_table(index="GEOGRAPHY_CODE", columns=category_column + "_CODE",
                                    values="OBS_VALUE", aggfunc="first")
        return 100 * counts[category_codes].sum(axis=1) / counts["0"]
    lsoa_table["pct_hh_5plus"] = household_percentage("census_hhsize.csv", "C2021_HHSIZE_10", ["_5", "_6", "_7", "_8"])
    lsoa_table["pct_hh_dep_children"] = household_percentage("census_hhcomp.csv", "C2021_HHCOMP_15", ["_5", "_8", "_10", "_13"])
    lsoa_table["district"] = pd.Series(json.load(open(raw_folder / "lsoa_district.json")))
    districts = pd.read_csv(results_folder / "district_summary.csv")
    patients = pd.read_csv(raw_folder / "gp_lsoa_all.csv")
    patients = patients[patients.LSOA_CODE.isin(lsoa_table.index) & patients.PRACTICE_CODE.isin(practices.index)]
    large_practices = practices[practices.n >= 30]
    def lsoa_estimate(coverage_column):
        rows = patients[patients.PRACTICE_CODE.isin(large_practices.index)].copy()
        rows["practice_coverage"] = rows.PRACTICE_CODE.map(large_practices[coverage_column])
        return rows.groupby("LSOA_CODE").apply(
            lambda group: np.average(group.practice_coverage, weights=group.NUMBER_OF_PATIENTS), include_groups=False)
    lsoa_table["cov5"] = lsoa_estimate("cov")       # 2 doses + booster at age 5
    lsoa_table["cov18"] = lsoa_estimate("cov18")    # 1 dose by 18 months
    in_s3_s4 = lsoa_table.district.isin(["S3", "S4"])
    RED, BLUE, GREY = "#c0392b", "#2c7fb8", "#bbbbbb"
    city_not_vaccinated_share = districts.not_fully_vaccinated.sum() / districts.children.sum()
    city_coverage = 100 * (1 - city_not_vaccinated_share)
    figure, axis = plt.subplots(figsize=(9, 4.2))
    sorted_districts = districts.sort_values("cov_2doses_booster_pct")
    axis.bar(sorted_districts.district, sorted_districts.cov_2doses_booster_pct,
             color=[RED if d in ("S3", "S4") else GREY for d in sorted_districts.district])
    axis.axhline(city_coverage, color="k", linestyle="--", linewidth=1)
    axis.text(0, city_coverage + 1, f"Sheffield {city_coverage:.0f}%", fontsize=9)
    axis.axhline(95, color=BLUE, linestyle=":", linewidth=1)
    axis.text(0, 96, "95% target", fontsize=9, color=BLUE)
    axis.set_ylabel("2 MMR doses + booster at age 5 (%)")
    axis.set_title("Coverage by postcode district, 2024/25")
    axis.set_ylim(50, 100)
    plt.tight_layout()
    plt.savefig(figures_folder / "s3s4_districts.png", dpi=150)
    plt.close()
    def population_profile(lsoas):
        """Average of each characteristic over LSOAs, weighted by LSOA population."""
        def average(column):
            return np.average(lsoas[column], weights=lsoas["pop"])
        return pd.Series({
            "income deprivation": average("income_dep"),
            "% White British": average("pct_white_british"), "% Pakistani": average("pct_pakistani"),
            "% Bangladeshi": average("pct_bangladeshi"), "% Black": average("pct_black"),
            "% Roma/Traveller": average("pct_roma_traveller"), "% Other White": average("pct_other_white"),
            "% Arab": average("pct_arab"),
            "% no English-speaking adult (hh)": average("pct_hh_no_english_adult"),
            "% social rent": average("pct_social_rent"),
            "% households with 5+ people": average("pct_hh_5plus"),
            "% households with dependent children": average("pct_hh_dep_children")})
    profile = pd.DataFrame({"S3": population_profile(lsoa_table[lsoa_table.district == "S3"]),
                            "S4": population_profile(lsoa_table[lsoa_table.district == "S4"]),
                            "Sheffield": population_profile(lsoa_table)}).round(2)
    profile.loc["income deprivation"] = profile.loc["income deprivation"].round(3)
    profile.to_csv(results_folder / "s3s4_profile.csv")
    ethnic_rows = ["% White British", "% Pakistani", "% Bangladeshi", "% Black", "% Roma/Traveller", "% Other White", "% Arab"]
    ethnic_mix = profile.loc[ethnic_rows].T
    ethnic_mix["Other / not listed"] = 100 - ethnic_mix.sum(axis=1)
    colours = ["#999999", "#2c7fb8", "#41b6c4", "#d95f0e", "#8856a7", "#f2c14e", "#7fbf7b", "#dddddd"]
    axis = ethnic_mix.plot.barh(stacked=True, figsize=(9, 3.2), color=colours, width=.7)
    axis.set_xlabel("% of residents (Census 2021)")
    axis.set_title("Ethnic composition: S3, S4, Sheffield")
    axis.legend(bbox_to_anchor=(1, 1), fontsize=8, frameon=False)
    axis.invert_yaxis()
    plt.tight_layout()
    plt.savefig(figures_folder / "s3s4_ethnic_mix.png", dpi=150)
    plt.close()
    household_rows = profile.loc[["% households with 5+ people", "% households with dependent children", "% social rent"]].T
    axis = household_rows.T.plot.bar(figsize=(8, 3.6), color=[RED, "#e6a23c", GREY], width=.75, rot=0)
    axis.set_ylabel("% of households (Census 2021)")
    axis.set_title("Household context: crowding proxy and dependent children")
    axis.legend(frameon=False, fontsize=8)
    plt.tight_layout()
    plt.savefig(figures_folder / "s3s4_households.png", dpi=150)
    plt.close()
    s3_s4_practices = practices[practices.district.isin(["S3", "S4"])].sort_values("cov")
    figure, axis = plt.subplots(figsize=(9, 4))
    height = np.arange(len(s3_s4_practices))
    axis.hlines(height, s3_s4_practices["cov"], s3_s4_practices.cov18, color=GREY, linewidth=3)  # line = dose gap
    axis.scatter(s3_s4_practices.cov18, height, c=BLUE, s=60, label="1 dose by 18 months", zorder=3)
    axis.scatter(s3_s4_practices["cov"], height, c=RED, s=60, label="2 doses + booster at 5y", zorder=3)
    axis.axvline(city_coverage, color="k", linestyle="--", linewidth=1)
    axis.axvline(95, color=BLUE, linestyle=":", linewidth=1)
    axis.set_yticks(height)
    axis.set_yticklabels([f"{row['name']} ({row.postcode.split()[0]}, n={int(row.n)})"
                          for _, row in s3_s4_practices.iterrows()], fontsize=8)
    axis.set_xlabel("Coverage (%)")
    axis.set_title("S3/S4 practices, 2024/25")
    axis.legend(fontsize=8, loc="upper left")
    plt.tight_layout()
    plt.savefig(figures_folder / "s3s4_practices.png", dpi=150)
    plt.close()
    practice_summary = s3_s4_practices.assign(
        gap_dose=(s3_s4_practices.cov18 - s3_s4_practices["cov"]).round(1),       # points lost between 18 months and age 5
        gap_vs_city=(s3_s4_practices["cov"] - city_coverage).round(1))             # points below (-) Sheffield
    practice_summary[["name", "postcode", "n", "cov18", "cov", "gap_dose", "gap_vs_city",
                      "income_dep", "pct_black", "pct_hh_no_english_adult"]].to_csv(results_folder / "s3s4_practices.csv")
    s3_s4_lsoas = lsoa_table[in_s3_s4].dropna(subset=["cov5"])
    figure, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for axis, (column, x_label) in zip(axes, [("pct_minority", "% minority ethnic (LSOA)"),
                                              ("income_dep", "income deprivation score")]):
        # point colour shows the other variable, so both can be seen at once
        colour_by = s3_s4_lsoas.pct_hh_no_english_adult if column == "pct_minority" else s3_s4_lsoas.pct_minority
        points = axis.scatter(s3_s4_lsoas[column], s3_s4_lsoas.cov5, c=colour_by, s=s3_s4_lsoas["pop"] / 30,
                              cmap="viridis", edgecolor="k", linewidth=.3)
        axis.set_xlabel(x_label)
        axis.axhline(city_coverage, color="k", linestyle="--", linewidth=1)
        plt.colorbar(points, ax=axis, label="% hh no English adult" if column == "pct_minority" else "% minority")
    axes[0].set_ylabel("Estimated coverage at 5y (%)")
    figure.suptitle("S3/S4 neighbourhoods (bubble = population); estimates come from practices, not from children",
                    fontsize=10)
    plt.tight_layout()
    plt.savefig(figures_folder / "s3s4_lsoa_scatter.png", dpi=150)
    plt.close()
    polygons = gpd.GeoDataFrame.from_features(json.load(open(raw_folder / "lsoa21_sheffield_wgs84.geojson"))["features"],
                                              crs=4326)
    polygons["geometry"] = polygons.geometry.buffer(0)
    polygons = polygons[["code", "geometry"]].merge(lsoa_table[["district", "cov5", "pct_minority", "income_dep"]],
                                                    left_on="code", right_index=True)
    polygons_s3_s4 = polygons[polygons.district.isin(["S3", "S4"])]
    figure, axes = plt.subplots(1, 3, figsize=(13, 4.5))
    for axis, (column, title, colour_map) in zip(axes, [("cov5", "Estimated coverage at 5y (%)", "RdYlBu"),
                                                        ("pct_minority", "% minority ethnic", "Purples"),
                                                        ("income_dep", "Income deprivation", "Oranges")]):
        polygons.plot(ax=axis, color="#eeeeee", linewidth=0)  # rest of Sheffield in light grey
        polygons_s3_s4.plot(column=column, ax=axis, cmap=colour_map, legend=True, edgecolor="w", linewidth=.3,
                            legend_kwds={"shrink": .6})
        polygons[polygons.district.isin(["S3", "S4"])].dissolve("district").boundary.plot(ax=axis, color="k", linewidth=1)
        x_min, y_min, x_max, y_max = polygons_s3_s4.total_bounds  # zoom to S3/S4
        axis.set_xlim(x_min - .005, x_max + .005)
        axis.set_ylim(y_min - .003, y_max + .003)
        axis.set_axis_off()
        axis.set_title(title, fontsize=10)
    plt.tight_layout()
    plt.savefig(figures_folder / "s3s4_maps.png", dpi=150)
    plt.close()
    s3_s4_rows = districts[districts.district.isin(["S3", "S4"])]
    other_rows = districts[~districts.district.isin(["S3", "S4"])]
    numbers = {
        "city_cov": round(city_coverage, 1),
        "S3S4_children": int(s3_s4_rows.children.sum()),
        "S3S4_not_full": int(s3_s4_rows.not_fully_vaccinated.sum()),
        "S3S4_cov": round(100 * (1 - s3_s4_rows.not_fully_vaccinated.sum() / s3_s4_rows.children.sum()), 1),
        "rest_cov": round(100 * (1 - other_rows.not_fully_vaccinated.sum() / other_rows.children.sum()), 1),
        "share_children": round(100 * s3_s4_rows.children.sum() / districts.children.sum(), 1),
        "share_not_full": round(100 * s3_s4_rows.not_fully_vaccinated.sum() / districts.not_fully_vaccinated.sum(), 1),
        "n_lsoa": int(in_s3_s4.sum()),
        "corr_cov_minority": round(s3_s4_lsoas.cov5.corr(s3_s4_lsoas.pct_minority), 2),
        "corr_cov_income": round(s3_s4_lsoas.cov5.corr(s3_s4_lsoas.income_dep), 2),
        "corr_cov_noeng": round(s3_s4_lsoas.cov5.corr(s3_s4_lsoas.pct_hh_no_english_adult), 2),
        "corr_cov_5plus": round(s3_s4_lsoas.cov5.corr(s3_s4_lsoas.pct_hh_5plus), 2),
        "corr_cov_depchild": round(s3_s4_lsoas.cov5.corr(s3_s4_lsoas.pct_hh_dep_children), 2)}
    json.dump(numbers, open(results_folder / "s3s4_numbers.json", "w"), indent=1)
    print(json.dumps(numbers, indent=1))
    print(profile.to_string())
    print(practice_summary[["name", "n", "cov18", "cov", "gap_dose", "gap_vs_city"]].to_string())


def step_s3s4_practices_ethnicity(project_folder, args):
    """Step 21 - Exploratory figures for S3 and S4: map, practices, ethnic mix, other characteristics.

(An earlier exploratory version; the figures used in the written S3/S4
summary come from steps 19 and 20. Kept so the work can be audited.)

What it draws, in report/S3_S4/:
  S3_S4_1_map.png            estimated coverage by neighbourhood (LSOA) with practices
  S3_S4_2_practices.png      each practice in S3/S4 with a 95% confidence interval
  S3_S4_3_ethnicity.png      pie charts of ethnic groups: S3, S4, rest of Sheffield
  S3_S4_4_characteristics.png  deprivation, households, age: S3, S4, rest of Sheffield
  S3_S4_ethnicity_percent.csv, S3_S4_characteristics.csv   the numbers behind them

Definitions: LSOA = small neighbourhood (~1,500 people); IMD = Index of Multiple
Deprivation; "Rest of Sheffield" = every LSOA not in S3 or S4. Profile numbers
use Census 2021; population-weighted where stated.

Reads   results/map_lsoa_table.csv, map_practices.csv; data/raw/lsoa_district.json,
        lsoa21_sheffield_wgs84.geojson, districts_sheffield.geojson, census_*.csv,
        fingertips_93925/93926.csv"""
    raw_folder = project_folder / "data" / "raw"
    results_folder = project_folder / "results"
    output_folder = project_folder / "report" / "S3_S4"
    output_folder.mkdir(exist_ok=True)
    focus_districts = ["S3", "S4"]
    coverage_breaks = [70, 80, 90, 95]  # class limits for the map colours
    coverage_colours = ["#a50026", "#f46d43", "#fee08b", "#a6d96a", "#006837"]
    coverage_labels = ["under 70", "70 to under 80", "80 to under 90", "90 to under 95", "95 or more"]
    lsoa_table = pd.read_csv(results_folder / "map_lsoa_table.csv").set_index("lsoa")
    lsoa_table["dist"] = pd.Series(json.loads((raw_folder / "lsoa_district.json").read_text()))
    practices = pd.read_csv(results_folder / "map_practices.csv", index_col=0)
    practices["district"] = practices.postcode.str.extract(r"^(S\d+)")[0]
    def practice_counts(indicator_id):
        data = pd.read_csv(raw_folder / f"fingertips_{indicator_id}.csv")
        data = data[data["Parent Code"].eq("E38000146") & data["Time period"].eq("2024/25")]
        return data.drop_duplicates("Area Code").set_index("Area Code")
    age5, age18_months = practice_counts(93926), practice_counts(93925)
    practices["v5"], practices["n5"] = age5.Count, age5.Denominator
    practices["v18"], practices["n18"] = age18_months.Count, age18_months.Denominator
    city_coverage = practices.v5.sum() / practices.n5.sum() * 100  # all Sheffield practices together
    geojson = json.loads((raw_folder / "lsoa21_sheffield_wgs84.geojson").read_text(encoding="utf-8"))
    lsoas = gpd.GeoDataFrame.from_features(geojson["features"], crs=4326)
    lsoas["geometry"] = lsoas.geometry.buffer(0)
    district_shapes = gpd.GeoDataFrame.from_features(
        json.loads((raw_folder / "districts_sheffield.geojson").read_text())["features"], crs=4326)
    district_shapes["geometry"] = district_shapes.geometry.buffer(0)
    focus_shapes = district_shapes[district_shapes.d.isin(focus_districts)]
    padding = .006
    x_min, y_min, x_max, y_max = focus_shapes.total_bounds
    x_min, x_max, y_min, y_max = x_min - padding, x_max + padding, y_min - padding, y_max + padding
    lsoas = lsoas.cx[x_min:x_max, y_min:y_max]  # keep only LSOAs in the zoomed window
    figure, axis = plt.subplots(figsize=(12, 7.2))
    colours = [coverage_colours[min(int(np.digitize(v, coverage_breaks)), 4)] if pd.notna(v) else "#ddd"
               for v in lsoas["cov"]]
    lsoas.plot(ax=axis, color=colours, edgecolor="#777", linewidth=.25)
    district_shapes[~district_shapes.d.isin(focus_districts)].boundary.plot(ax=axis, color="#555", linewidth=1,
                                                                              linestyle="--")
    focus_shapes.boundary.plot(ax=axis, color="#000", linewidth=2.4)
    for _, shape in focus_shapes.iterrows():
        centre = shape.geometry.representative_point()
        axis.text(centre.x, centre.y, shape.d, fontsize=26, fontweight="bold", color="#000", alpha=.28,
                  ha="center", va="center")
    inside = practices[practices.lon.between(x_min, x_max) & practices.lat.between(y_min, y_max)]
    axis.scatter(inside.lon, inside.lat, s=inside.n5.fillna(20) / 1.6, facecolors="none", edgecolors="k",
                 linewidths=.9, zorder=5)
    focus_practices = practices[practices.district.isin(focus_districts)].sort_values("lat", ascending=False)
    label_heights = np.linspace(y_max - .004, y_min + .004, len(focus_practices))
    for (_, row), label_y in zip(focus_practices.iterrows(), label_heights):
        axis.annotate(f"{row['name'][:34]} ({row.district})\n{row.v5 / row.n5 * 100:.0f}% of {int(row.n5)} children",
                      (row.lon, row.lat), xytext=(x_max + .004, label_y), fontsize=8, va="center", annotation_clip=False,
                      arrowprops=dict(arrowstyle="-", color="#7a0000", linewidth=.7),
                      bbox=dict(boxstyle="round,pad=.2", fc="white", ec="#7a0000", linewidth=.6))
    axis.set_xlim(x_min, x_max)
    axis.set_ylim(y_min, y_max)
    axis.set_aspect(1 / np.cos(np.radians(53.38)))
    axis.axis("off")
    axis.set_title("Postcode districts S3 and S4: estimated MMR coverage by neighbourhood "
                   "(two doses + booster at age 5, 2024/25)", fontsize=11)
    handles = [Patch(fc=c, ec="#555", label=l) for c, l in zip(coverage_colours, coverage_labels)]
    handles.append(Line2D([], [], marker="o", linestyle="", mfc="none", mec="k", ms=8,
                          label="GP practice (size = children in cohort)"))
    axis.legend(handles=handles, loc="lower center", bbox_to_anchor=(.5, -.09), ncol=6, fontsize=8.5, frameon=False,
                title="% of 5-year-olds (neighbourhood estimate from the practices its residents use); "
                      "thick outline = S3 and S4", title_fontsize=8.5)
    figure.savefig(output_folder / "S3_S4_1_map.png", dpi=190, bbox_inches="tight")
    plt.close(figure)
    focus = practices[practices.district.isin(focus_districts)].copy()
    focus["p5"] = focus.v5 / focus.n5 * 100
    focus["p18"] = focus.v18 / focus.n18 * 100
    focus = focus.sort_values(["district", "p5"], ascending=[True, True]).reset_index()
    figure, axis = plt.subplots(figsize=(10.5, 4.6))
    for position, row in focus.iterrows():
        low, high = proportion_confint(row.v5, row.n5, method="wilson")  # 95% confidence interval of a proportion
        axis.errorbar(row.p5, position, xerr=[[row.p5 - low * 100], [high * 100 - row.p5]], fmt="o",
                      color="#c0392b" if row.district == "S3" else "#1f4e79", capsize=3)
        axis.scatter(row.p18, position, marker="D", s=26, color="#888", zorder=4)
        axis.text(101.5, position, f"n={int(row.n5)}", va="center", fontsize=8)
    axis.axvline(95, color="grey", linestyle=":", linewidth=1)
    axis.text(95.3, len(focus) - .45, "95% target", fontsize=8, color="grey")
    axis.axvline(city_coverage, color="#555", linestyle="--", linewidth=1)
    axis.text(city_coverage - .3, len(focus) - .45, f"Sheffield, all practices {city_coverage:.1f}%", fontsize=8,
              color="#555", ha="right")
    axis.set_yticks(range(len(focus)))
    axis.set_yticklabels([f"{name} ({district})" for name, district in zip(focus["name"], focus.district)], fontsize=8.5)
    axis.set_xlim(35, 106)
    axis.set_xlabel("% of 5-year-olds vaccinated, 2024/25 (circle: two MMR doses + booster, 95% CI; "
                    "diamond: one dose by 18 months)", fontsize=8.5)
    axis.set_title("GP practices located in S3 (red) and S4 (blue)", fontsize=11)
    figure.tight_layout()
    figure.savefig(output_folder / "S3_S4_2_practices.png", dpi=190)
    plt.close(figure)
    def census_counts(table_name):
        data = pd.read_csv(raw_folder / f"census_{table_name}.csv")
        category_column = [c for c in data.columns if c.startswith("C2021") and c.endswith("NAME")][0]
        return data.pivot_table(index="GEOGRAPHY_CODE", columns=category_column, values="OBS_VALUE", aggfunc="first")
    ethnic_counts = census_counts("ethnic")
    age_counts = census_counts("age5")
    household_size = census_counts("hhsize")
    household_composition = census_counts("hhcomp")
    language = census_counts("language")
    black_group = "Black, Black British, Black Welsh, Caribbean or African"
    asian_group = "Asian, Asian British or Asian Welsh"
    ethnic_groups = pd.DataFrame({
        "White British": ethnic_counts["White: English, Welsh, Scottish, Northern Irish or British"],
        "Other White": (ethnic_counts["White: Irish"] + ethnic_counts["White: Gypsy or Irish Traveller"]
                        + ethnic_counts["White: Roma"] + ethnic_counts["White: Other White"]),
        "Pakistani": ethnic_counts[asian_group + ": Pakistani"],
        "Bangladeshi": ethnic_counts[asian_group + ": Bangladeshi"],
        "Other Asian": (ethnic_counts[asian_group + ": Indian"] + ethnic_counts[asian_group + ": Chinese"]
                        + ethnic_counts[asian_group + ": Other Asian"]),
        "Black": ethnic_counts[black_group],
        "Mixed or multiple": ethnic_counts["Mixed or Multiple ethnic groups"],
        "Arab and other": ethnic_counts["Other ethnic group"]})
    ethnic_colours = ["#9aa5b1", "#5d6d7e", "#e67e22", "#f4d03f", "#8e5a3c", "#6c3483", "#2e86c1", "#17a589"]
    lsoa_groups = {district: lsoa_table.index[lsoa_table.dist.eq(district)] for district in focus_districts}
    lsoa_groups["Rest of Sheffield"] = lsoa_table.index[~lsoa_table.dist.isin(focus_districts)]
    lsoa_groups["Sheffield"] = lsoa_table.index
    compared = ["S3", "S4", "Rest of Sheffield"]
    figure, axes = plt.subplots(1, 3, figsize=(13, 4.6))
    for axis, group in zip(axes, compared):
        totals = ethnic_groups.loc[lsoa_groups[group]].sum()
        axis.pie(totals, colors=ethnic_colours, startangle=90, counterclock=False, wedgeprops=dict(edgecolor="white"))
        axis.set_title(f"{group}\n{int(totals.sum()):,} residents, {len(lsoa_groups[group])} neighbourhoods", fontsize=10)
    figure.legend(handles=[Patch(fc=c, label=name) for name, c in zip(ethnic_groups.columns, ethnic_colours)],
                  loc="lower center", ncol=8, fontsize=8.5, frameon=False)
    figure.suptitle("Ethnic group of residents (Census 2021), neighbourhoods assigned to each postcode district", fontsize=11)
    figure.tight_layout(rect=[0, .07, 1, .94])
    figure.savefig(output_folder / "S3_S4_3_ethnicity.png", dpi=190)
    plt.close(figure)
    ethnic_percent = pd.DataFrame({
        group: ethnic_groups.loc[lsoa_groups[group]].sum() / ethnic_groups.loc[lsoa_groups[group]].sum().sum() * 100
        for group in compared}).round(1)
    ethnic_percent.to_csv(output_folder / "S3_S4_ethnicity_percent.csv")
    def group_statistics(lsoa_codes):
        """Population-weighted or pooled characteristics of a group of LSOAs."""
        population = lsoa_table.loc[lsoa_codes, "pop"]
        households = language.loc[lsoa_codes, "Total: All households"].sum()
        no_english = language.loc[lsoa_codes, [c for c in language.columns if c.startswith("No ")]].sum(axis=1).sum()
        five_plus = household_size.loc[lsoa_codes, ["5 people in household", "6 people in household",
                                                    "7 people in household", "8 or more people in household"]].sum().sum()
        with_children = household_composition.loc[lsoa_codes, [
            "Single family household: Married or civil partnership couple: Dependent children",
            "Single family household: Cohabiting couple family: With dependent children",
            "Single family household: Lone parent family: With dependent children",
            "Other household types: With dependent children"]].sum().sum()
        residents = ethnic_groups.loc[lsoa_codes].sum().sum()
        return {
            "Income deprivation score x100": float(np.average(lsoa_table.loc[lsoa_codes, "income_dep"], weights=population) * 100),
            "Black residents (%)": ethnic_groups.loc[lsoa_codes, "Black"].sum() / residents * 100,
            "White British residents (%)": ethnic_groups.loc[lsoa_codes, "White British"].sum() / residents * 100,
            "Households with no English-speaking adult (%)": no_english / households * 100,
            "Households with 5 or more people (%)": five_plus / household_size.loc[lsoa_codes, "Total: All households"].sum() * 100,
            "Households with dependent children (%)": with_children / household_composition.loc[lsoa_codes, "Total: All households"].sum() * 100,
            "Residents aged 0 to 4 (%)": age_counts.loc[lsoa_codes, "Aged 4 years and under"].sum() / age_counts.loc[lsoa_codes, "Total"].sum() * 100}
    statistics = pd.DataFrame({group: group_statistics(lsoa_groups[group]) for group in compared}).round(1)
    statistics.to_csv(output_folder / "S3_S4_characteristics.csv")
    figure, axes = plt.subplots(2, 4, figsize=(14, 6.2))
    axes = axes.ravel()
    group_colours = {"S3": "#c0392b", "S4": "#1f4e79", "Rest of Sheffield": "#888"}
    for axis, (indicator, values) in zip(axes, statistics.iterrows()):
        for position, group in enumerate(compared):
            axis.scatter(values[group], 2 - position, s=90, color=group_colours[group], zorder=3)
            axis.text(values[group], 2 - position + .27, f"{values[group]:.1f}", ha="center", fontsize=8.5)
        axis.set_yticks([2, 1, 0])
        axis.set_yticklabels(["S3", "S4", "Rest of\nSheffield"] if axis in (axes[0], axes[4]) else ["", "", ""], fontsize=9)
        axis.set_ylim(-.6, 2.8)
        axis.set_xlim(0, max(values) * 1.25)
        axis.set_title(indicator, fontsize=9)
        axis.grid(axis="x", alpha=.3)
    axes[7].axis("off")  # 7 panels in a 2x4 grid: the last one stays empty
    figure.suptitle("S3 and S4 compared with the rest of Sheffield (population-weighted; Census 2021 and IMD 2025)",
                    fontsize=11)
    figure.tight_layout(rect=[0, 0, 1, .95])
    figure.savefig(output_folder / "S3_S4_4_characteristics.png", dpi=190)
    plt.close(figure)
    print(statistics.to_string())
    print(ethnic_percent.to_string())
    print(focus[["name", "district", "n5", "p5", "p18"]].round(1).to_string(index=False))
    print("LSOAs: S3", len(lsoa_groups["S3"]), "S4", len(lsoa_groups["S4"]))


def step_heterogeneity(project_folder, args):
    """Step 22 - Same deprivation, different populations (heterogeneity among the poorest areas).

Question: are the most income-deprived neighbourhoods all alike? No: some are
mostly White British, others have very few White British residents. So
deprivation and ethnicity overlap but are not the same thing.

Definitions
  - "Income deprivation score x100": share (in %) of people in income
    deprivation, from IMD 2025 (English Indices of Multiple Deprivation).
  - "Most deprived fifth" / "tenth": the 20% / 10% of Sheffield LSOAs
    (small neighbourhoods of ~1,500 people) with the highest score.
  - Ethnic group shares come from Census 2021.

Writes, in report/heterogeneity/:
  heterogeneity_1_pies_on_map.png        pie chart of ethnic groups on each neighbourhood of the most deprived tenth
  heterogeneity_2_white_british_map.png  % White British, most deprived fifth outlined
  heterogeneity_3_scatter.png            deprivation versus % White British
  most_deprived_tenth_ethnic_percent.csv the numbers for the tenth

Reads   results/map_lsoa_table.csv, data/raw/census_ethnic.csv, lsoa21_sheffield_wgs84.geojson"""
    raw_folder = project_folder / "data" / "raw"
    results_folder = project_folder / "results"
    output_folder = project_folder / "report" / "heterogeneity"
    output_folder.mkdir(exist_ok=True)
    lsoa_table = pd.read_csv(results_folder / "map_lsoa_table.csv").set_index("lsoa")
    ethnic_counts = pd.read_csv(raw_folder / "census_ethnic.csv").pivot_table(
        index="GEOGRAPHY_CODE", columns="C2021_ETH_20_NAME", values="OBS_VALUE", aggfunc="first")
    black_group = "Black, Black British, Black Welsh, Caribbean or African"
    asian_group = "Asian, Asian British or Asian Welsh"
    ethnic_groups = pd.DataFrame({
        "White British": ethnic_counts["White: English, Welsh, Scottish, Northern Irish or British"],
        "Other White": (ethnic_counts["White: Irish"] + ethnic_counts["White: Gypsy or Irish Traveller"]
                        + ethnic_counts["White: Roma"] + ethnic_counts["White: Other White"]),
        "Pakistani": ethnic_counts[asian_group + ": Pakistani"],
        "Bangladeshi": ethnic_counts[asian_group + ": Bangladeshi"],
        "Other Asian": (ethnic_counts[asian_group + ": Indian"] + ethnic_counts[asian_group + ": Chinese"]
                        + ethnic_counts[asian_group + ": Other Asian"]),
        "Black": ethnic_counts[black_group],
        "Mixed or multiple": ethnic_counts["Mixed or Multiple ethnic groups"],
        "Arab and other": ethnic_counts["Other ethnic group"]}).loc[lsoa_table.index]
    ethnic_colours = ["#9aa5b1", "#5d6d7e", "#e67e22", "#f4d03f", "#8e5a3c", "#6c3483", "#2e86c1", "#17a589"]
    ethnic_percent = ethnic_groups.div(ethnic_groups.sum(axis=1), axis=0) * 100
    lsoa_table["wb"] = ethnic_percent["White British"]
    lsoa_table["inc"] = lsoa_table.income_dep * 100
    fifth_threshold = lsoa_table.inc.quantile(.8)
    tenth_threshold = lsoa_table.inc.quantile(.9)
    lsoa_table["fifth"] = lsoa_table.inc >= fifth_threshold  # most deprived 20% of LSOAs
    lsoa_table["tenth"] = lsoa_table.inc >= tenth_threshold  # most deprived 10% of LSOAs
    fifth, tenth = lsoa_table.fifth, lsoa_table.tenth
    print(f"most deprived fifth: score x100 >= {fifth_threshold:.1f} ({int(fifth.sum())} LSOAs); "
          f"tenth: >= {tenth_threshold:.1f} ({int(tenth.sum())})")
    print(f"White British share in the most deprived fifth: min {lsoa_table.wb[fifth].min():.1f}, "
          f"median {lsoa_table.wb[fifth].median():.1f}, max {lsoa_table.wb[fifth].max():.1f}")
    print(f"White British majority (50 percent or more): {int((lsoa_table.wb[fifth] >= 50).sum())} of {int(fifth.sum())} "
          f"in the fifth; {int((lsoa_table.wb[tenth] >= 50).sum())} of {int(tenth.sum())} in the tenth")
    geojson = json.loads((raw_folder / "lsoa21_sheffield_wgs84.geojson").read_text(encoding="utf-8"))
    polygons = gpd.GeoDataFrame.from_features(geojson["features"], crs=4326)
    polygons["geometry"] = polygons.geometry.buffer(0)
    longitude_scale = np.cos(np.radians(53.38))  # one degree of longitude is shorter than one of latitude at Sheffield's latitude
    polygons["geometry"] = polygons.geometry.apply(
        lambda shape: affinity.scale(shape, xfact=longitude_scale, yfact=1, origin=(0, 0)))
    polygons = polygons.set_index("code").join(lsoa_table[["name", "place", "inc", "wb", "fifth", "tenth"]], rsuffix="_t")
    centres = polygons.geometry.representative_point()
    x_min, y_min, x_max, y_max = polygons[polygons.fifth].total_bounds
    padding = .012
    window = (x_min - padding, x_max + padding, y_min - padding, y_max + padding)
    polygons_in_window = polygons.cx[window[0]:window[1], window[2]:window[3]]
    figure, axis = plt.subplots(figsize=(11, 14))
    polygons_in_window.plot(ax=axis, color="#eeeeee", edgecolor="#bbb", linewidth=.3)
    polygons[polygons.tenth].plot(ax=axis, color="#fbe3dd", edgecolor="#a50f15", linewidth=.7)
    radius = .0042
    for code, _ in polygons[polygons.tenth].iterrows():
        centre = centres[code]
        start_angle = 90
        for share, colour in zip(ethnic_percent.loc[code].values, ethnic_colours):
            if share <= 0:
                continue
            axis.add_patch(Wedge((centre.x, centre.y), radius, start_angle - share * 3.6, start_angle,  # 3.6 degrees = 1%
                                 facecolor=colour, edgecolor="white", linewidth=.3, zorder=5))
            start_angle -= share * 3.6
    axis.set_xlim(window[0], window[1])
    axis.set_ylim(window[2], window[3])
    axis.set_aspect("equal")
    axis.axis("off")
    axis.set_title(f"Same income deprivation, different populations: ethnic composition of the {int(tenth.sum())} most "
                   f"income-deprived neighbourhoods (top tenth, score x100 of {tenth_threshold:.0f} or more)", fontsize=11)
    axis.legend(handles=[Patch(fc=c, label=n) for n, c in zip(ethnic_groups.columns, ethnic_colours)], loc="lower center",
                bbox_to_anchor=(.5, -.07), ncol=8, fontsize=8.5, frameon=False)
    figure.savefig(output_folder / "heterogeneity_1_pies_on_map.png", dpi=190, bbox_inches="tight")
    plt.close(figure)
    figure, axis = plt.subplots(figsize=(12.5, 9))
    polygons_in_window.plot(ax=axis, column="wb", cmap="PuOr", vmin=0, vmax=100, edgecolor="#777", linewidth=.2,
                            legend=True, legend_kwds={"shrink": .55, "label": "% White British residents",
                                                      "location": "left", "pad": .02})
    polygons[polygons.fifth].boundary.plot(ax=axis, color="#000", linewidth=1.5)
    fifth_by_white_british = polygons[polygons.fifth].sort_values("wb")
    labelled = pd.concat([fifth_by_white_british.head(3), fifth_by_white_british.tail(3)])  # 3 lowest + 3 highest
    label_heights = np.linspace(window[3] - .004, window[2] + .01, len(labelled))
    for (code, row), label_y in zip(labelled.sort_values("wb", ascending=False).iterrows(), label_heights):
        centre = centres[code]
        axis.annotate(f"{row.place}\n{row.wb:.0f}% White British", (centre.x, centre.y), xytext=(window[1] + .004, label_y),
                      fontsize=8, va="center", annotation_clip=False, arrowprops=dict(arrowstyle="-", linewidth=.7),
                      bbox=dict(boxstyle="round,pad=.2", fc="white", ec="#555", linewidth=.5))
    axis.set_xlim(window[0], window[1])
    axis.set_ylim(window[2], window[3])
    axis.set_aspect("equal")
    axis.axis("off")
    axis.set_title(f"White British share by neighbourhood; black outline = most income-deprived fifth of Sheffield "
                   f"(score x100 of {fifth_threshold:.0f} or more)", fontsize=11)
    figure.savefig(output_folder / "heterogeneity_2_white_british_map.png", dpi=190, bbox_inches="tight")
    plt.close(figure)
    figure, axis = plt.subplots(figsize=(10, 6.2))
    axis.scatter(lsoa_table.inc[~fifth], lsoa_table.wb[~fifth], s=16, color="#bbb", label="Other neighbourhoods")
    axis.scatter(lsoa_table.inc[fifth], lsoa_table.wb[fifth], s=30, color="#a50f15",
                 label=f"Most income-deprived fifth ({int(fifth.sum())} neighbourhoods)")
    axis.axvspan(fifth_threshold, lsoa_table.inc.max() + 2, color="#a50f15", alpha=.06)
    for code, offset in [(fifth_by_white_british.index[0], (-95, 14)), (fifth_by_white_british.index[1], (8, -16)),
                         (fifth_by_white_british.index[-1], (-120, 10)), (fifth_by_white_british.index[-2], (8, 12))]:
        row = lsoa_table.loc[code]
        axis.annotate(f"{row.place} ({row['name'][-4:]}): {row.wb:.0f}%", (row.inc, row.wb), xytext=offset,
                      textcoords="offset points", fontsize=8, arrowprops=dict(arrowstyle="-", linewidth=.5))
    axis.set_xlabel("Income deprivation score x100 (IMD 2025)")
    axis.set_ylabel("White British residents (%)")
    axis.set_title("Neighbourhoods with similarly high income deprivation differ widely in their population", fontsize=11)
    axis.legend(frameon=False, loc="upper right")
    axis.grid(alpha=.25)
    figure.tight_layout()
    figure.savefig(output_folder / "heterogeneity_3_scatter.png", dpi=190)
    plt.close(figure)
    table = pd.concat([lsoa_table.loc[tenth, ["place", "name", "inc"]].round(1), ethnic_percent[tenth].round(1)],
                      axis=1).sort_values("White British", ascending=False)
    table.to_csv(output_folder / "most_deprived_tenth_ethnic_percent.csv")
    print(table.head(5).to_string())
    print(table.tail(5).to_string())


def step_maps_s3s4(project_folder, args):
    """Step 23 - Two maps for postcode districts S3 and S4.

Map 1: coverage (two MMR doses + booster at age 5, 2024/25) in each LSOA
       (small neighbourhood) of S3 and S4, each neighbourhood labelled.
       The coverage is an estimate from the practices where residents are
       registered (see step 15), not measured on the children.
Map 2: six selected neighbourhoods of S3/S4 shown as ethnic-group pie
       charts: three with few White British residents and three with the
       highest White British shares in S3/S4, over a background map of income
       deprivation (IMD 2025, English Indices of Multiple Deprivation).
       The six LSOA codes are chosen by hand (list `selected_lsoas`).

Reads   results/map_lsoa_table.csv, data/raw/census_ethnic.csv,
        data/raw/lsoa21_sheffield_wgs84.geojson (needs steps 14, 15 and 18 first,
        because the GeoJSON must hold the "cov", "dist", "place" and "inc" properties)
Writes  report/S3_S4_maps/map_1_S3_S4_coverage_by_neighbourhood.png,
        map_2_population_of_selected_neighbourhoods.png"""
    raw_folder = project_folder / "data" / "raw"
    results_folder = project_folder / "results"
    output_folder = project_folder / "report" / "S3_S4_maps"
    output_folder.mkdir(exist_ok=True)
    lsoa_table = pd.read_csv(results_folder / "map_lsoa_table.csv").set_index("lsoa")
    geojson = json.loads((raw_folder / "lsoa21_sheffield_wgs84.geojson").read_text(encoding="utf-8"))
    income_x100 = lsoa_table.income_dep * 100
    lsoa_table["fifth"] = income_x100 >= income_x100.quantile(.8)  # most income-deprived 20% of Sheffield LSOAs
    ethnic_counts = pd.read_csv(raw_folder / "census_ethnic.csv").pivot_table(
        index="GEOGRAPHY_CODE", columns="C2021_ETH_20_NAME", values="OBS_VALUE", aggfunc="first")
    black_group = "Black, Black British, Black Welsh, Caribbean or African"
    asian_group = "Asian, Asian British or Asian Welsh"
    ethnic_groups = pd.DataFrame({
        "White British": ethnic_counts["White: English, Welsh, Scottish, Northern Irish or British"],
        "Other White": (ethnic_counts["White: Irish"] + ethnic_counts["White: Gypsy or Irish Traveller"]
                        + ethnic_counts["White: Roma"] + ethnic_counts["White: Other White"]),
        "Pakistani": ethnic_counts[asian_group + ": Pakistani"],
        "Bangladeshi": ethnic_counts[asian_group + ": Bangladeshi"],
        "Other Asian": (ethnic_counts[asian_group + ": Indian"] + ethnic_counts[asian_group + ": Chinese"]
                        + ethnic_counts[asian_group + ": Other Asian"]),
        "Black": ethnic_counts[black_group],
        "Mixed or multiple": ethnic_counts["Mixed or Multiple ethnic groups"],
        "Arab and other": ethnic_counts["Other ethnic group"]}).loc[lsoa_table.index]
    ethnic_percent = ethnic_groups.div(ethnic_groups.sum(axis=1), axis=0) * 100
    ethnic_colours = ["#9aa5b1", "#5d6d7e", "#e67e22", "#f4d03f", "#8e5a3c", "#6c3483", "#2e86c1", "#17a589"]
    coverage_breaks = [70, 80, 90, 95]
    coverage_colours = ["#a50026", "#f46d43", "#fee08b", "#a6d96a", "#006837"]
    coverage_labels = ["under 70", "70 to under 80", "80 to under 90", "90 to under 95", "95 or more"]
    def coverage_colour(value):
        return coverage_colours[min(int(np.digitize(value, coverage_breaks)), 4)]
    longitude_scale = np.cos(np.radians(53.38))
    polygons = gpd.GeoDataFrame.from_features(geojson["features"], crs=4326)
    polygons["geometry"] = polygons.geometry.buffer(0).apply(
        lambda shape: affinity.scale(shape, xfact=longitude_scale, yfact=1, origin=(0, 0)))
    polygons = polygons.set_index("code").join(lsoa_table[["name", "fifth"]])
    polygons["centre"] = polygons.geometry.representative_point()
    def callouts(figure, axis, items):
        """Put labels in two columns (left and right of the map), each joined by a line to its neighbourhood.

        items = list of (point on the map, label text, border colour).
        This keeps the labels from overlapping each other.
        """
        items = sorted(items, key=lambda item: item[0].x)
        half = len(items) // 2
        for group, x_position, alignment in [(items[:half], .015, "left"), (items[half:], .985, "right")]:
            group = sorted(group, key=lambda item: -item[0].y)  # north to south
            heights = np.linspace(.86, .17, len(group))
            for (point, text, border_colour), height in zip(group, heights):
                axis.annotate(text, (point.x, point.y), xycoords="data", xytext=(x_position, height),
                              textcoords="figure fraction", fontsize=9, ha=alignment, va="center",
                              annotation_clip=False, zorder=9,
                              bbox=dict(boxstyle="round,pad=.25", fc="white", ec=border_colour, linewidth=1.4),
                              arrowprops=dict(arrowstyle="-", linewidth=.6, color="#444", shrinkA=0))
    s3_s4 = polygons[polygons.dist.isin(["S3", "S4"])].copy()
    x_min, y_min, x_max, y_max = s3_s4.total_bounds
    padding = .004
    window = (x_min - padding, x_max + padding, y_min - padding, y_max + padding)
    figure = plt.figure(figsize=(14, 8.4))
    axis = figure.add_axes([.22, .11, .56, .76])
    polygons.cx[window[0]:window[1], window[2]:window[3]].plot(ax=axis, color="#eeeeee", edgecolor="#cccccc", linewidth=.3)
    s3_s4.plot(ax=axis, color=[coverage_colour(v) for v in s3_s4["cov"]], edgecolor="white", linewidth=.9, zorder=3)
    s3_s4[s3_s4.fifth].boundary.plot(ax=axis, color="#000", linewidth=1.3, zorder=4)
    axis.set_xlim(window[0], window[1])
    axis.set_ylim(window[2], window[3])
    axis.set_aspect("equal")
    axis.axis("off")
    callouts(figure, axis, [(row.centre, f"{row.place[:26]} ({row['name'][-4:]}, {row.dist}): {row['cov']:.0f}%",
                             coverage_colour(row["cov"])) for _, row in s3_s4.iterrows()])
    figure.suptitle("MMR coverage in each neighbourhood of postcode districts S3 and S4 "
                    "(two doses + booster at age 5, 2024/25)", fontsize=12.5, y=.97)
    figure.text(.5, .925, "Estimated from the practices where residents are registered. Label colour = coverage class.",
                ha="center", fontsize=9, color="#555")
    handles = [Patch(fc=c, ec="#555", label=l) for c, l in zip(coverage_colours, coverage_labels)]
    handles += [Patch(fc="none", ec="#000", linewidth=2.2, label="most income-deprived fifth of Sheffield"),
                Patch(fc="#eee", ec="#ccc", label="other neighbourhoods")]
    figure.legend(handles=handles, loc="lower center", ncol=4, fontsize=9, frameon=False, bbox_to_anchor=(.5, .0),
                  title="% of 5-year-olds vaccinated", title_fontsize=9)
    figure.savefig(output_folder / "map_1_S3_S4_coverage_by_neighbourhood.png", dpi=200)
    plt.close(figure)
    selected_lsoas = ["E01033269", "E01007875", "E01007869", "E01033262", "E01034844", "E01007855"]
    selected = polygons.loc[selected_lsoas]
    padding = .008
    window = (x_min - padding, x_max + padding, y_min - padding, y_max + padding)
    figure = plt.figure(figsize=(14, 9.6))
    axis = figure.add_axes([.26, .2, .48, .68])
    s3_s4.plot(ax=axis, column="inc", cmap="Reds", vmin=0, vmax=85, edgecolor="white", linewidth=.8, zorder=3)
    selected.boundary.plot(ax=axis, color="#000", linewidth=2.4, zorder=5)
    axis.set_xlim(window[0], window[1])
    axis.set_ylim(window[2], window[3])
    axis.set_aspect("equal")
    axis.axis("off")
    colour_scale = plt.cm.ScalarMappable(cmap="Reds", norm=plt.Normalize(0, 85))
    colour_bar_axis = figure.add_axes([.38, .145, .24, .018])
    figure.colorbar(colour_scale, cax=colour_bar_axis, orientation="horizontal").set_label(
        "Income deprivation score x100 (IMD 2025), background", fontsize=9)
    few_white_british, most_white_british = selected_lsoas[:3], selected_lsoas[3:]
    for group, x_position, side in [(sorted(few_white_british, key=lambda c: -selected.loc[c, "centre"].y), .03, "L"),
                                    (sorted(most_white_british, key=lambda c: -selected.loc[c, "centre"].y), .75, "R")]:
        for position, code in enumerate(group):
            row = selected.loc[code]
            pie_axis = figure.add_axes([x_position, .66 - position * .27, .22, .22])
            pie_axis.pie(ethnic_percent.loc[code], colors=ethnic_colours, startangle=90, counterclock=False,
                         wedgeprops=dict(edgecolor="white", linewidth=.8))
            pie_axis.set_title(f"{row.place}\n{row.dist}: {row['cov']:.0f}% vaccinated | "
                               f"White British {ethnic_percent.loc[code, 'White British']:.0f}%", fontsize=9, y=-.2)
            # line from the pie chart to the neighbourhood on the map
            figure.add_artist(ConnectionPatch(xyA=(1.0 if side == "L" else -1.0, 0), coordsA=pie_axis.transData,
                                              xyB=(row.centre.x, row.centre.y), coordsB=axis.transData,
                                              arrowstyle="-", color="#000", linewidth=.9))
    figure.text(.13, .93, "Few White British (10% to 23%)", ha="center", fontsize=11.5, fontweight="bold")
    figure.text(.87, .93, "Highest White British share (42% to 54%)", ha="center", fontsize=11.5, fontweight="bold")
    figure.suptitle("S3 and S4: different populations, none near the 95% target (ethnic group, Census 2021; "
                    "background = income deprivation of S3 and S4 neighbourhoods)", fontsize=12, y=.985)
    figure.legend(handles=[Patch(fc=c, label=n) for n, c in zip(ethnic_groups.columns, ethnic_colours)],
                  loc="lower center", ncol=8, fontsize=9, frameon=False, bbox_to_anchor=(.5, .0))
    figure.savefig(output_folder / "map_2_population_of_selected_neighbourhoods.png", dpi=200)
    plt.close(figure)
    print("done")


STEPS = {
    "s3s4": step_s3s4,
    "s3s4_practices_ethnicity": step_s3s4_practices_ethnicity,
    "heterogeneity": step_heterogeneity,
    "maps_s3s4": step_maps_s3s4,
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("project_folder", type=pathlib.Path)
    parser.add_argument("--only", nargs="+", choices=list(STEPS), help="run only these steps")
    args = parser.parse_args()
    for name in args.only or STEPS:
        print("=== step", name)
        STEPS[name](args.project_folder, args)
