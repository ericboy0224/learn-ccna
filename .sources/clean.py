"""vtt -> plain text. Usage: python3 -I clean.py  (reads transcripts/*.en.vtt, writes text/<id>.txt)"""
import re, pathlib
src = pathlib.Path(__file__).parent
out = src / "text"; out.mkdir(exist_ok=True)
for f in sorted((src / "transcripts").glob("*.en.vtt")):
    lines, prev = [], ""
    for l in f.read_text(encoding="utf-8").splitlines():
        l = re.sub(r"<[^>]+>", "", l).strip()
        if not l or "-->" in l or l.startswith(("WEBVTT", "Kind:", "Language:", "NOTE")) or l == prev:
            continue
        lines.append(l); prev = l
    (out / (f.name.split(".")[0] + ".txt")).write_text(" ".join(lines), encoding="utf-8")
