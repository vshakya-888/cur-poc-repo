"""Build orchestrator: assemble DOCX, convert to PDF, compute page numbers, iterate until stable."""
import os, sys, json, re, subprocess, shutil, importlib
import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
PRIVATE = os.environ.get("PRIVATE_SCANS") == "1"      # build with the scanned originals (kept out of git)
REDACTED = os.environ.get("SCAN_SET") == "redacted"   # build with redacted scans (contact details and identity proof removed)
OUT = os.path.join(ROOT, "output_private" if PRIVATE else ("output_submission" if REDACTED else "output"))
STATE = os.path.join(HERE, "state_private.json" if PRIVATE else ("state_redacted.json" if REDACTED else "state.json"))
sys.path.insert(0, HERE)

TITLE = "Intelligent Resume Screening and Job Recommendation System"
DOCX = os.path.join(OUT, "MCSP232_Project_Report_Intelligent_Resume_Screening_and_Job_Recommendation_System.docx")
PDF = DOCX[:-5] + ".pdf"


def norm(s):
    return re.sub(r"\s+", " ", s.replace("\u00a0", " ")).strip()


def load_state():
    if os.path.exists(STATE):
        return json.load(open(STATE))
    return {"refs": {}, "pages": {}, "headings": [], "figs": [], "tabs": []}


def assemble(state):
    from docxlib import Doc
    import content
    importlib.reload(content)
    d = Doc(TITLE, refs=state["refs"])
    d.state = state
    content.build(d)
    d.save(DOCX)
    new = {"refs": d.new_refs, "headings": d.headings, "figs": d.figs, "tabs": d.tabs}
    json.dump(d.fig_files, open(os.path.join(HERE, "figfiles.json"), "w"), indent=1)
    return new


def to_pdf():
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", OUT, DOCX], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)


def measure(headings, figs, tabs):
    """Return page label for each heading / caption by inspecting the PDF."""
    doc = fitz.open(PDF)
    labels = []
    lines_by_page = []
    for pno in range(len(doc)):
        page = doc[pno]
        text = page.get_text("text")
        m = re.findall(r"Page\s+(A-\d+|[ivxlcdm]+|\d+)\s*$", text.strip(), flags=re.M)
        labels.append(m[-1] if m else None)
        spans = []
        d = page.get_text("dict")
        for b in d["blocks"]:
            for l in b.get("lines", []):
                txt = "".join(s["text"] for s in l["spans"])
                if not txt.strip():
                    continue
                s0 = l["spans"][0]
                bold = bool(s0["flags"] & 16) or "Bold" in s0["font"]
                ital = bool(s0["flags"] & 2) or "Italic" in s0["font"]
                spans.append((norm(txt), s0["size"], bold, ital))
        lines_by_page.append(spans)

    pages = {}
    cursor = 0
    want = {1: 17, 2: 13.5, 3: 12}
    for lvl, text in headings:
        t = norm(text)
        found = None
        for pno in range(cursor, len(doc)):
            for (ln, size, bold, ital) in lines_by_page[pno]:
                if bold and abs(size - want[lvl]) < 0.6 and len(ln) >= 6 and (t == ln or (t.startswith(ln) and len(ln) >= min(len(t), 25))):
                    found = pno
                    break
            if found is not None:
                break
        if found is None:
            pages[text] = "?"
        else:
            cursor = found
            pages[text] = labels[found] or "?"
    cap = {}
    for kind, items in (("Figure", figs), ("Table", tabs)):
        cursor = 0
        for label, full in items:
            f = norm(full)
            found = None
            for pno in range(len(doc)):
                for (ln, size, bold, ital) in lines_by_page[pno]:
                    if bold and abs(size - 10) < 0.6 and f.startswith(ln) and ln.startswith(label + ":"):
                        found = pno; break
                if found is not None:
                    break
            cap[full] = labels[found] if found is not None and labels[found] else "?"
    return pages, cap, len(doc)


def main():
    os.makedirs(OUT, exist_ok=True)
    state = load_state()
    history = []
    for it in range(1, 8):
        print(f"--- pass {it}", flush=True)
        new = assemble(state)
        to_pdf()
        pages, cap, n = measure(new["headings"], new["figs"], new["tabs"])
        cur = json.loads(json.dumps({"refs": new["refs"], "headings": new["headings"], "figs": new["figs"], "tabs": new["tabs"], "pages": pages, "caps": cap}))
        stable = all(state.get(k) == cur[k] for k in ("pages", "caps", "refs", "headings"))
        state = cur
        json.dump(state, open(STATE, "w"), indent=1)
        print(f"    pages={n} headings={len(new['headings'])} figs={len(new['figs'])} tabs={len(new['tabs'])} unresolved={sum(1 for v in pages.values() if v == '?')}", flush=True)
        if stable:
            print("stable"); break
    print("DOCX:", DOCX); print("PDF:", PDF)


if __name__ == "__main__":
    main()
