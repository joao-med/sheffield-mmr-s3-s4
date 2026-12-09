"""Download all raw data (Fingertips, IMD, NHS Digital, ONS, Census 2021).

Usage:  python 01_data.py <project folder> [--only STEP ...]

Steps in this file (each one used to be a separate script; run in this order):
  download                     Step 1 - Download the raw data files used by every later script.
  census                       Step 2 - Download Census 2021 tables for every Sheffield LSOA.
"""
import argparse
import pathlib
import sys
import io
import pandas as pd
import requests
import time
import zipfile


def step_download(project_folder, args):
    """Step 1 - Download the raw data files used by every later script.

What it downloads (all public, see README "Data sources"):
  - Fingertips (OHID, the Office for Health Improvement and Disparities):
    MMR vaccination coverage indicators.
  - IMD 2025 (English Indices of Multiple Deprivation) and IDACI (income
    deprivation affecting children), per LSOA (small area of ~1,500 people).
  - NHS Digital: number of patients registered at each GP practice, by LSOA.
  - ONS (Office for National Statistics): net household income per MSOA
    (a larger small area, ~7,500 people)."""
    raw_folder = project_folder / "data" / "raw"
    request_headers = {"User-Agent": "Mozilla/5.0"}
    def download(url, timeout_seconds=300):
        """Download a URL, retrying up to 4 times because the servers are slow."""
        for attempt in range(4):
            try:
                response = requests.get(url, headers=request_headers, timeout=timeout_seconds)
                response.raise_for_status()
                return response
            except Exception as error:
                print("  retry", attempt, type(error).__name__)
                time.sleep(5)
        raise RuntimeError("download failed: " + url[:90])
    fingertips_url = ("https://fingertips.phe.org.uk/api/all_data/csv/by_indicator_id"
                      "?indicator_ids={}&child_area_type_id={}&parent_area_type_id={}")
    indicators = [(30309, 502, 15), (30310, 502, 15), (30311, 502, 15), (93925, 7, 66), (93926, 7, 66)]
    for indicator_id, child_area_type, parent_area_type in indicators:
        target = raw_folder / f"fingertips_{indicator_id}.csv"
        if target.exists():
            continue
        try:
            url = fingertips_url.format(indicator_id, child_area_type, parent_area_type)
            target.write_bytes(download(url).content)
            print("ok fingertips", indicator_id)
        except Exception as error:
            print("FAIL fingertips", indicator_id, error)
    imd_url = ("https://assets.publishing.service.gov.uk/media/691ded56d140bbbaa59a2a7d/"
               "File_7_IoD2025_All_Ranks_Scores_Deciles_Population_Denominators.csv")
    (raw_folder / "imd2025_lsoa.csv").write_bytes(download(imd_url).content)
    print("ok imd")
    idaci_url = ("https://assets.publishing.service.gov.uk/media/691ded0a21ef5aaa6543efe9/"
                 "File_3_IoD2025_Supplementary_Indices_IDACI_and_IDAOPI.xlsx")
    (raw_folder / "idaci2025.xlsx").write_bytes(download(idaci_url).content)
    print("ok idaci")
    gp_zip_url = "https://files.digital.nhs.uk/BA/5E0F32/gp-reg-pat-prac-lsoa-male-female-Oct-26.zip"
    gp_zip = zipfile.ZipFile(io.BytesIO(download(gp_zip_url).content))
    (raw_folder / "gp_lsoa_all.csv").write_bytes(gp_zip.read("gp-reg-pat-prac-lsoa-all.csv"))
    print("ok gp list")
    income_url = ("https://www.ons.gov.uk/file?uri=/employmentandlabourmarket/peopleinwork/"
                  "earningsandworkinghours/datasets/smallareaincomeestimatesformiddlelayersuperoutputareasenglandandwales/"
                  "financialyearending2023/datasetfinal.xlsx")
    try:
        (raw_folder / "ons_income_fye2023.xlsx").write_bytes(download(income_url).content)
        print("ok income")
    except Exception as error:
        print("FAIL income", error)


def step_census(project_folder, args):
    """Step 2 - Download Census 2021 tables for every Sheffield LSOA.

LSOA = Lower layer Super Output Area, a small statistical area (~1,500 people).
Source: Nomis (ONS web service). Tables downloaded:
  ethnic   - ethnic group (table NM_2041_1)
  religion - religion (NM_2049_1)
  language - households by English-speaking adults (NM_2044_1)
  tenure   - housing tenure, e.g. social rented (NM_2072_1)
  age5     - age in 5-year bands (table TS007A; its id is looked up below)"""
    raw_folder = project_folder / "data" / "raw"
    request_headers = {"User-Agent": "Mozilla/5.0"}
    imd = pd.read_csv(raw_folder / "imd2025_lsoa.csv")
    is_sheffield = imd["Local Authority District name (2024)"].eq("Sheffield")
    sheffield_lsoas = imd[is_sheffield]["LSOA code (2021)"].tolist()
    print("Sheffield LSOAs", len(sheffield_lsoas))
    search_url = "https://www.nomisweb.co.uk/api/v01/dataset/def.sdmx.json?search=*TS007A*"
    search = requests.get(search_url, headers=request_headers, timeout=60)
    age_candidates = [(d["id"], d["name"]["value"]) for d in search.json()["structure"]["keyfamilies"]["keyfamily"]]
    print(age_candidates)
    datasets = {"ethnic": "NM_2041_1", "religion": "NM_2049_1", "language": "NM_2044_1", "tenure": "NM_2072_1"}
    for dataset_id, dataset_name in age_candidates:
        if dataset_name.startswith("TS007A"):
            datasets["age5"] = dataset_id
    for table_name, dataset_id in datasets.items():
        pieces = []
        for start in range(0, len(sheffield_lsoas), 100):
            lsoa_chunk = ",".join(sheffield_lsoas[start:start + 100])
            url = (f"https://www.nomisweb.co.uk/api/v01/dataset/{dataset_id}.data.csv"
                   f"?geography={lsoa_chunk}&measures=20100")  # measure 20100 = counts of people/households
            for attempt in range(3):
                try:
                    response = requests.get(url, headers=request_headers, timeout=120)
                    response.raise_for_status()
                    break
                except Exception as error:
                    print("retry", table_name, error)
                    time.sleep(5)
            pieces.append(pd.read_csv(pd.io.common.StringIO(response.text)))
        table = pd.concat(pieces)
        table.to_csv(raw_folder / f"census_{table_name}.csv", index=False)
        print(table_name, dataset_id, table.shape, table.columns.tolist()[:8])


STEPS = {
    "download": step_download,
    "census": step_census,
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("project_folder", type=pathlib.Path)
    parser.add_argument("--only", nargs="+", choices=list(STEPS), help="run only these steps")
    args = parser.parse_args()
    for name in args.only or STEPS:
        print("=== step", name)
        STEPS[name](args.project_folder, args)
