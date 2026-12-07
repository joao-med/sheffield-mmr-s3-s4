# MMR coverage inequalities in Sheffield, focus on S3 and S4

Open-data analysis for SMP466 Critical Reflections in Global Health (Part 2). Public for verification.

- `S3_S4_resumo.md`: summary of results and data sources with download links (section 5).
- `S3_S4_gap_coverage.md`: working decisions.
- `analysis/`: scripts, numbered in run order (`01_download.py` fetches the raw data into `data/raw/`, which is not in this repo because of size).
- `results/`: output tables. `report/`: report and figures.

Run example: `python analysis/01_download.py .`, then the numbered scripts. Python 3 with pandas, numpy, geopandas, matplotlib, statsmodels, requests.

Data sources and links: see section 5 of `S3_S4_resumo.md`.
