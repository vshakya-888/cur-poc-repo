"""Checks fidelity to the approved synopsis: reproduced text unchanged, title consistent, objectives verbatim."""
import glob, re, sys, os
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
SYN = "/home/ubuntu/.cursor/projects/agent-repos-cur-poc-repo/uploads/MCSP-232_Synopsis_875c.docx"
TITLE = "Intelligent Resume Screening and Job Recommendation System"

def items(doc):
    out = []
    for el in doc.element.body.iterchildren():
        if el.tag.endswith('}p'):
            t = Paragraph(el, doc).text.strip()
            if t: out.append(t)
        elif el.tag.endswith('}tbl'):
            for r in Table(el, doc).rows:
                for c in r.cells:
                    t = c.text.strip()
                    if t: out.append(t)
    return out

def run():
    syn = Document(SYN); rep = Document(glob.glob(os.path.join(HERE, "..", os.environ.get("REPORT_OUT", "output"), "MCSP232_Project_Report*.docx"))[0])
    s_items = items(syn)
    r_text = "\n".join(items(rep))
    norm = lambda s: re.sub(r"\s+", " ", s.replace("•", "").replace("\u00a0", " ")).strip()
    r_norm = norm(r_text)
    # the reproduced synopsis starts at its own heading in Part A
    missing = [s for s in s_items if norm(s) not in r_norm]
    # order check: items of the synopsis occur in the same order inside the report
    pos, ordered = 0, True
    for s in s_items:
        i = r_norm.find(norm(s), pos)
        if i < 0: ordered = False; break
        pos = i
    # title consistency
    full = r_norm
    variants = re.findall(r"Intelligent Resume Screening[^.\n]{0,60}", full)
    bad = sorted({v for v in variants if not v.startswith(TITLE) and "Job Recommendation" in v and v.split(" System")[0] + " System" != TITLE})
    # objectives
    import c_ch1
    obj_ok = all(norm(o) in r_norm for o in c_ch1.OBJ) and all(o in "\n".join(s_items) for o in c_ch1.OBJ)
    print(f"synopsis items: {len(s_items)}; not found verbatim in report: {len(missing)}; same order: {ordered}")
    if missing: print("   e.g.", missing[:3])
    print(f"title occurrences: {full.count(TITLE)}; non-identical variants: {bad}")
    print("objectives O1-O9 verbatim in synopsis and report:", obj_ok)
    return len(missing), ordered, full.count(TITLE), bad, obj_ok

if __name__ == "__main__":
    run()
