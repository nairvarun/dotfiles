# /// script
# requires-python = ">=3.10"
# dependencies = ["pypandoc_binary>=1.13", "pyyaml>=6"]
# ///
"""Export KEP documents (README.md + kep.yaml) to .docx and/or .pdf.

Usage:
  uv run kep_export.py PATH [PATH ...] [--pdf each|combined|both] [--docx each|combined|both]
                       [--out DIR] [--title TITLE] [--reference-doc FILE]

PATH is a KEP directory (holding README.md), a KEP README.md, or a directory of KEP
directories (e.g. keps/). PDF is rendered by pandoc -> HTML -> headless Chrome.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

import pypandoc
import yaml

DEFAULT_OUT = Path.home() / "Downloads" / "kep-exports"
PANDOC_FROM = (
    "markdown+task_lists+pipe_tables+lists_without_preceding_blankline"
    "+autolink_bare_uris-yaml_metadata_block-implicit_figures-tex_math_dollars"
)

CSS = """
@page { size: A4; margin: 18mm 16mm;
        @bottom-right { content: "Page " counter(page) " of " counter(pages); font: 8.5pt sans-serif; color: #666; } }
body { font-family: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; font-size: 10.5pt;
       line-height: 1.45; color: #1f2328; max-width: none; margin: 0; }
h1 { font-size: 20pt; border-bottom: 1px solid #d0d7de; padding-bottom: .2em; }
h2 { font-size: 15pt; border-bottom: 1px solid #d0d7de; padding-bottom: .15em; margin-top: 1.6em; }
h3 { font-size: 12.5pt; } h4 { font-size: 11pt; } h5, h6 { font-size: 10.5pt; }
h6 { color: #1f2328; font-style: italic; }
h1, h2, h3, h4, h5, h6 { break-after: avoid; }
code { font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 9pt;
       background: #f3f4f6; padding: .1em .3em; border-radius: 3px; }
pre { background: #f6f8fa; padding: .7em; border-radius: 4px; overflow-x: auto;
      white-space: pre-wrap; word-break: break-word; break-inside: avoid; }
pre code { background: none; padding: 0; }
table { border-collapse: collapse; margin: .8em 0; font-size: 9.5pt; }
th, td { border: 1px solid #d0d7de; padding: .3em .6em; vertical-align: top; text-align: left; }
th { background: #f6f8fa; }
table.kep-meta { width: 100%; } table.kep-meta th { width: 12em; font-weight: 600; }
header#title-block-header h1.title { margin-top: 0; }
blockquote { margin: .8em 0; padding: .4em .9em; border-left: 4px solid #d0d7de; color: #444; }
blockquote.unresolved { border-left-color: #d4a72c; background: #fff8c5; color: #1f2328; }
nav#TOC { border: 1px solid #d0d7de; padding: .5em 1em; margin-bottom: 1.5em; }
nav#TOC > ul { padding-left: 1em; } nav#TOC ul { list-style: none; }
.page-break { break-before: page; }
"""

TOC_BLOCK = re.compile(r"<!--\s*toc\s*-->.*?<!--\s*/toc\s*-->", re.S | re.I)
COMMENT = re.compile(r"<!--.*?-->", re.S)
UNRESOLVED = re.compile(r"<<\[UNRESOLVED\s*(.*?)\s*\]>>\s*\n(.*?)<<\[/UNRESOLVED\]>>", re.S)
FENCE = re.compile(r"^\s*(```|~~~)")


def find_keps(paths: list[str]) -> list[Path]:
    found: list[Path] = []
    for raw in paths:
        p = Path(raw).expanduser().resolve()
        if p.is_file():
            found.append(p)
        elif (p / "README.md").is_file() and not any(
            (c / "README.md").is_file() and (c / "kep.yaml").is_file() for c in p.iterdir() if c.is_dir()
        ):
            found.append(p / "README.md")
        elif p.is_dir():
            subs = [c / "README.md" for c in p.iterdir() if c.is_dir() and (c / "README.md").is_file()]
            subs = [s for s in subs if (s.parent / "kep.yaml").is_file()] or subs
            if not subs:
                sys.exit(f"no KEPs found under {p}")
            found.extend(sorted(subs, key=lambda s: kep_sort_key(s.parent.name)))
        else:
            sys.exit(f"not found: {p}")
    return found


def kep_sort_key(name: str) -> tuple[int, str]:
    m = re.match(r"(\d+)", name)
    return (int(m.group(1)) if m else 10**9, name)


def transform_prose(text: str, fmt: str) -> str:
    text = TOC_BLOCK.sub("", text)
    text = COMMENT.sub("", text)

    def unresolved(m: re.Match) -> str:
        topic = m.group(1).strip() or "open question"
        body = m.group(2).strip()
        if fmt == "html":
            inner = pypandoc.convert_text(body, "html5", format=PANDOC_FROM)
            return (f'\n<blockquote class="unresolved"><p><strong>⚠ UNRESOLVED: {topic}</strong></p>'
                    f"\n{inner}</blockquote>\n")
        quoted = "\n".join("> " + ln if ln.strip() else ">" for ln in body.splitlines())
        return f"\n> **⚠ UNRESOLVED: {topic}**\n>\n{quoted}\n"

    return UNRESOLVED.sub(unresolved, text)


def preprocess(md: str, fmt: str) -> str:
    """Strip comments / convert UNRESOLVED outside fenced code blocks only."""
    out, chunk, in_fence, marker = [], [], False, ""
    for line in md.splitlines(keepends=True):
        m = FENCE.match(line)
        if not in_fence and m:
            out.append(transform_prose("".join(chunk), fmt)); chunk = []
            in_fence, marker = True, m.group(1)
            out.append(line)
        elif in_fence:
            out.append(line)
            if line.strip().startswith(marker):
                in_fence = False
        else:
            chunk.append(line)
    out.append(transform_prose("".join(chunk), fmt))
    return re.sub(r"\n{3,}", "\n\n", "".join(out))


def fmt_value(v) -> str:
    if v is None or v == "" or v == []:
        return "—"
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, list):
        return ", ".join(fmt_value(x) for x in v)
    if isinstance(v, dict):
        return "; ".join(f"{k}: {fmt_value(x)}" for k, x in v.items() if x not in (None, "", []))
    return str(v)


def metadata_table(kep_dir: Path, fmt: str) -> str:
    f = kep_dir / "kep.yaml"
    if not f.is_file():
        return ""
    try:
        meta = yaml.safe_load(f.read_text()) or {}
    except yaml.YAMLError as e:
        print(f"warning: could not parse {f}: {e}", file=sys.stderr)
        return ""
    rows = [(str(k), fmt_value(v)) for k, v in meta.items() if k != "title"]
    if not rows:
        return ""
    if fmt == "html":
        esc = lambda x: x.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        body = "".join(f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in rows)
        return f'<table class="kep-meta">{body}</table>\n'
    lines = [f"| {k} | {v.replace('|', chr(92) + '|')} |" for k, v in rows]
    return "| Field | Value |\n|---|---|\n" + "\n".join(lines) + "\n"


def kep_markdown(readme: Path, fmt: str, keep_h1: bool = False) -> tuple[str, str]:
    """Return (title, body). The H1 becomes the document title unless keep_h1 (combined docs)."""
    md = preprocess(readme.read_text(), fmt)
    table = metadata_table(readme.parent, fmt)
    m = re.search(r"^# (.+)$", md, re.M)
    title = m.group(1).strip() if m else readme.parent.name
    if m and keep_h1:
        md = md[: m.end()] + "\n\n" + table + "\n" + md[m.end():]
    elif m:
        md = table + "\n" + md[: m.start()] + md[m.end():]
    else:
        md = table + "\n" + md
    return title, md


def page_break(fmt: str) -> str:
    if fmt == "docx":
        return '\n```{=openxml}\n<w:p><w:r><w:br w:type="page"/></w:r></w:p>\n```\n'
    return '\n<div class="page-break"></div>\n'


def find_chrome() -> str | None:
    if os.environ.get("KEP_CHROME"):
        return os.environ["KEP_CHROME"]
    for c in [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    ]:
        if Path(c).exists():
            return c
    for c in ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge"]:
        if shutil.which(c):
            return shutil.which(c)
    return None


def render(md: str, title: str, resource_dirs: list[Path], fmt: str, out: Path,
           reference_doc: str | None, tmp: Path, toc_depth: int = 3) -> None:
    res_path = os.pathsep.join(str(d) for d in resource_dirs)
    common = ["--toc", f"--toc-depth={toc_depth}", f"--resource-path={res_path}",
              "--metadata", "toc-title=Contents", "--metadata", f"title={title}"]
    if fmt == "docx":
        extra = common[:]
        if reference_doc:
            extra.append(f"--reference-doc={reference_doc}")
        pypandoc.convert_text(md, "docx", format=PANDOC_FROM, outputfile=str(out), extra_args=extra)
        return
    chrome = find_chrome()
    if not chrome:
        sys.exit("PDF needs Google Chrome, Chromium, Edge or Brave (or set KEP_CHROME). Use --docx instead.")
    css = tmp / "kep.css"
    css.write_text(CSS)
    html = tmp / (out.stem + ".html")
    extra = common + ["--standalone", "--embed-resources", f"--css={css}"]
    pypandoc.convert_text(md, "html5", format=PANDOC_FROM, outputfile=str(html), extra_args=extra)
    cmd = [chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
           "--run-all-compositor-stages-before-draw", "--no-first-run", "--no-default-browser-check", f"--user-data-dir={tmp / 'chrome-profile'}",
           f"--print-to-pdf={out}", html.as_uri()]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if r.returncode != 0 or not out.exists():
        sys.exit(f"Chrome PDF export failed ({r.returncode}):\n{r.stderr[-2000:]}")


def slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", s).strip("-") or "keps"


def kep_summary(readme: Path) -> dict:
    """Index data for the cover page: number, title, status, owner, updated, open questions."""
    meta = {}
    f = readme.parent / "kep.yaml"
    if f.is_file():
        try:
            meta = yaml.safe_load(f.read_text()) or {}
        except yaml.YAMLError:
            pass
    text = readme.read_text()
    m = re.search(r"^# (.+)$", text, re.M)
    title = meta.get("title") or (m.group(1).strip() if m else readme.parent.name)
    topics = [t.strip() or "open question" for t in re.findall(r"<<\[UNRESOLVED\s*(.*?)\s*\]>>", text)]
    return {
        "num": meta.get("kep-number", readme.parent.name.split("-")[0]),
        "title": title,
        "status": meta.get("status", "—"),
        "owner": meta.get("owning-team") or meta.get("owning-sig") or "—",
        "updated": meta.get("last-updated") or meta.get("creation-date") or "—",
        "open": topics,
    }


def cover_markdown(readmes: list[Path], fmt: str) -> str:
    rows = [kep_summary(r) for r in readmes]
    cell = lambda x: str(x).replace("|", "\\|")
    lines = [f"Generated {date.today().isoformat()} from `{display_root(readmes)}`.", "",
             "| KEP | Title | Status | Owner | Last updated | Open questions |", "|---|---|---|---|---|---|"]
    lines += [f"| {cell(r['num'])} | {cell(r['title'])} | {cell(r['status'])} | {cell(r['owner'])} "
              f"| {cell(r['updated'])} | {len(r['open'])} |" for r in rows]
    opens = [(r, t) for r in rows for t in r["open"]]
    if opens:
        lines += ["", "**Open questions**", ""] + [f"- KEP-{r['num']}: {t}" for r, t in opens]
    return "\n".join(lines) + "\n"


def common_root(readmes: list[Path]) -> str:
    try:
        return os.path.commonpath([str(r.parent.parent) for r in readmes])
    except ValueError:
        return ""


def git_top(path: Path) -> Path | None:
    try:
        out = subprocess.run(["git", "-C", str(path), "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True).stdout.strip()
    except OSError:
        return None
    return Path(out) if out else None


def repo_name(top: Path) -> str:
    """Repo name from the origin remote (e.g. sm-baseimages), else the checkout's folder name."""
    try:
        url = subprocess.run(["git", "-C", str(top), "remote", "get-url", "origin"],
                             capture_output=True, text=True).stdout.strip()
    except OSError:
        url = ""
    name = re.sub(r"\.git$", "", url.rstrip("/").rsplit("/", 1)[-1].rsplit(":", 1)[-1]) if url else ""
    return name or top.name


def display_root(readmes: list[Path]) -> str:
    root = Path(common_root(readmes))
    top = git_top(root)
    return f"{repo_name(top)}/{root.relative_to(top)}" if top else root.name


def default_title(readmes: list[Path]) -> str:
    root = Path(common_root(readmes))
    top = git_top(root)
    return f"{repo_name(top) if top else root.name} KEPs"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--pdf", choices=["each", "combined", "both"], help="PDF per KEP, one combined, or both")
    ap.add_argument("--docx", choices=["each", "combined", "both"], help="docx per KEP, one combined, or both")
    ap.add_argument("--format", choices=["docx", "pdf", "both"], help="(legacy) same as --pdf/--docx each")
    ap.add_argument("--combine", action="store_true", help="(legacy) with --format: combined instead of each")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help=f"output directory (default {DEFAULT_OUT})")
    ap.add_argument("--title", help="title of combined documents (default '<repo> KEPs')")
    ap.add_argument("--reference-doc", help="pandoc reference .docx for Word styling")
    a = ap.parse_args()

    jobs: list[tuple[str, str]] = []  # (fmt, mode)
    if a.format:
        mode = "combined" if a.combine else "each"
        jobs += [(f, mode) for f in (["docx", "pdf"] if a.format == "both" else [a.format])]
    for fmt, choice in (("pdf", a.pdf), ("docx", a.docx)):
        if choice:
            jobs += [(fmt, m) for m in (["each", "combined"] if choice == "both" else [choice])]
    if not jobs:
        jobs = [("pdf", "each")]

    readmes = find_keps(a.paths)
    out_dir = Path(a.out).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    with tempfile.TemporaryDirectory(prefix="kep-export-") as t:
        tmp = Path(t)
        for fmt, mode in dict.fromkeys(jobs):
            pre = "html" if fmt == "pdf" else "docx"
            if mode == "combined":
                title = a.title or default_title(readmes)
                parts = [cover_markdown(readmes, pre)] + [kep_markdown(r, pre, keep_h1=True)[1] for r in readmes]
                out = out_dir / f"{slug(title)}-{date.today().isoformat()}.{fmt}"
                render(page_break(fmt).join(parts), title, [r.parent for r in readmes], fmt, out,
                       a.reference_doc, tmp, toc_depth=1)
                written.append(out)
            else:
                for r in readmes:
                    name = r.parent.name if r.name == "README.md" else r.stem
                    out = out_dir / f"{slug(name)}.{fmt}"
                    title, md = kep_markdown(r, pre)
                    render(md, title, [r.parent], fmt, out, a.reference_doc, tmp)
                    written.append(out)

    for w in written:
        print(w)


if __name__ == "__main__":
    main()
