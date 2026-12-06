#!/usr/bin/env python3
"""Render PROMPT_HISTORY.md to PROMPT_HISTORY.pdf (stdlib + headless Chrome, throwaway profile).
    python3 -I tools/make_prompt_pdf.py [input.md] [output.pdf]"""
import html
import os
import re
import subprocess
import sys
import tempfile

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CSS = """
body{font:11pt/1.45 -apple-system,Helvetica,Arial,sans-serif;max-width:46em;margin:0 auto;color:#111}
h1{font-size:19pt;border-bottom:2px solid #333;padding-bottom:.2em}
h2{font-size:12.5pt;margin:1.4em 0 .3em;color:#1a3d7c;page-break-after:avoid}
blockquote{margin:.4em 0;padding:.5em .9em;background:#f3f5f8;border-left:4px solid #1a3d7c;white-space:pre-wrap;page-break-inside:avoid}
p{margin:.4em 0} code{background:#eee;padding:0 .25em;border-radius:3px;font-size:90%}
"""


def inline(s):
    s = html.escape(s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)


def convert(md):
    out, para, quote = [], [], []

    def flush():
        if para:
            out.append("<p>" + "<br>".join(inline(l) for l in para) + "</p>")
            para.clear()
        if quote:
            out.append("<blockquote>" + html.escape("\n".join(quote)) + "</blockquote>")
            quote.clear()

    for line in md.split("\n"):
        if line.startswith("## "):
            flush(); out.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.startswith("# "):
            flush(); out.append(f"<h1>{inline(line[2:])}</h1>")
        elif line.startswith(">"):
            if para:
                flush()
            quote.append(line[1:].lstrip(" ") if line[1:2] == " " else line[1:])
        elif line.strip() in ("", "---"):
            flush()
        else:
            if quote:
                flush()
            para.append(line.rstrip())
    flush()
    return f"<!doctype html><meta charset=utf-8><style>{CSS}</style>" + "\n".join(out)


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "PROMPT_HISTORY.md"
    dst = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else "PROMPT_HISTORY.pdf")
    with tempfile.TemporaryDirectory() as d:
        page = os.path.join(d, "p.html")
        open(page, "w", encoding="utf-8").write(convert(open(src, encoding="utf-8").read()))
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={d}/profile",
                        "--no-pdf-header-footer", f"--print-to-pdf={dst}", "file://" + page],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    print("wrote", dst, os.path.getsize(dst) // 1024, "KB")
