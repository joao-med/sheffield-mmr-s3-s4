import re, pathlib, sys, subprocess, markdown, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Source of truth is report/Report_MMR_Sheffield.md (edited by hand); this script only renders it to HTML and PDF.
M = pathlib.Path(sys.argv[1])
RP = M / "report"
FG = RP / "figures"
NAME = sys.argv[2] if len(sys.argv) > 2 else "Report_MMR_Sheffield"
MD = (RP / f"{NAME}.md").read_text(encoding="utf-8")
BLOCK = re.compile(r"^\$\$\s*\n(.*?)\n\$\$\s*$", re.M | re.S)
n = 0


def eq_html(m):
    global n
    n += 1
    fig = plt.figure(figsize=(0.1, 0.1))
    fig.text(0, 0, f"${m.group(1).strip()}$", fontsize=15)
    fig.savefig(FG / f"eq{n}.png", dpi=220, bbox_inches="tight", pad_inches=.06, transparent=True)
    plt.close(fig)
    return f'\n<div class="eq"><img src="figures/eq{n}.png" alt="equation"></div>\n'


body = markdown.markdown(BLOCK.sub(eq_html, MD), extensions=["tables", "md_in_html"])
css = """body{font-family:Georgia,'Times New Roman',serif;font-size:10.5pt;line-height:1.45;max-width:760px;margin:0 auto;color:#111}
h1{font-size:19pt;line-height:1.2;margin:0 0 4px}h2{font-size:14pt;border-bottom:1px solid #999;padding-bottom:3px;margin-top:26px}h3{font-size:11.5pt;margin-top:18px}
img{max-width:100%}.eq{text-align:center;margin:10px 0}.eq img{zoom:.36}
table{border-collapse:collapse;width:100%;font-size:8.8pt;margin:10px 0}th,td{border:1px solid #bbb;padding:3px 5px;text-align:left;vertical-align:top}th{background:#eee}
p>em{font-size:9pt;color:#333}p img{display:block;margin:12px auto 2px}li{margin-bottom:3px}@page{size:A4;margin:18mm 16mm}h2,h3{break-after:avoid}p:has(>img){break-inside:avoid}"""
html = f"<!doctype html><html><head><meta charset='utf-8'><title>MMR coverage in Sheffield</title><style>{css}</style></head><body>{body}</body></html>"
(RP / f"{NAME}.html").write_text(html, encoding="utf-8")
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={M / "results" / "edgeprofile"}", f"--print-to-pdf={RP / f"{NAME}.pdf"}", (RP / f"{NAME}.html").as_uri()], check=True, timeout=180)
print("built, equations:", n)
