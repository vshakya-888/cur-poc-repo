import re
def load(fn): return open(fn, encoding="utf-8").read()
def save(fn, t): open(fn, "w", encoding="utf-8").write(t)
def rep(t, old, new, count=1):
    if old not in t:
        raise SystemExit("NOT FOUND: " + old[:90])
    return t.replace(old, new) if count == 0 else t.replace(old, new, count)
def line_replace(t, needle, newline):
    lines = t.split("\n"); hit = [i for i, l in enumerate(lines) if needle in l]
    if len(hit) != 1:
        raise SystemExit(f"line match {len(hit)} for: {needle[:80]}")
    lines[hit[0]] = newline; return "\n".join(lines)
def drop_line(t, needle):
    lines = t.split("\n"); hit = [i for i, l in enumerate(lines) if needle in l]
    if len(hit) != 1:
        raise SystemExit(f"drop match {len(hit)} for: {needle[:80]}")
    del lines[hit[0]]; return "\n".join(lines)
def drop_status(t):
    return re.sub(r"^[ \t]*d\.status\(.*\)\n", "", t, flags=re.M)
