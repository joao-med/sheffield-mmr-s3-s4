"""Render the written report (Markdown) to HTML and PDF.

Usage:  python 06_report.py <project folder> [--only STEP ...]

Steps in this file (each one used to be a separate script; run in this order):
  build_report                 Step 13 - Turn the written report (Markdown) into an HTML page and a PDF.
"""
import argparse
import pathlib
import sys
import markdown
import matplotlib
import matplotlib.pyplot as plt
import re
import subprocess

matplotlib.use("Agg")  # draw figures to files, no window


def step_build_report(project_folder, args):
    """Step 13 - Turn the written report (Markdown) into an HTML page and a PDF.

The text of the report is edited by hand in report/<name>.md; this script
does not change it. It only:
  1. finds each equation written between "$$" lines and draws it as a PNG
     image (report/figures/eq1.png, eq2.png, ...),
  2. converts the Markdown to HTML with the images and a small style sheet,
  3. prints the HTML to PDF using Microsoft Edge in "headless" mode (no window)."""
    report_folder = project_folder / "report"
    figures_folder = report_folder / "figures"
    report_name = "Report_MMR_Sheffield"  # use "Report_MMR_Sheffield_simple" for the short version
    markdown_text = (report_folder / f"{report_name}.md").read_text(encoding="utf-8")
    equation_block = re.compile(r"^\$\$\s*\n(.*?)\n\$\$\s*$", re.M | re.S)
    equation_count = 0
    def equation_to_image(match):
        """Draw one equation to a PNG and return the HTML that shows it."""
        nonlocal equation_count
        equation_count += 1
        figure = plt.figure(figsize=(0.1, 0.1))  # tiny canvas; bbox_inches="tight" crops to the text
        figure.text(0, 0, f"${match.group(1).strip()}$", fontsize=15)
        figure.savefig(figures_folder / f"eq{equation_count}.png", dpi=220, bbox_inches="tight",
                       pad_inches=.06, transparent=True)
        plt.close(figure)
        return f'\n<div class="eq"><img src="figures/eq{equation_count}.png" alt="equation"></div>\n'
    body = markdown.markdown(equation_block.sub(equation_to_image, markdown_text),
                             extensions=["tables", "md_in_html"])
    style_sheet = """body{font-family:Georgia,'Times New Roman',serif;font-size:10.5pt;line-height:1.45;max-width:760px;margin:0 auto;color:#111}
    h1{font-size:19pt;line-height:1.2;margin:0 0 4px}h2{font-size:14pt;border-bottom:1px solid #999;padding-bottom:3px;margin-top:26px}h3{font-size:11.5pt;margin-top:18px}
    img{max-width:100%}.eq{text-align:center;margin:10px 0}.eq img{zoom:.36}
    table{border-collapse:collapse;width:100%;font-size:8.8pt;margin:10px 0}th,td{border:1px solid #bbb;padding:3px 5px;text-align:left;vertical-align:top}th{background:#eee}
    p>em{font-size:9pt;color:#333}p img{display:block;margin:12px auto 2px}li{margin-bottom:3px}@page{size:A4;margin:18mm 16mm}h2,h3{break-after:avoid}p:has(>img){break-inside:avoid}"""
    html = (f"<!doctype html><html><head><meta charset='utf-8'><title>MMR coverage in Sheffield</title>"
            f"<style>{style_sheet}</style></head><body>{body}</body></html>")
    (report_folder / f"{report_name}.html").write_text(html, encoding="utf-8")
    edge_program = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    profile_folder = project_folder / "results" / "edgeprofile"
    pdf_file = report_folder / f"{report_name}.pdf"
    subprocess.run([edge_program, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--user-data-dir={profile_folder}", f"--print-to-pdf={pdf_file}",
                    (report_folder / f"{report_name}.html").as_uri()], check=True, timeout=180)
    print("built, equations:", equation_count)


STEPS = {
    "build_report": step_build_report,
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("project_folder", type=pathlib.Path)
    parser.add_argument("--only", nargs="+", choices=list(STEPS), help="run only these steps")
    args = parser.parse_args()
    for name in args.only or STEPS:
        print("=== step", name)
        STEPS[name](args.project_folder, args)
