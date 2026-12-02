"""Render the existing teaching companions as local A4 PDFs with Chrome."""

import argparse
import html
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

STYLE = """
@page {size:A4; margin:17mm 17mm 18mm}
* {box-sizing:border-box}
body {font:11pt/1.48 'DejaVu Sans',sans-serif; color:#152b3b; margin:0}
header {padding:0 0 5mm; margin-bottom:8mm; border-bottom:2pt solid #286a78}
header p {font:9.5pt/1.4 'DejaVu Sans',sans-serif;color:#314d60;margin:0 0 4mm}
h1 {font-size:21pt;line-height:1.19;margin:0}
h2 {font-size:14pt; break-after:avoid; margin:7mm 0 2mm; color:#1b5b69}
p {margin:0 0 3mm; orphans:2; widows:2}
p.item {margin:0 0 3.9mm}
p.task {padding-left:6mm; text-indent:-6mm}
pre {font:10.1pt/1.37 'DejaVu Sans Mono',monospace; white-space:pre-wrap;
     padding:3mm 5mm;border-left:2pt solid #5691a0; background:#eef4f7; break-inside:avoid}
code {font-family:'DejaVu Sans Mono',monospace}
"""


def inline(value):
    clean = html.escape(value)
    clean = re.sub(r"`([^`]+)`", r"<code>\1</code>", clean)
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", clean)


def document(markdown):
    first, body = markdown.split("\n", 1)
    title = first.removeprefix("# ")
    parts = []
    code = None
    for line in body.splitlines():
        if line.startswith("```"):
            if code is None:
                code = []
            else:
                parts.append("<pre>"+html.escape("\n".join(code))+"</pre>")
                code = None
        elif code is not None:
            code.append(line)
        elif line.startswith("## "):
            parts.append("<h2>"+inline(line.removeprefix("## "))+"</h2>")
        elif line.startswith("- "):
            parts.append('<p class="item">• '+inline(line[2:])+"</p>")
        elif match := re.match(r"^(\d+)\. (.*)", line):
            parts.append('<p class="item task"><strong>'+match[1]+".</strong> "+inline(match[2])+"</p>")
        elif line.strip():
            parts.append("<p>"+inline(line)+"</p>")
    if code is not None:
        raise ValueError("Unclosed source code example")
    return (f'<!doctype html><html lang="de"><meta charset="utf-8"><title>{html.escape(title)}</title>'
            f'<style>{STYLE}</style><header><p>Owli-AI · Industrierobotik II · BSc Ingenieur-Informatik</p>'
            f'<h1>{html.escape(title)}</h1></header><main>{"".join(parts)}</main></html>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--browser", required=True, type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    with TemporaryDirectory(prefix="dh-doc-") as directory:
        work = Path(directory)
        for name in ("formelsammlung", "uebungen", "musterloesungen"):
            source = args.episode / f"{name}.md"
            target = args.output.resolve() / f"{name}.pdf"
            page = work / f"{name}.html"
            page.write_text(document(source.read_text(encoding="utf-8")), encoding="utf-8")
            subprocess.run([str(args.browser), "--headless", "--no-sandbox", "--disable-gpu",
                            "--disable-background-networking", "--no-pdf-header-footer",
                            f"--user-data-dir={work / 'profile'}", f"--print-to-pdf={target}", page.as_uri()],
                           check=True)
            print(target)


if __name__ == "__main__":
    main()
