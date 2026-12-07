import requests, io, zipfile, pathlib, pandas as pd, sys
R = pathlib.Path(sys.argv[1]) / "data" / "raw"
H = {"User-Agent": "Mozilla/5.0"}
import time
def get(u, t=300):
    for i in range(4):
        try:
            r = requests.get(u, headers=H, timeout=t); r.raise_for_status(); return r
        except Exception as e:
            print("  retry", i, type(e).__name__); time.sleep(5)
    raise RuntimeError("failed "+u[:90])
FP = "https://fingertips.phe.org.uk/api/all_data/csv/by_indicator_id?indicator_ids={}&child_area_type_id={}&parent_area_type_id={}"
for ind, ch, par in [(30309,502,15),(30310,502,15),(30311,502,15),(93925,7,66),(93926,7,66)]:
    if (R/f"fingertips_{ind}.csv").exists(): continue
    try: (R/f"fingertips_{ind}.csv").write_bytes(get(FP.format(ind,ch,par)).content); print("ok fingertips", ind)
    except Exception as e: print("FAIL fingertips", ind, e)
(R/"imd2025_lsoa.csv").write_bytes(get("https://assets.publishing.service.gov.uk/media/691ded56d140bbbaa59a2a7d/File_7_IoD2025_All_Ranks_Scores_Deciles_Population_Denominators.csv").content); print("ok imd")
(R/"idaci2025.xlsx").write_bytes(get("https://assets.publishing.service.gov.uk/media/691ded0a21ef5aaa6543efe9/File_3_IoD2025_Supplementary_Indices_IDACI_and_IDAOPI.xlsx").content); print("ok idaci")
z = zipfile.ZipFile(io.BytesIO(get("https://files.digital.nhs.uk/BA/5E0F32/gp-reg-pat-prac-lsoa-male-female-Oct-26.zip").content))
(R/"gp_lsoa_all.csv").write_bytes(z.read("gp-reg-pat-prac-lsoa-all.csv")); print("ok gp list")
try:
    (R/"ons_income_fye2023.xlsx").write_bytes(get("https://www.ons.gov.uk/file?uri=/employmentandlabourmarket/peopleinwork/earningsandworkinghours/datasets/smallareaincomeestimatesformiddlelayersuperoutputareasenglandandwales/financialyearending2023/datasetfinal.xlsx").content); print("ok income")
except Exception as e: print("FAIL income", e)
