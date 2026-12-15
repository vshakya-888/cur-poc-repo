"""Word vs PDF content equality, TOC page check, claim scan."""
import os, re, json, collections
import fitz
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", os.environ.get("REPORT_OUT", "output"))
base = "MCSP232_Project_Report_Intelligent_Resume_Screening_and_Job_Recommendation_System"
docx = Document(os.path.join(OUT, base + ".docx"))
pdf = fitz.open(os.path.join(OUT, base + ".pdf"))

def walk(parent):
    for el in parent.iterchildren():
        if el.tag.endswith('}p'):
            yield Paragraph(el, docx).text
        elif el.tag.endswith('}tbl'):
            t = Table(el, docx)
            for r in t.rows:
                seen = set()
                for c in r.cells:
                    if id(c._tc) in seen: continue
                    seen.add(id(c._tc)); 
                    for p in c.paragraphs: yield p.text
dtext = "\n".join(walk(docx.element.body))
ptext = "\n".join(p.get_text() for p in pdf)
tok = lambda s: re.findall(r"[A-Za-z][A-Za-z0-9_\-']{2,}", s)
dw, pw = collections.Counter(tok(dtext)), collections.Counter(tok(ptext))
missing = {w: c for w, c in dw.items() if pw.get(w, 0) == 0}
print("DOCX words:", sum(dw.values()), "| PDF words:", sum(pw.values()))
print("distinct words in DOCX but absent from PDF:", len(missing), list(missing)[:15])
# fraction coverage
cov = sum(min(c, pw.get(w, 0)) for w, c in dw.items()) / sum(dw.values())
print(f"token coverage of DOCX text inside PDF: {cov:.4f}")

# TOC check: compare printed TOC numbers with measured pages
st = json.load(open(os.path.join(HERE, os.environ.get("STATE_FILE", "state.json"))))
toc_pages = [p.get_text() for p in pdf][:50]
tocblob = "\n".join(toc_pages)
bad = 0; checked = 0
for lvl, h in st["headings"]:
    if lvl > 2: continue
    label = st["pages"][h]
    pat = re.escape(re.sub(r"\s+", " ", h)[:40])
    m = re.search(pat + r"[^\n]*?\.{3,}\s*([A-Za-z0-9\-]+)", re.sub(r"[ \t]+", " ", tocblob))
    if m:
        checked += 1
        if m.group(1) != label: bad += 1
print(f"TOC entries cross-checked (levels 1-2): {checked}; mismatches: {bad}")

# claim scan
risky = re.compile(r"(\d+(?:\.\d+)?\s?%|accuracy|precision|recall|passed|tests? (?:were|was) (?:run|executed)|deployed|screenshot|measured|benchmark|users? (?:reported|said))", re.I)
ctx = []
for m in risky.finditer(dtext):
    s = dtext[max(0, m.start() - 60): m.end() + 60].replace("\n", " ")
    ctx.append(s)
print("risky-claim keyword hits:", len(ctx))
open(os.path.join(HERE, "claims_scan.txt"), "w").write("\n".join(ctx))
