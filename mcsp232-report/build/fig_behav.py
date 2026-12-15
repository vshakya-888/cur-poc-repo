"""Behavioural diagrams: activity, sequence, state, workflows, schedule charts."""
import os, math
import matplotlib.patches as mp
from dg import Fig, Node, PAL

OUT = os.path.join(os.path.dirname(__file__), "..", "diagrams")


# ----------------------------------------------------------------- activity
def activity():
    f = Fig(6.3, 8.9)
    lanes = [("Candidate", 1.05, "ent"), ("System (Django + ML services)", 3.15, "proc"), ("Recruiter", 5.25, "warn")]
    for name, cx, st in lanes:
        f.rect(cx, 4.45, 2.06, 8.7, "", st, lw=0.9, z=1)
        f.rect(cx, 8.62, 2.06, 0.3, name, st, fs=7.2, bold=True, z=2)
    X = {"C": 1.05, "S": 3.15, "R": 5.25}
    N = {}

    def act(key, lane, y, text, h=0.4, w=1.8, style="white"):
        N[key] = f.rect(X[lane], y, w, h, text, style, fs=6.6, rounded=0.09, z=4)
        return N[key]

    def dec(key, lane, y, text):
        N[key] = f.diamond(X[lane], y, 1.5, 0.55, text, "warn", fs=6.4, z=4)

    f.ax.add_patch(mp.Circle((X["C"], 8.25), 0.09, fc="#111111", ec="#111111", zorder=5)); N["start"] = Node(X["C"], 8.25, 0.18, 0.18)
    act("login", "C", 7.82, "Register / log in\n(role = candidate)")
    act("upload", "C", 7.25, "Upload resume\n(PDF / DOCX)")
    act("valid", "S", 6.78, "Validate file type,\nsize and content")
    dec("ok", "S", 6.2, "File valid?")
    act("err", "C", 6.2, "Correct file and\nre-submit", style="red")
    act("parse", "S", 5.55, "Extract text, clean, segment;\nparse entities, skills, experience")
    act("emb", "S", 4.95, "Generate embedding (384-d);\nstore resume + skills")
    act("review", "C", 4.4, "Review parsed summary\n(optionally correct skills)")
    act("apply", "C", 3.8, "Browse recommended jobs;\napply to a job")
    act("score", "S", 3.3, "Compute match score\n(cosine + weighted skill overlap)")
    act("store", "S", 2.72, "Store application\n(status = applied)")
    act("rank", "R", 2.72, "View ranked shortlist\nfor the job")
    act("upd", "R", 2.12, "Update status: shortlisted /\ninterview / rejected")
    act("audit", "S", 1.55, "Record change in audit log;\nupdate application status")
    act("track", "C", 1.0, "Track application status")
    f.ax.add_patch(mp.Circle((X["C"], 0.38), 0.1, fc="white", ec="#111111", lw=1.2, zorder=5))
    f.ax.add_patch(mp.Circle((X["C"], 0.38), 0.055, fc="#111111", ec="#111111", zorder=6))

    def a(p, q, label=None, lpos=0.5, loff=(0, 0)):
        f.arrow([p, q], label, lpos=lpos, loff=loff, fs=6.2, lw=0.85, ms=6)

    a(N["start"].b(), N["login"].t()); a(N["login"].b(), N["upload"].t())
    a(N["upload"].r(), (X["S"] - 0.9, 7.25))
    f.arrow([(X["C"] + 0.9, 7.25), (X["S"], 7.25), (X["S"], N["valid"].t()[1])], None, lw=0.85, ms=6)
    a(N["valid"].b(), N["ok"].t())
    a(N["ok"].l(), N["err"].r(), "[No]", 0.5, (0, 0.1))
    f.arrow([N["err"].t(0.0), (X["C"], 6.62), (X["C"] + 0.0, 7.05)], None, lw=0.85, ms=6) if False else None
    f.arrow([(X["C"] - 0.6, N["err"].t()[1]), (X["C"] - 0.6, 7.05)], None, lw=0.85, ms=6)
    a(N["ok"].b(), N["parse"].t(), "[Yes]", 0.5, (0.3, 0.0))
    a(N["parse"].b(), N["emb"].t())
    f.arrow([N["emb"].l(), (X["C"], 4.95), (X["C"], N["review"].t()[1])], None, lw=0.85, ms=6)
    a(N["review"].b(), N["apply"].t())
    f.arrow([N["apply"].r(), (X["S"], 3.8), (X["S"], N["score"].t()[1])], None, lw=0.85, ms=6)
    a(N["score"].b(), N["store"].t())
    a(N["store"].r(), N["rank"].l(), "ranking query", 0.5, (0, 0.1))
    a(N["rank"].b(), N["upd"].t())
    f.arrow([N["upd"].l(), (X["S"], 2.12), (X["S"], N["audit"].t()[1])], None, lw=0.85, ms=6)
    f.arrow([N["audit"].l(), (X["C"], 1.55), (X["C"], N["track"].t()[1])], None, lw=0.85, ms=6)
    a(N["track"].b(), (X["C"], 0.48))
    f.save(os.path.join(OUT, "activity.png"))


# ----------------------------------------------------------------- sequence
def sequence(name, title, parts, msgs, h, notes=()):
    n = len(parts)
    W = 6.3
    f = Fig(W, h)
    xs = [0.55 + i * (W - 1.1) / (n - 1) for i in range(n)]
    top = h - 0.35
    for x, p in zip(xs, parts):
        f.rect(x, top, 0.98, 0.42, p, "proc", fs=6.5, bold=True, rounded=0.04)
        f.line([(x, top - 0.21), (x, 0.15)], color="#888888", lw=0.8, ls=(0, (4, 3)), z=1)
    y = top - 0.55
    for m in msgs:
        kind = m[0]
        if kind == "msg":
            _, a, b, text = m[:4]
            dash = len(m) > 4 and m[4] == "ret"
            x1, x2 = xs[a], xs[b]
            f.arrow([(x1, y), (x2, y)], None, lw=0.8, ms=6, ls=(0, (3, 2)) if dash else "-")
            f.text((x1 + x2) / 2, y + 0.085, text, fs=5.9, bg="white")
            y -= 0.33
        elif kind == "self":
            _, a, text = m
            x = xs[a]
            f.line([(x, y), (x + 0.32, y), (x + 0.32, y - 0.2)], lw=0.8, color="#333333")
            f.arrow([(x + 0.32, y - 0.2), (x, y - 0.2)], None, lw=0.8, ms=6)
            f.text(x + 0.38, y - 0.1, text, fs=5.9, ha="left", bg="white")
            y -= 0.42
        elif kind == "note":
            _, a, b, text = m
            f.rect((xs[a] + xs[b]) / 2, y - 0.02, abs(xs[b] - xs[a]) + 0.9, 0.24, text, "warn", fs=5.8, rounded=0.03, lw=0.7, z=5)
            y -= 0.36
        elif kind == "gap":
            y -= m[1]
    f.save(os.path.join(OUT, name))


def sequences():
    sequence("seq_upload.png", "", ["Candidate", "Browser UI", "Django View\n(DRF)", "Resume\nParser", "Embedding\nService", "PostgreSQL"], [
        ("msg", 0, 1, "1: select file, submit"),
        ("msg", 1, 2, "2: POST /api/resumes/ (multipart + CSRF)"),
        ("self", 2, "3: authenticate; check role;\nvalidate type and size"),
        ("msg", 2, 3, "4: parse(file)"),
        ("self", 3, "5: extract text; clean; segment;\nNER + skill matching; experience"),
        ("msg", 3, 2, "6: ParsedResume (text, skills, years)", "ret"),
        ("msg", 2, 4, "7: encode(parsed_text)"),
        ("msg", 4, 2, "8: vector[384] (L2-normalised)", "ret"),
        ("msg", 2, 5, "9: INSERT resume, resume_skill (txn)"),
        ("msg", 5, 2, "10: resume_id", "ret"),
        ("msg", 2, 1, "11: 201 Created + parsed summary (JSON)", "ret"),
        ("msg", 1, 0, "12: show parsed profile for review", "ret"),
        ("note", 2, 5, "Invalid file  ->  400 Bad Request; nothing is stored"),
    ], 5.25)
    sequence("seq_apply.png", "", ["Candidate", "Recruiter", "Django View\n(DRF)", "Matching\nEngine", "PostgreSQL"], [
        ("msg", 0, 2, "1: POST /api/applications/ {job_id, resume_id}"),
        ("msg", 2, 4, "2: SELECT resume vector + skills,\njob vector + skill weights, w1, w2"),
        ("gap", 0.12),
        ("msg", 4, 2, "3: rows", "ret"),
        ("msg", 2, 3, "4: score(resume, job, w1, w2)"),
        ("self", 3, "5: cosine; weighted skill overlap;\ncomposite 0-100"),
        ("msg", 3, 2, "6: match_score (+ components)", "ret"),
        ("msg", 2, 4, "7: INSERT application (status = applied)"),
        ("msg", 2, 0, "8: 201 Created {application_id, status}", "ret"),
        ("gap", 0.1),
        ("msg", 1, 2, "9: GET /api/jobs/{id}/ranking/"),
        ("msg", 2, 4, "10: SELECT ... ORDER BY match_score DESC"),
        ("msg", 2, 1, "11: ranked shortlist (JSON)", "ret"),
        ("msg", 1, 2, "12: PATCH /api/applications/{id}/status"),
        ("msg", 2, 4, "13: UPDATE status; INSERT audit_log"),
        ("msg", 2, 1, "14: 200 OK", "ret"),
        ("note", 0, 4, "Role check (RBAC) is applied by the view before steps 2, 10 and 13"),
    ], 5.85)


# ------------------------------------------------------------------ state
def states():
    f = Fig(6.3, 2.35)
    f.text(3.15, 2.2, "(a) Application status lifecycle", fs=7.5, bold=True, color="#1F3864")
    f.ax.add_patch(mp.Circle((0.3, 1.2), 0.09, fc="#111111", ec="#111111", zorder=5))
    S = {}
    for k, x, t, st in (("ap", 1.45, "Applied", "proc"), ("sh", 3.2, "Shortlisted", "proc"), ("iv", 4.95, "Interview", "proc")):
        S[k] = f.rect(x, 1.2, 1.15, 0.5, t, st, fs=7.2, bold=True, rounded=0.12)
    S["rj"] = f.rect(3.2, 0.35, 1.15, 0.5, "Rejected", "red", fs=7.2, bold=True, rounded=0.12)
    f.arrow([(0.39, 1.2), S["ap"].l()], None, lw=0.9, ms=6)
    f.arrow([S["ap"].r(), S["sh"].l()], "recruiter shortlists", lpos=0.5, loff=(0, 0.13), fs=5.8, lw=0.9, ms=6)
    f.arrow([S["sh"].r(), S["iv"].l()], "interview called", lpos=0.5, loff=(0, 0.13), fs=5.8, lw=0.9, ms=6)
    f.arrow([(S["ap"].x, S["ap"].b()[1]), (S["ap"].x, 0.35), (S["rj"].l()[0], 0.35)], "reject", lpos=0.45, loff=(0, 0.1), fs=5.8, lw=0.9, ms=6)
    f.arrow([S["sh"].b(), S["rj"].t()], "reject", lpos=0.5, loff=(0.25, 0), fs=5.8, lw=0.9, ms=6)
    f.arrow([(S["iv"].x, S["iv"].b()[1]), (S["iv"].x, 0.35), (S["rj"].r()[0], 0.35)], "reject", lpos=0.45, loff=(0, 0.1), fs=5.8, lw=0.9, ms=6)
    f.text(5.75, 2.0, "Interview and Rejected are terminal states\nin this system (offer handling is out of scope).", fs=5.8, ha="right", italic=True)
    f.save(os.path.join(OUT, "state_application.png"))

    g = Fig(6.3, 2.0)
    g.text(3.15, 1.86, "(b) Resume processing lifecycle", fs=7.5, bold=True, color="#1F3864")
    g.ax.add_patch(mp.Circle((0.25, 1.0), 0.09, fc="#111111", ec="#111111", zorder=5))
    xs = [0.95, 2.1, 3.25, 4.4]
    names = ["Uploaded", "Text\nextracted", "Parsed", "Embedded\n(active)"]
    nodes = [g.rect(x, 1.0, 0.98, 0.5, n, "proc", fs=6.8, bold=True, rounded=0.12) for x, n in zip(xs, names)]
    g.arrow([(0.34, 1.0), nodes[0].l()], None, lw=0.9, ms=6)
    for i in range(3):
        g.arrow([nodes[i].r(), nodes[i + 1].l()], None, lw=0.9, ms=6)
    fail = g.rect(2.1, 0.25, 1.4, 0.34, "Failed (error shown)", "red", fs=6.6, bold=True, rounded=0.1)
    for i in (0, 1, 2):
        g.arrow([nodes[i].b(), (nodes[i].x, 0.25), (fail.l()[0] if i < 2 else fail.r()[0], 0.25)] if False else [nodes[i].b(), fail.t((nodes[i].x - 2.1) * 0.4)], None, lw=0.7, ms=5, ls=(0, (3, 2)))
    sup = g.rect(5.6, 1.0, 1.0, 0.5, "Superseded\n(older version)", "grey", fs=6.2, rounded=0.12)
    g.arrow([nodes[3].r(), sup.l()], "newer resume\nuploaded", lpos=0.5, loff=(0, 0.36), fs=5.6, lw=0.9, ms=6, lbg=None)
    g.save(os.path.join(OUT, "state_resume.png"))


# ------------------------------------------------------------- workflows
def box_flow(name, w, h, steps, notes=None):
    """steps: list of (key, x, y, w, h, text, style, shape)"""
    f = Fig(w, h)
    N = {}
    for key, x, y, bw, bh, text, style, shape in steps:
        if shape == "dec":
            N[key] = f.diamond(x, y, bw, bh, text, style, fs=6.5)
        elif shape == "term":
            N[key] = f.rect(x, y, bw, bh, text, style, fs=6.8, bold=True, rounded=0.17)
        elif shape == "io":
            N[key] = f.rect(x, y, bw, bh, text, style, fs=6.6, rounded=0.02)
        else:
            N[key] = f.rect(x, y, bw, bh, text, style, fs=6.6, rounded=0.05)
    return f, N


def matching_flow():
    steps = [
        ("s", 2.5, 7.3, 2.2, 0.36, "START: scoring request (application / ranking)", "ent", "term"),
        ("load", 2.5, 6.65, 3.5, 0.56, "Load resume: parsed_text, embedding, skill set S_r\nLoad job: description, embedding, skills S_j with weights w_j(s)", "proc", "p"),
        ("d1", 2.5, 5.85, 2.3, 0.62, "Embeddings stored\nand current?", "warn", "dec"),
        ("gen", 5.35, 5.85, 1.9, 0.5, "Generate embedding\n(sentence-transformers)\nand persist", "ml", "p"),
        ("cos", 2.5, 5.0, 3.5, 0.52, "Semantic similarity\nS_sem = max(0, cosine(e_r, e_j))   [e unit-length]", "ml", "p"),
        ("norm", 2.5, 4.25, 3.5, 0.52, "Normalise skills: map resume/job terms to canonical SKILL ids\n(case-fold, lemmatise, alias table)", "proc", "p"),
        ("wso", 2.5, 3.5, 3.5, 0.52, "Weighted skill overlap\nWSO = sum of w_j(s) for s in S_r ∩ S_j  /  sum of w_j(s) for s in S_j", "ml", "p"),
        ("cfg", 5.4, 2.75, 1.7, 0.5, "Read w1, w2 from\nSYSTEM_CONFIG\n(w1 + w2 = 1)", "store", "io"),
        ("comp", 2.5, 2.75, 3.5, 0.52, "Composite score\nMatch Score = 100 × (w1 × S_sem + w2 × WSO)", "ml", "p"),
        ("clip", 2.5, 2.0, 3.5, 0.45, "Clamp to [0, 100]; round to 2 decimals", "proc", "p"),
        ("save", 2.5, 1.35, 3.5, 0.48, "Persist match_score and components\n(application / recommendation record)", "store", "io"),
        ("rank", 2.5, 0.65, 3.5, 0.48, "Rank candidates by score (descending)\ntie-break: WSO, applied_at, resume_id", "proc", "p"),
        ("e", 2.5, 0.12, 1.8, 0.24, "END: ranked list returned", "ent", "term"),
    ]
    f, N = box_flow("matching_flow.png", 6.3, 7.62, steps)
    A = lambda a, b, lab=None, **kw: f.arrow([N[a].b(), N[b].t()], lab, fs=6.2, lw=0.85, ms=6, **kw)
    A("s", "load"); A("load", "d1")
    f.arrow([N["d1"].r(), N["gen"].l()], "No", lpos=0.5, loff=(0, 0.1), fs=6.2, lw=0.85, ms=6)
    f.arrow([N["gen"].b(), (5.35, 5.0), N["cos"].r()], None, lw=0.85, ms=6)
    f.arrow([N["d1"].b(), N["cos"].t()], "Yes", lpos=0.5, loff=(0.2, 0), fs=6.2, lw=0.85, ms=6)
    A("cos", "norm"); A("norm", "wso"); A("wso", "comp"); A("comp", "clip"); A("clip", "save"); A("save", "rank"); A("rank", "e")
    f.arrow([N["cfg"].l(), N["comp"].r()], None, lw=0.85, ms=6)
    f.save(os.path.join(OUT, "matching_flow.png"))


def nlp_pipeline():
    f = Fig(6.3, 5.15)
    bw, bh = 1.78, 0.78
    xs = [1.05, 3.15, 5.25]
    ys = [4.25, 2.6, 0.95]
    items = [
        ("1  Upload and validation", "extension, MIME sniffing,\nsize limit, virus-safe name", "proc"),
        ("2  Text extraction", "pdfplumber (primary), PyMuPDF\n(fallback), python-docx (DOCX)", "proc"),
        ("3  Cleaning and normalisation", "Unicode NFKC, whitespace,\nhyphen / bullet repair", "proc"),
        ("4  Section segmentation", "heading rules: education,\nexperience, skills, projects", "ml"),
        ("5  Entity extraction", "regex: e-mail, phone;\nspaCy NER: name, org, dates", "ml"),
        ("6  Skill extraction", "PhraseMatcher over SKILL master\n+ aliases (lemma-based)", "ml"),
        ("7  Experience computation", "date-range parse; merge overlaps;\ntotal years (0.1 precision)", "ml"),
        ("8  Embedding", "sentence-transformers (384-d),\nchunked, mean-pooled, L2-norm", "ml"),
        ("9  Persistence", "RESUME, RESUME_SKILL rows\n(one DB transaction)", "store"),
    ]
    pos = []
    order = [(0, 0), (1, 0), (2, 0), (2, 1), (1, 1), (0, 1), (0, 2), (1, 2), (2, 2)]
    nodes = []
    for (title, sub, st), (c, r) in zip(items, order):
        x, y = xs[c], ys[r]
        f.rect(x, y, bw, bh, "", st, rounded=0.06, lw=1.1)
        f.text(x, y + 0.2, title, fs=6.9, bold=True)
        f.text(x, y - 0.13, sub, fs=5.8, color="#333333", ls=1.1)
        nodes.append(Node(x, y, bw, bh))
    for i in range(8):
        a, b = nodes[i], nodes[i + 1]
        if a.y == b.y:
            p, q = (a.r(), b.l()) if b.x > a.x else (a.l(), b.r())
        else:
            p, q = a.b(), b.t()
        f.arrow([p, q], None, lw=1.0, ms=7)
    f.text(3.15, 4.9, "Resume parsing and NLP processing pipeline (Module 2)", fs=7.8, bold=True, color="#1F3864")
    f.save(os.path.join(OUT, "nlp_pipeline.png"))


def recommend_flow():
    steps = [
        ("s", 2.5, 6.45, 2.4, 0.34, "START: candidate opens recommendations", "ent", "term"),
        ("res", 2.5, 5.85, 3.5, 0.5, "Load candidate's active resume\n(embedding e_c, skill set S_c)", "proc", "p"),
        ("d", 2.5, 5.05, 2.4, 0.6, "Resume available?", "warn", "dec"),
        ("prof", 5.35, 5.05, 1.9, 0.62, "Cold start: build text from\nprofile headline + education;\nskills from profile (if any)", "warn", "p"),
        ("cand", 2.5, 4.2, 3.5, 0.52, "Candidate set: jobs with status = open\nexcluding jobs already applied to", "proc", "p"),
        ("ann", 2.5, 3.45, 3.5, 0.52, "Pre-filter: top-M jobs by cosine distance\n(pgvector, HNSW / exact scan for small N)", "ml", "p"),
        ("score", 2.5, 2.7, 3.5, 0.52, "Re-rank: Match Score = 100 × (w1 × S_sem + w2 × WSO)\nfor each of the M jobs (same formula as screening)", "ml", "p"),
        ("thr", 2.5, 1.95, 3.5, 0.45, "Keep top-N (N configurable); drop below minimum score", "proc", "p"),
        ("save", 2.5, 1.3, 3.5, 0.45, "Upsert RECOMMENDATION (candidate_id, job_id, score,\ngenerated_at)", "store", "io"),
        ("e", 2.5, 0.65, 2.6, 0.45, "END: ordered job list with matched / missing\nskills shown to candidate", "ent", "term"),
    ]
    f, N = box_flow("recommend_flow.png", 6.3, 6.8, steps)
    A = lambda a, b, lab=None, **kw: f.arrow([N[a].b(), N[b].t()], lab, fs=6.2, lw=0.85, ms=6, **kw)
    A("s", "res"); A("res", "d")
    f.arrow([N["d"].r(), N["prof"].l()], "No", lpos=0.5, loff=(0, 0.1), fs=6.2, lw=0.85, ms=6)
    f.arrow([N["prof"].b(), (5.35, 4.2), N["cand"].r()], None, lw=0.85, ms=6)
    f.arrow([N["d"].b(), N["cand"].t()], "Yes", lpos=0.5, loff=(0.2, 0), fs=6.2, lw=0.85, ms=6)
    A("cand", "ann"); A("ann", "score"); A("score", "thr"); A("thr", "save"); A("save", "e")
    f.save(os.path.join(OUT, "recommend_flow.png"))


def paradigm():
    f = Fig(6.3, 3.9)
    f.text(3.15, 3.75, "Iterative and incremental development: four increments, each passing through the same SDLC cycle", fs=7.3, bold=True, color="#1F3864")
    cyc = ["Analyse", "Design", "Code", "Unit test", "Integrate"]
    incs = [
        ("Increment 1  (Task D)", "Modules 1, 2, 3 and skill-master CRUD of Module 8:\nauthentication + RBAC, resume parsing, job posting", "proc"),
        ("Increment 2  (Tasks E, F)", "Module 4 matching / screening engine and\nModule 5 recommendation engine (ML core)", "ml"),
        ("Increment 3  (Task G)", "Module 6 application tracking, Module 7 reports and\ndashboards; Module 8 audit-log viewer and weight configuration", "store"),
        ("Increment 4  (Tasks H, I)", "Integration and system testing, security review,\nperformance check, documentation", "ent"),
    ]
    for i, (t, d, st) in enumerate(incs):
        y = 3.05 - i * 0.85
        f.rect(1.3, y, 2.5, 0.68, "", st, rounded=0.05)
        f.text(1.3, y + 0.17, t, fs=6.9, bold=True)
        f.text(1.3, y - 0.12, d, fs=5.7, ls=1.1)
        for j, c in enumerate(cyc):
            x = 3.1 + j * 0.62
            f.rect(x + 0.1, y, 0.54, 0.34, c, "white", fs=5.6, rounded=0.04)
            if j < 4:
                f.arrow([(x + 0.37, y), (x + 0.45, y)], None, lw=0.7, ms=4)
        f.arrow([(3.1 + 4 * 0.62 + 0.37, y), (6.25, y)], None, lw=0.7, ms=4) if False else None
    f.arrow([(2.55, 3.05 - 0.34), (2.55, 3.05 - 0.85 + 0.34)], None, lw=0.8, ms=5) if False else None
    for i in range(3):
        f.arrow([(1.3, 3.05 - i * 0.85 - 0.34), (1.3, 3.05 - (i + 1) * 0.85 + 0.34)], None, lw=0.9, ms=6)
    f.text(5.4, 0.1, "Each increment is demonstrated to the guide before the next begins (planned).", fs=5.6, italic=True, ha="right") if False else None
    f.save(os.path.join(OUT, "paradigm.png"))


# --------------------------------------------------------------- schedule
TASKS = [
    ("A", "Requirement analysis and literature review", 0.0, 2.0),
    ("B", "System design (DFD, ER, UI)", 2.0, 2.0),
    ("C", "Database and environment setup", 4.0, 1.5),
    ("D", "Modules 1-3: auth, resume parsing, job posting", 5.5, 3.0),
    ("E", "Module 4: matching and screening engine (ML)", 8.5, 3.0),
    ("F", "Module 5: recommendation engine (ML)", 11.5, 2.0),
    ("G", "Modules 6-7: application tracking and reports", 11.5, 2.0),
    ("H", "Integration and system testing", 13.5, 2.0),
    ("I", "Documentation and report preparation", 15.5, 1.5),
]


def gantt():
    f = Fig(9.7, 4.9)
    ax = f.ax
    x0, x1 = 3.55, 9.2
    tot = 17.0
    sx = lambda w: x0 + (x1 - x0) * w / tot
    ytop = 4.2
    rowh = 0.37
    cols = ["#2E75B6", "#5B9BD5", "#ED7D31", "#548235", "#7030A0", "#A66BBE", "#C55A11", "#BF9000", "#595959"]
    for wk in range(0, 18):
        ax.plot([sx(wk), sx(wk)], [ytop + 0.08, ytop - rowh * len(TASKS) - 0.02], color="#DDDDDD", lw=0.6, zorder=1)
        ax.text(sx(wk), ytop + 0.18, str(wk), ha="center", va="center", fontsize=6.4)
    f.text((x0 + x1) / 2, ytop + 0.42, "Project timeline (weeks from project start; relative dates only)", fs=7.2, bold=True)
    for i, (k, name, s, d) in enumerate(TASKS):
        y = ytop - rowh * (i + 0.5)
        ax.add_patch(mp.FancyBboxPatch((sx(s), y - 0.12), sx(s + d) - sx(s), 0.24, boxstyle="round,pad=0,rounding_size=0.04",
                                       fc=cols[i], ec="#C00000", lw=1.1, zorder=3))
        f.text(sx(s + d) + 0.06, y, f"{d:g} wk", fs=6.2, ha="left")
        f.text(0.1, y, k, fs=7.4, bold=True, ha="left")
        f.text(0.38, y, name, fs=6.8, ha="left")
    ax.add_patch(mp.Rectangle((0.12, 0.62), 0.3, 0.14, fc="#BBBBBB", ec="#C00000", lw=1.1, zorder=4))
    f.text(0.52, 0.69, "Red outline = critical-path activity (all nine tasks have zero slack in this plan).", fs=6.3, ha="left")
    f.text(0.12, 0.38, "Planned schedule in relative weeks; all durations as in the synopsis PERT table.", fs=6.3, ha="left", italic=True)
    f.save(os.path.join(OUT, "gantt.png"))


def pert():
    f = Fig(9.7, 4.6)
    ev = {1: (0.6, 2.6, 0, 0), 2: (1.65, 2.6, 2, 2), 3: (2.7, 2.6, 4, 4), 4: (3.75, 2.6, 5.5, 5.5), 5: (4.8, 2.6, 8.5, 8.5),
          6: (5.85, 2.6, 11.5, 11.5), 7: (7.0, 3.5, 13.5, 13.5), 8: (7.0, 1.7, 13.5, 13.5), 9: (8.0, 1.7, 15.5, 15.5), 10: (9.05, 1.7, 17, 17)}
    r = 0.3
    for k, (x, y, te, tl) in ev.items():
        f.ax.add_patch(mp.Circle((x, y), r, fc="#FDE9E9", ec="#C00000", lw=1.4, zorder=4))
        f.line([(x - r, y), (x + r, y)], color="#C00000", lw=0.8, z=5)
        f.line([(x, y), (x, y - r)], color="#C00000", lw=0.8, z=5)
        f.text(x, y + 0.15, str(k), fs=8, bold=True, z=6)
        f.text(x - 0.14, y - 0.15, f"{te:g}", fs=6.2, z=6)
        f.text(x + 0.14, y - 0.15, f"{tl:g}", fs=6.2, z=6)

    def act(a, b, label, dur, dash=False, off=(0, 0.2)):
        xa, ya = ev[a][0], ev[a][1]; xb, yb = ev[b][0], ev[b][1]
        dx, dy = xb - xa, yb - ya
        L = math.hypot(dx, dy)
        p = (xa + dx / L * r, ya + dy / L * r); q = (xb - dx / L * r, yb - dy / L * r)
        f.arrow([p, q], None, color="#C00000", lw=1.3, ls=(0, (3, 2)) if dash else "-", ms=8, lbg=None)
        if label:
            mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
            f.text(mx + off[0], my + off[1], f"{label}\n({dur:g} wk)", fs=6.2, color="#111111", bg="white")

    act(1, 2, "A", 2); act(2, 3, "B", 2); act(3, 4, "C", 1.5); act(4, 5, "D", 3); act(5, 6, "E", 3)
    act(6, 7, "F", 2, off=(-0.18, 0.25)); act(6, 8, "G", 2, off=(-0.18, -0.25)); act(7, 8, "dummy", 0, dash=True, off=(0.3, 0.0))
    act(8, 9, "H", 2); act(9, 10, "I", 1.5)
    f.text(4.85, 4.4, "PERT / CPM network (activity-on-arrow). Event node: top = event no.; bottom-left = earliest time TE; bottom-right = latest time TL (weeks).", fs=6.8, bold=True, color="#1F3864")
    f.text(4.85, 0.75, "Critical path (zero slack):  A - B - C - D - E - F - H - I   and   A - B - C - D - E - G - H - I.   Project duration = 17 weeks.", fs=7.0, bold=True, color="#C00000")
    f.text(4.85, 0.45, "The synopsis's PERT table gives single-point durations; three-point (optimistic / most likely / pessimistic) estimates were not provided, so CPM-style deterministic times are used.", fs=5.9, italic=True)
    f.save(os.path.join(OUT, "pert.png"))


if __name__ == "__main__":
    activity(); sequences(); states(); matching_flow(); nlp_pipeline(); recommend_flow(); paradigm(); gantt(); pert()
