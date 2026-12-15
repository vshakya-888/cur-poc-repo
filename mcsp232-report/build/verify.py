"""Consistency checks on the built report (references, numbering, placeholders, page counts)."""
import json, os, re, sys, collections
import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", os.environ.get("REPORT_OUT", "output"))
pdf = [f for f in os.listdir(OUT) if f.endswith(".pdf") and f.startswith("MCSP232_Project_Report")][0]
doc = fitz.open(os.path.join(OUT, pdf))
state = json.load(open(os.path.join(HERE, os.environ.get("STATE_FILE", "state.json"))))
problems = []

texts = [p.get_text() for p in doc]
full = "\n".join(texts)

# headings numbers
nums = set()
for lvl, h in state["headings"]:
    m = re.match(r"^(\d+(?:\.\d+){0,2}|[A-Z](?:\.\d+){0,2})\s", h)
    if m:
        nums.add(m.group(1))
    m2 = re.match(r"^Appendix ([A-Z])\s", h)
    if m2:
        nums.add(m2.group(1))

# 1. section references
bad = collections.Counter()
for m in re.finditer(r"Sec\.\s*(\d+(?:\.\d+){1,2})(?:\s*[–-]\s*(\d+(?:\.\d+){1,2}))?", full):
    for g in (m.group(1), m.group(2)):
        if g and g not in nums:
            bad[g] += 1
for k, v in sorted(bad.items()):
    problems.append(f"section reference Sec. {k} does not exist ({v}x)")
for m in re.finditer(r"Chapter\s+(\d+)", full):
    if m.group(1) not in nums:
        problems.append(f"Chapter {m.group(1)} reference invalid")

# 2. unresolved refs
if "??" in full:
    problems.append(f"unresolved '??' cross-references: {full.count('??')}")
for m in re.finditer(r"Figure Figure|Table Table", full):
    problems.append("duplicated 'Figure Figure' / 'Table Table'")
    break

# 3. page labels in TOC
unres = [k for k, v in state["pages"].items() if v in ("?", "0")]
if unres:
    problems.append(f"headings without page: {unres[:5]}")
unres = [k for k, v in state["caps"].items() if v in ("?", "0")]
if unres:
    problems.append(f"captions without page: {unres[:5]}")

# 4. placeholders
ph = collections.Counter()
for m in re.finditer(r"\[([A-Z][A-Z0-9 .,/\-–—:’'()]{3,})\]", full):
    ph[m.group(1)] += 1

# 5. page counts per part
labels = []
for t in texts:
    m = re.findall(r"Page\s+(A-\d+|[ivxlcdm]+|\d+)\s*$", t.strip(), flags=re.M)
    labels.append(m[-1] if m else None)
partA = sum(1 for l in labels if l and l.startswith("A-"))
roman = sum(1 for l in labels if l and re.fullmatch(r"[ivxlcdm]+", l))
body = sum(1 for l in labels if l and l.isdigit())
cover = sum(1 for l in labels if l is None)

# chapter page spans
ch_start = {}
for (lvl, h) in state["headings"]:
    if lvl == 1:
        ch_start[h] = state["pages"][h]
body_heads = [(h, state["pages"][h]) for lvl, h in state["headings"] if lvl == 1 and state["pages"][h].isdigit()]
spans = []
for i, (h, p) in enumerate(body_heads):
    nxt = int(body_heads[i + 1][1]) if i + 1 < len(body_heads) else body + 1
    spans.append((h, int(p), nxt - int(p)))

print(f"PDF pages: {len(doc)} | cover {cover} | Part A {partA} | front matter {roman} | body {body}")
for h, p, n in spans:
    print(f"   {h[:70]:70s} starts p.{p:>3}  {n:>3} pages")
code_pages = [n for h, p, n in spans if h.startswith("4 ")]
if code_pages:
    print(f"Body excluding Chapter 4 (coding): {body - code_pages[0]} pages ; excluding also appendix/glossary/bibliography/CD:",
          sum(n for h, p, n in spans if re.match(r"^\d+\s", h) and not h.startswith("4 ")))
print("Figures:", len(state["figs"]), "Tables:", len(state["tabs"]), "Headings:", len(state["headings"]), "Citations:", len(re.findall(r"\[\d+(?:, \d+)*\]", full)))
print("Placeholder-like tokens (unique):", len(ph))
if problems:
    print("PROBLEMS:")
    for p in problems:
        print("  -", p)
else:
    print("No cross-reference problems found.")
