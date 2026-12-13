"""Use-case, architecture, deployment and ER diagrams."""
import os, math
from dg import Fig, Node, PAL

OUT = os.path.join(os.path.dirname(__file__), "..", "diagrams")


def stick(f, x, y, label, fs=8):
    ec = "#4E7D32"
    f.ax.add_patch(__import__("matplotlib").patches.Circle((x, y + 0.42), 0.11, fc="#E2F0D9", ec=ec, lw=1.2, zorder=4))
    f.line([(x, y + 0.31), (x, y - 0.05)], color=ec, lw=1.3, z=4)
    f.line([(x - 0.2, y + 0.2), (x + 0.2, y + 0.2)], color=ec, lw=1.3, z=4)
    f.line([(x, y - 0.05), (x - 0.16, y - 0.3)], color=ec, lw=1.3, z=4)
    f.line([(x, y - 0.05), (x + 0.16, y - 0.3)], color=ec, lw=1.3, z=4)
    f.text(x, y - 0.5, label, fs=fs, bold=True)
    return Node(x, y + 0.1, 0.4, 0.9)


def use_case():
    f = Fig(9.7, 6.95)
    f.rect(5.0, 3.1, 6.9, 5.95, "", "neutral", lw=1.2)
    f.text(1.75, 5.9, "System boundary: Intelligent Resume Screening and Job Recommendation System", fs=7.6, bold=True, color="#1F3864", ha="left")
    cand = stick(f, 0.8, 3.9, "Candidate")
    adm = stick(f, 0.8, 1.2, "Administrator")
    rec = stick(f, 9.0, 3.5, "Recruiter")
    usr = stick(f, 5.0, 6.18, "")
    f.text(5.7, 6.4, "User (abstract actor)", fs=7.5, bold=True, ha="left")
    U = {}

    def uc(key, x, y, text, w=2.2, h=0.5, style="proc"):
        U[key] = f.ell(x, y, w, h, text, style, fs=6.9)
        return U[key]

    uc("reg", 3.9, 5.35, "UC-01  Register", w=1.75)
    uc("log", 6.1, 5.35, "UC-02  Login / Logout", w=1.9)
    uc("prof", 2.75, 4.75, "UC-03  Build / Edit Profile")
    uc("up", 2.75, 4.1, "UC-04  Upload Resume")
    uc("srch", 2.75, 3.45, "UC-07  Browse / Search Jobs")
    uc("rcm", 2.75, 2.8, "UC-08  View Recommended Jobs")
    uc("apply", 2.75, 2.15, "UC-09  Apply to Job")
    uc("track", 2.75, 1.5, "UC-10  Track Application")
    uc("parse", 5.0, 4.1, "UC-05  Parse Resume (NLP)", style="ml")
    uc("emb", 5.0, 3.45, "UC-06  Review Parsed Skills", style="proc")
    uc("score", 5.0, 2.45, "UC-11  Compute Match Score", style="ml")
    uc("job", 7.2, 4.75, "UC-12  Post / Edit / Close Job")
    uc("rank", 7.2, 4.1, "UC-13  View Ranked Candidates")
    uc("view", 7.2, 3.45, "UC-14  View Candidate Profile")
    uc("stat", 7.2, 2.8, "UC-15  Update Application Status")
    uc("rep", 7.2, 2.15, "UC-16  View Reports / Dashboard")
    uc("dl", 7.2, 1.5, "UC-17  Download Report (PDF/CSV)")
    uc("skill", 3.2, 0.7, "UC-18  Manage Skill Master", w=1.95)
    uc("users", 5.2, 0.7, "UC-19  Manage Users", w=1.6)
    uc("w", 7.2, 0.7, "UC-20  Configure Scoring Weights", w=2.1)
    uc("aud", 5.2, 0.2, "UC-21  View Audit Logs", w=1.9, h=0.36)

    def link(a, b):
        f.line([a, b], color="#444444", lw=0.8, z=2)

    for k in ("prof", "up", "srch", "rcm", "apply", "track"):
        link(cand.r(), U[k].l())
    for k in ("job", "rank", "view", "stat", "rep", "dl"):
        link(rec.l(), U[k].r())
    for k in ("skill", "users", "w", "aud"):
        link(adm.r(), U[k].l())
    link(usr.b(-0.0), (4.05, 5.67)) if False else None
    f.line([(5.0, 5.88), (4.2, 5.58)], color="#444444", lw=0.8)
    f.line([(5.0, 5.88), (5.85, 5.58)], color="#444444", lw=0.8)
    hk = dict(lw=0.9, ms=8, hollow=True, lbg=None)
    f.arrow([(0.8, 4.5), (0.8, 6.55), (4.78, 6.55)], **hk)
    f.arrow([(0.8, 1.82), (0.8, 1.95), (0.14, 1.95), (0.14, 6.75), (4.78, 6.75)], **hk)
    f.arrow([(9.0, 4.1), (9.0, 6.55), (5.22, 6.55)], **hk)

    def dashed(label, pa, pb, off=(0, 0.1)):
        f.arrow([pa, pb], label, lpos=0.5, loff=off, fs=6.3, ls=(0, (3, 2)), lw=0.9, ms=6, lbg="white")

    dashed("<<include>>", U["up"].r(), U["parse"].l())
    dashed("<<extend>>", U["emb"].t(), U["parse"].b(), off=(0.43, 0))
    dashed("<<include>>", U["apply"].r(), (U["score"].x - 0.7, U["score"].y - 0.17), off=(0.05, -0.1))
    dashed("<<include>>", (U["rank"].l()[0] + 0.15, U["rank"].y - 0.23), (U["score"].x + 0.65, U["score"].y + 0.17), off=(0.0, 0.0))
    dashed("<<extend>>", U["dl"].t(), U["rep"].b(), off=(0.4, 0))
    f.save(os.path.join(OUT, "usecase.png"))


def layered():
    f = Fig(6.3, 5.9)
    f.group(3.15, 5.35, 5.2, 0.95, "Presentation Layer (Client - Tier 1)", "ent", fs=8)
    f.rect(3.15, 5.2, 4.4, 0.42, "Web browser UI: HTML5, CSS3, Bootstrap 5, JavaScript (Candidate / Recruiter / Administrator views)", "ent", fs=6.6)
    f.group(3.15, 3.95, 6.0, 1.45, "Application / API Layer (Django 5.x + Django REST Framework - Tier 2)", "proc", fs=8)
    names = ["Auth & RBAC\nservice", "Resume\nservice", "Job\nservice", "Application\nservice", "Report\nservice", "Admin\nservice"]
    for i, n in enumerate(names):
        f.rect(0.85 + i * 0.9, 3.78, 0.82, 0.62, n, "proc", fs=6.4)
    f.group(3.15, 2.3, 6.0, 1.7, "ML / Intelligence Layer (runs inside the application tier)", "ml", fs=8)
    ml = ["Resume parser\n(pdfplumber, PyMuPDF,\npython-docx, spaCy)", "Vectoriser\n(TF-IDF, sentence-\ntransformers)", "Matching &\nscoring engine\n(cosine + skill overlap)", "Recommender\n(content-based\nfiltering)"]
    for i, n in enumerate(ml):
        f.rect(0.95 + i * 1.48, 2.12, 1.36, 0.88, n, "ml", fs=6.3)
    f.group(3.15, 0.72, 6.0, 1.15, "Data Layer (Tier 3)", "store", fs=8)
    dl = ["PostgreSQL 16\nrelational tables", "pgvector\nVECTOR(384) + index", "File storage\nresume PDF / DOCX"]
    for i, n in enumerate(dl):
        f.rect(1.15 + i * 1.95, 0.55, 1.7, 0.55, n, "store", fs=6.6)
    for x in (1.0, 3.15, 5.3):
        f.arrow([(x, 4.93), (x, 4.7)], None, both=True, lw=1.0)
    for x in (1.0, 2.5, 4.0, 5.3):
        f.arrow([(x, 3.45), (x, 3.2)], None, both=True, lw=1.0)
    for x in (1.15, 3.1, 5.05):
        f.arrow([(x, 1.7), (x, 1.2)], None, both=True, lw=1.0)
    f.text(3.15, 5.78, "", fs=1)
    f.save(os.path.join(OUT, "arch_layered.png"))


def three_tier():
    f = Fig(9.7, 4.9)
    f.group(1.3, 2.45, 2.1, 4.3, "Tier 1: Client", "ent", fs=8.5)
    for i, n in enumerate(["Candidate\nbrowser", "Recruiter\nbrowser", "Administrator\nbrowser"]):
        f.rect(1.3, 3.75 - i * 1.15, 1.6, 0.8, n, "ent", fs=7.5)
    f.group(5.0, 2.45, 4.6, 4.3, "Tier 2: Application Server (private network)", "proc", fs=8.5)
    ng = f.rect(5.0, 3.85, 3.9, 0.8, "Nginx reverse proxy\nTLS termination (HTTPS 443), static files,\nrequest-size limit, security headers", "proc", fs=7)
    gu = f.rect(5.0, 2.55, 3.9, 1.35, "Gunicorn WSGI workers\nDjango 5.x + Django REST Framework\n(views, serializers, RBAC, services)\nML services: spaCy, NLTK, scikit-learn,\nsentence-transformers (models loaded at start-up)", "ml", fs=7)
    f.rect(5.0, 1.2, 3.9, 0.55, "Application logs  |  media upload quarantine / validation", "neutral", fs=6.8)
    f.group(8.6, 2.45, 2.0, 4.3, "Tier 3: Data", "store", fs=8.5)
    f.rect(8.6, 3.7, 1.7, 1.2, "PostgreSQL 16\n+ pgvector\n(tables, vectors,\nHNSW index)", "store", fs=7)
    f.rect(8.6, 2.25, 1.7, 0.9, "Resume file store\n(outside web root)", "store", fs=7)
    f.rect(8.6, 1.15, 1.7, 0.55, "Backups", "store", fs=7)
    for y in (3.75, 2.6, 1.45):
        f.arrow([(2.1, y), (3.05, 3.85 if y > 3 else 3.85)], None, lw=0.8, both=True) if False else None
    f.arrow([(2.1, 3.75), (3.05, 3.85)], None, both=True, lw=1.0)
    f.arrow([(2.1, 2.6), (3.05, 3.85)], None, both=True, lw=1.0)
    f.arrow([(2.1, 1.45), (3.05, 3.85)], None, both=True, lw=1.0)
    f.text(2.55, 4.18, "HTTPS / TLS", fs=6.6, bg="white")
    f.arrow([(5.0, 3.45), (5.0, 3.23)], "Unix socket / local HTTP", lpos=0.5, loff=(0.95, 0), both=True, fs=6.3)
    f.arrow([(6.95, 2.9), (7.75, 3.7)], None, both=True, lw=1.0)
    f.text(7.45, 3.5, "SQL over\nprivate\nnetwork\n(5432)", fs=6.3, bg="white", ha="center")
    f.arrow([(6.95, 2.4), (7.75, 2.25)], "file I/O", lpos=0.5, loff=(0.0, 0.14), both=True, fs=6.3)
    f.save(os.path.join(OUT, "arch_three_tier.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    use_case(); layered(); three_tier()
