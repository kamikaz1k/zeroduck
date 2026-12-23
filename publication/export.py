"""Package a self-contained HTML article and a small, reproducible media kit."""
from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import csv
import re
import subprocess
import sys

import markdown

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "output"
CHARTS = ["figures/01-headline.png", "figures/02-all-queries.png",
          "figures/03-time-saved.png", "figures/04-complete-passes.png"]
DOWNLOADS = {"queries.csv": "Query summaries", "pairs.csv": "864 pairs",
             "passes.csv": "372 passes", "metrics.json": "All metrics",
             "replay.json": "Answer checks"}


def embed(name):
    mime = {".png": "image/png", ".csv": "text/csv", ".json": "application/json"}[Path(name).suffix]
    return f"data:{mime};base64," + b64encode((HERE/name).read_bytes()).decode("ascii")


def render(text, method=False):
    markup = markdown.markdown(text, extensions=["tables", "fenced_code"])
    body = ET.fromstring("<root>" + markup + "</root>")
    for link in body.iter("a"):
        url = link.attrib["href"]
        if not url.startswith("https://"):
            assert (HERE / url.partition("#")[0]).is_file(), url
            link.tag = "span"
            link.attrib.clear()
    for i, block in enumerate(list(body)):
        if block.tag == "h2":
            if method:
                block.tag = "h3"
            elif block.text == "How much of that is proved?":
                block.set("id", "proofs")
        if block.tag == "table":
            body.remove(block)
            wrapper = ET.Element("div", {"class": "scroller", "tabindex": "0",
                                         "role": "region", "aria-label": body[i-1].text})
            wrapper.append(block)
            body.insert(i, wrapper)
    images = list(body.iter("img"))
    assert [x.attrib["src"] for x in images] == ([] if method else CHARTS)
    for n, img in enumerate(images):
        parent = next(block for block in body if img in list(block))
        assert parent.tag == "p" and len(parent) == 1
        parent.tag = "figure"
        img.set("src", embed(CHARTS[n]))
        img.set("width", "1600")
        img.set("height", "1600" if n == 1 else "1000")
        ET.SubElement(parent, "figcaption").text = img.attrib["alt"]
    return "\n".join(ET.tostring(x, encoding="unicode", method="html") for x in body)


def results():
    with (HERE/"queries.csv").open() as f:
        rows = sorted(csv.DictReader(f), key=lambda q: -float(q["median_paired"]))
    cells = []
    for q in rows:
        cells.append(f'<tr><td>{escape(q["label"])}</td><td>{float(q["duckdb_ms"]):,.2f}</td>'
                     f'<td>{float(q["zeroduck_ms"]):,.2f}</td><td>{float(q["median_paired"]):.2f}×</td></tr>')
    return ('<div class="scroller" tabindex="0" role="region" aria-label="Query times">'
            '<table><thead><tr><th>Query</th><th>DuckDB</th><th>ZeroDuck</th><th>Speedup</th></tr></thead>'
            '<tbody>' + "\n".join(cells) + '</tbody></table></div>')


def article():
    source = (HERE/"README.md").read_text().partition("\n[Measurement details and reproduction]")[0]
    method = (HERE/"method.md").read_text()
    method = method[method.index("## What the ratios mean"):method.index("## Repeat the answer checks")]
    template = (HERE/"article.html.in").read_text()
    replacements = dict(TITLE=escape(source.splitlines()[0][2:]), ARTICLE=render(source),
                        METHOD=render(method, method=True), TABLE=results(),
                        DATA="\n".join(f'<a href="{embed(name)}" download="{name}">{title}</a>'
                                       for name, title in DOWNLOADS.items()))
    for key, value in replacements.items():
        tag = f"@@{key}@@"
        assert template.count(tag) == 1
        template = template.replace(tag, value)
    assert "@@" not in template and 'id="proofs"' in template
    assert template.count("data:image/png;") == 4 and "<script" not in template
    assert all(x.startswith(("#", "https://", "data:")) for x in re.findall('(?:href|src)="([^"]+)"', template))
    return template.encode("utf-8")


def kit(page):
    thread = (HERE/"thread.md").read_text().replace("(README.md)", "(ZeroDuck.html)").replace(
        "(method.md)", "(ZeroDuck.html#method)")
    blocks = re.findall(r"\x60{3}text\n(.*?)\n\x60{3}", thread, re.S)
    assert len(blocks) == 8
    for i, block in enumerate(blocks, 1):
        assert block.startswith(f"{i}/8 ") and sum(1+(ord(c) > 255) for c in block) <= 280
    files = {"ZeroDuck.html": page, "thread.md": thread.encode(),
             "posts.txt": "\n\n\n".join(blocks).encode()}
    for name in [*DOWNLOADS, *CHARTS, "recalculate.py"]:
        files[name] = (HERE/name).read_bytes()
    files["Read me.txt"] = (
        "Open ZeroDuck.html in a browser. The article, charts and measurement notes work offline.\n"
        "The thread draft and image descriptions are in thread.md. posts.txt contains just the eight posts.\n"
        "For the arithmetic, run python3 recalculate.py here using Python 3.10 or newer.\n"
        "It checks pairs.csv, passes.csv, queries.csv and metrics.json with the Python standard library.\n"
        "All times in pairs.csv and passes.csv use microseconds. See the article for definitions.\n"
        "replay.json records the separate answer replay on 140 Parquet files. No datasets are included.\n"
    ).encode()
    for name, data in files.items():
        if not name.endswith(".png"):
            assert all(p not in data.lower() for p in (b"/users/", b"file://", b"kamikaz1k/", b"../")), name
    files["checksums.sha256"] = "".join(f"{sha256(data).hexdigest()}  {name}\n"
                                        for name, data in files.items()).encode()
    output = OUT / "ZeroDuck-media.zip"
    with ZipFile(output, "w") as z:
        for name, data in files.items():
            info = ZipInfo("ZeroDuck/" + name, date_time=(2026, 12, 23, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(output) as z:
        assert z.testzip() is None and len(z.namelist()) == len(files)
        for name, data in files.items():
            assert z.read("ZeroDuck/" + name) == data
    return output


def main():
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    for check in ("audit.py", "evidence.py", "recalculate.py"):
        subprocess.run([sys.executable, HERE / check], stdout=subprocess.DEVNULL, check=True)
    OUT.mkdir(exist_ok=True)
    page = article()
    media = kit(page)
    path = OUT / "ZeroDuck.html"
    path.write_bytes(page)
    for file in (path, media):
        print(f"{file.name}   {file.stat().st_size:,} bytes   {sha256(file.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
