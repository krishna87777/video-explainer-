"""Extract one chapter of a PDF book to a text file, one line per PDF line, with page markers.

usage: python3 extract_chapter.py <book.pdf> <chapter_number> <out.txt>
       python3 extract_chapter.py <book.pdf> --toc            (list level-1 TOC entries)

Chapter page ranges come from the PDF's level-1 TOC (chapter N runs until chapter N+1 starts).
Needs pymupdf (installed for system python3, not the project venv).
"""
import sys
import pymupdf

pdf = sys.argv[1]
d = pymupdf.open(pdf)
toc = [(t, p) for lvl, t, p in d.get_toc() if lvl == 1]
if sys.argv[2] == "--toc":
    for i, (t, p) in enumerate(toc, 1):
        print(f"{i:2d}  p{p:<4d} {t}")
    sys.exit()

n, out = int(sys.argv[2]), sys.argv[3]
chapters = [(t, p) for t, p in toc if t.split(".")[0].strip().isdigit()]
title, start = chapters[n - 1]
end = chapters[n][1] - 1 if n < len(chapters) else d.page_count
lines = []
for p in range(start - 1, end):
    lines.append(f"=== PAGE {p + 1} ===")
    for b in d[p].get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"]).strip()
            if t:
                lines.append(t)
open(out, "w").write("\n".join(lines))
print(f"{title}: pages {start}-{end}, {len(lines)} lines -> {out}")
