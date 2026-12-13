"""ER diagrams: conceptual (Chen) with cardinalities and physical (tables with PK/FK, crow's foot)."""
import os, math
from dg import Fig, Node, PAL

OUT = os.path.join(os.path.dirname(__file__), "..", "diagrams")
CARD = dict(fs=8, bold=True, color="#B03A48")


def er_chen():
    f = Fig(9.7, 6.1)
    E, R = {}, {}

    def ent(k, x, y, text, w=1.6, h=0.42, assoc=False):
        E[k] = f.rect(x, y, w, h, text, "proc", fs=7.4, bold=True, rounded=0.02, lw=1.4)
        if assoc:
            f.rect(x, y, w - 0.12, h - 0.12, "", "proc", rounded=0.02, lw=0.8, z=3)
        return E[k]

    def rel(k, x, y, text, w=1.05, h=0.56):
        R[k] = f.diamond(x, y, w, h, text, "warn", fs=6.8)

    def attr(x, y, text, owner, pk=True, w=0.9):
        f.ell(x, y, w, 0.25, "", "ent", lw=0.9)
        f.text(x, y, text, fs=6.1, bold=False)
        f.ax.plot([x - len(text) * 0.0285, x + len(text) * 0.0285], [y - 0.045, y - 0.045], color="#111111", lw=0.7, zorder=8)
        f.line([owner, (x, y + (-0.125 if y > owner[1] else 0.125))] if False else [(x, y - 0.125 if y > owner[1] else y + 0.125), owner], color="#666666", lw=0.7)

    def L(a, b):
        f.line([a, b], color="#444444", lw=0.9)

    # entities
    ent("user", 0.95, 3.0, "USER", w=1.2)
    ent("cand", 3.6, 4.85, "CANDIDATE_PROFILE", w=1.95)
    ent("rec", 3.35, 1.45, "RECRUITER", w=1.4)
    ent("org", 3.35, 0.3, "ORGANIZATION", w=1.6, h=0.4)
    ent("res", 6.3, 5.55, "RESUME", w=1.3)
    ent("skill", 9.0, 4.55, "SKILL", w=1.1)
    ent("job", 7.0, 2.55, "JOB", w=1.2)
    ent("app", 5.75, 3.55, "APPLICATION", w=1.45, assoc=True)
    ent("recm", 4.55, 2.6, "RECOMMENDATION", w=1.9, assoc=True)
    # relationships
    rel("has", 2.1, 3.95, "has", w=0.8)
    rel("employs", 2.0, 2.1, "employs", w=1.0)
    rel("belongs", 3.35, 0.85, "belongs_to", w=1.15)
    rel("posts", 5.35, 1.55, "posts", w=0.85)
    rel("uploads", 5.0, 5.2, "uploads", w=1.0)
    rel("lists", 7.8, 5.2, "lists", w=0.8)
    rel("req", 8.6, 3.35, "requires", w=1.0)
    rel("applies", 5.55, 4.4, "applies_for", w=1.15)
    rel("rcmd", 5.9, 2.9, "recommended_for", w=1.35)
    # connections + cardinalities
    L(E["user"].t(0.3), R["has"].l()); L(R["has"].r(), E["cand"].l(-0.12))
    f.text(1.3, 3.5, "1", **CARD); f.text(2.85, 4.5, "1", **CARD)
    L(E["user"].b(0.3), R["employs"].l()); L(R["employs"].r(), E["rec"].l(0.0))
    f.text(1.3, 2.55, "1", **CARD); f.text(2.85, 1.75, "1", **CARD)
    L(E["rec"].b(), R["belongs"].t()); L(R["belongs"].b(), E["org"].t())
    f.text(3.15, 1.12, "M", **CARD); f.text(3.15, 0.55, "1", **CARD)
    L(E["rec"].r(), R["posts"].l()); L(R["posts"].r(), E["job"].l(-0.1))
    f.text(4.2, 1.6, "1", **CARD); f.text(6.35, 2.3, "M", **CARD)
    L(E["cand"].r(0.0), R["uploads"].l()); L(R["uploads"].r(), E["res"].l())
    f.text(4.65, 5.0, "1", **CARD); f.text(5.58, 5.42, "M", **CARD)
    L(E["res"].r(), R["lists"].l()); L(R["lists"].r(), E["skill"].t(-0.2))
    f.text(7.2, 5.6, "M", **CARD); f.text(8.65, 5.0, "N", **CARD)
    L(E["job"].r(), R["req"].l()); L(R["req"].t(), E["skill"].b())
    f.text(7.85, 2.85, "M", **CARD); f.text(8.75, 4.0, "N", **CARD)
    # applies_for: CANDIDATE (M) -- JOB (N); APPLICATION attached
    L(E["cand"].b(0.55), R["applies"].l()); L(R["applies"].r(), (E["job"].x - 0.1, E["job"].t()[1]))
    f.text(4.75, 4.45, "M", **CARD); f.text(6.85, 3.35, "N", **CARD)
    f.line([R["applies"].b(), E["app"].t()], color="#444444", lw=0.9, ls=(0, (3, 2)))
    # recommended_for: CANDIDATE (M) -- JOB (N); RECOMMENDATION attached
    L(E["cand"].b(-0.55), (R["rcmd"].l()[0] - 0.0, R["rcmd"].l()[1]))
    L(R["rcmd"].r(), (E["job"].x - 0.35, E["job"].t()[1] - 0.0)) if False else L(R["rcmd"].r(), (E["job"].x - 0.25, E["job"].t()[1]))
    f.text(3.55, 3.5, "M", **CARD); f.text(6.7, 2.95, "N", **CARD)
    f.line([R["rcmd"].l(), E["recm"].r()], color="#444444", lw=0.9, ls=(0, (3, 2))) if False else None
    f.line([(R["rcmd"].x - 0.3, R["rcmd"].y - 0.2), E["recm"].r()], color="#444444", lw=0.9, ls=(0, (3, 2)))
    # key attributes
    attr(0.85, 3.95, "user_id", E["user"].t(-0.35))
    attr(2.45, 5.55, "candidate_id", E["cand"].t(-0.7), w=1.05)
    attr(1.4, 1.35, "recruiter_id", E["rec"].l(0.0), w=1.0) if False else None
    attr(4.9, 0.95, "org_id", E["org"].r(0.0), w=0.7) if False else None
    attr(8.05, 1.55, "job_id", E["job"].b(0.35), w=0.7)
    attr(7.3, 6.0 - 0.18, "resume_id", E["res"].t(0.65), w=0.9) if False else None
    attr(9.0, 5.6, "skill_id", E["skill"].t(), w=0.8)
    attr(5.9, 6.0 - 0.15, "resume_id", E["res"].t(0.0), w=0.9)
    attr(6.8, 4.05, "application_id", E["app"].r(0.0), w=1.1) if False else None
    attr(7.0, 4.3, "application_id", E["app"].r(0.0), w=1.05) if False else None
    attr(8.1, 3.78, "application_id", E["app"].r(0.0), w=1.05) if False else None
    # legend
    f.rect(1.15, 0.85, 1.95, 0.8, "", "white", lw=0.8)
    f.rect(0.6, 1.1, 0.4, 0.2, "", "proc", rounded=0.01); f.text(1.1, 1.1, "Entity", fs=6.5, ha="left")
    f.diamond(0.6, 0.85, 0.42, 0.24, "", "warn"); f.text(1.1, 0.85, "Relationship", fs=6.5, ha="left")
    f.ell(0.6, 0.6, 0.42, 0.18, "", "ent"); f.text(1.1, 0.6, "Key attribute (PK)", fs=6.1, ha="left")
    f.rect(1.15, 0.2, 1.95, 0.22, "Double box = associative entity", "white", fs=6.1, lw=0.0) if False else None
    f.text(1.15, 0.33, "Double box: associative entity", fs=6.1)
    f.save(os.path.join(OUT, "er_chen.png"))





TABLES = {
 "USER": ("id", [("PK","user_id",0),("","full_name",0),("UQ","email",0),("","password_hash",0),("","role",0),("","is_active",1),("","created_at",0)]),
 "CANDIDATE_PROFILE": ("id", [("PK","candidate_id",0),("FK,UQ","user_id",0),("","phone",0),("","location",0),("","headline",0),("","total_experience",0),("","education_level",0)]),
 "RECRUITER": ("id", [("PK","recruiter_id",0),("FK,UQ","user_id",0),("FK","org_id",0),("","designation",0)]),
 "ORGANIZATION": ("id", [("PK","org_id",0),("","org_name",0),("","industry",0),("","location",0)]),
 "RESUME": ("content", [("PK","resume_id",0),("FK","candidate_id",0),("","file_path",0),("","parsed_text",0),("","embedding",0),("","total_experience",0),("","uploaded_at",0)]),
 "RESUME_SKILL": ("content", [("PK,FK","resume_id",0),("PK,FK","skill_id",0),("","proficiency",0)]),
 "SKILL": ("content", [("PK","skill_id",0),("UQ","skill_name",0),("","category",0),("","aliases",1)]),
 "JOB": ("content", [("PK","job_id",0),("FK","recruiter_id",0),("","title",0),("","description",0),("","min_experience",0),("","location",0),("","employment_type",0),("","status",0),("","posted_date",0),("","embedding",1)]),
 "JOB_SKILL": ("content", [("PK,FK","job_id",0),("PK,FK","skill_id",0),("","weight",0)]),
 "APPLICATION": ("txn", [("PK","application_id",0),("FK","job_id",0),("FK","candidate_id",0),("FK","resume_id",0),("","match_score",0),("","semantic_score",1),("","skill_score",1),("","status",0),("","applied_at",0)]),
 "RECOMMENDATION": ("txn", [("PK","recommendation_id",0),("FK","candidate_id",0),("FK","job_id",0),("","score",0),("","generated_at",0)]),
 "AUDIT_LOG": ("admin", [("PK","log_id",1),("FK","user_id",1),("","action",1),("","entity_type",1),("","entity_id",1),("","details",1),("","ip_address",1),("","created_at",1)]),
 "SYSTEM_CONFIG": ("admin", [("PK","config_key",1),("","config_value",1),("FK","updated_by",1),("","updated_at",1)]),
}
GROUP = {"id": ("#2E7D32", "#E8F5E9"), "content": ("#1F5FA8", "#E8F1FA"), "txn": ("#C0701A", "#FDF0E0"), "admin": ("#5A6B7B", "#F1F3F5")}
RH, TH = 0.135, 0.2
BW = 1.6


def draw_table(f, name, cx, cy):
    grp, attrs = TABLES[name]
    ec, fc = GROUP[grp]
    h = TH + len(attrs) * RH + 0.04
    x0, y0 = cx - BW / 2, cy + h / 2
    from matplotlib.patches import Rectangle
    f.ax.add_patch(Rectangle((x0, y0 - h), BW, h, fc="white", ec=ec, lw=1.1, zorder=3))
    f.ax.add_patch(Rectangle((x0, y0 - TH), BW, TH, fc=ec, ec=ec, lw=1.1, zorder=4))
    f.text(cx, y0 - TH / 2, name, fs=6.6, bold=True, color="white", z=6)
    for i, (key, col, new) in enumerate(attrs):
        yy = y0 - TH - (i + 0.5) * RH - 0.02
        if new:
            f.ax.add_patch(Rectangle((x0 + 0.01, yy - RH / 2), BW - 0.02, RH, fc="#FFF2CC", ec="none", zorder=3.5))
        elif key.startswith("PK"):
            f.ax.add_patch(Rectangle((x0 + 0.01, yy - RH / 2), BW - 0.02, RH, fc=fc, ec="none", zorder=3.5))
        f.text(x0 + 0.04, yy, key, fs=5.2, ha="left", color="#555555", z=6)
        f.text(x0 + 0.42, yy, col + (" *" if new else ""), fs=5.9, ha="left", bold=key.startswith("PK"), z=6)
    return dict(x=cx, y=cy, w=BW, h=h, x0=x0, y0=y0)


def anc(b, side, t=0.5):
    if side == "t":
        return (b["x0"] + b["w"] * t, b["y0"]), (0, 1)
    if side == "b":
        return (b["x0"] + b["w"] * t, b["y0"] - b["h"]), (0, -1)
    if side == "l":
        return (b["x0"], b["y0"] - b["h"] * t), (-1, 0)
    return (b["x0"] + b["w"], b["y0"] - b["h"] * t), (1, 0)


def marker(f, p, d, kind):
    px, py = -d[1], d[0]
    if kind == "many":
        q = (p[0] + d[0] * 0.15, p[1] + d[1] * 0.15)
        for s in (-1, 0, 1):
            f.line([q, (p[0] + px * 0.07 * s, p[1] + py * 0.07 * s)], color="#222222", lw=0.8, z=5)
        f.line([(p[0] + d[0] * 0.17 + px * 0.06, p[1] + d[1] * 0.17 + py * 0.06), (p[0] + d[0] * 0.17 - px * 0.06, p[1] + d[1] * 0.17 - py * 0.06)], color="#222222", lw=0.0)
    elif kind == "one":
        for dist in (0.07, 0.13):
            q = (p[0] + d[0] * dist, p[1] + d[1] * dist)
            f.line([(q[0] + px * 0.06, q[1] + py * 0.06), (q[0] - px * 0.06, q[1] - py * 0.06)], color="#222222", lw=0.9, z=5)
    elif kind == "opt":
        q = (p[0] + d[0] * 0.1, p[1] + d[1] * 0.1)
        f.ax.add_patch(__import__("matplotlib").patches.Circle(q, 0.04, fc="white", ec="#222222", lw=0.8, zorder=6))


def conn(f, pts, k1, k2, d1, d2, label=None, lpos=0.5, loff=(0, 0)):
    f.line(pts, color="#333333", lw=0.8, z=2)
    marker(f, pts[0], d1, k1)
    marker(f, pts[-1], d2, k2)
    if label:
        f.arrow([pts[0], pts[-1]], None) if False else None
        lx, ly = f._along(pts, lpos)
        f.text(lx + loff[0], ly + loff[1], label, fs=5.6, italic=True, bg="white", color="#444444")


def er_physical():
    f = Fig(9.7, 6.1)
    X = [1.05, 3.0, 4.95, 6.9, 8.85]
    YA, YB, YC = 5.22, 2.95, 0.82
    pos = {
        "USER": (X[0], YA), "CANDIDATE_PROFILE": (X[1], YA), "RESUME": (X[2], YA), "RESUME_SKILL": (X[3], YA), "SKILL": (X[4], YA),
        "RECRUITER": (X[0], YB), "RECOMMENDATION": (X[1], YB), "APPLICATION": (X[2], YB), "JOB": (X[3], YB), "JOB_SKILL": (X[4], YB),
        "ORGANIZATION": (X[0], YC), "AUDIT_LOG": (X[1], YC + 0.0), "SYSTEM_CONFIG": (X[2], YC),
    }
    B = {n: draw_table(f, n, *pos[n]) for n in TABLES}

    def side(a, sa, ta, b, sb, tb, via=(), k1="one", k2="many", label=None, lpos=0.5, loff=(0, 0)):
        p1, d1 = anc(B[a], sa, ta); p2, d2 = anc(B[b], sb, tb)
        conn(f, [p1] + list(via) + [p2], k1, k2, d1, d2, label, lpos, loff)

    def ty(name, y):
        return (B[name]["y0"] - y) / B[name]["h"]

    ya = 5.38
    side("USER", "r", ty("USER", ya), "CANDIDATE_PROFILE", "l", ty("CANDIDATE_PROFILE", ya), k1="one", k2="one")
    side("USER", "b", 0.35, "RECRUITER", "t", 0.35, label="employs", k1="one", k2="one")
    side("CANDIDATE_PROFILE", "r", ty("CANDIDATE_PROFILE", ya), "RESUME", "l", ty("RESUME", ya))
    side("RESUME", "r", ty("RESUME", ya), "RESUME_SKILL", "l", ty("RESUME_SKILL", ya))
    side("SKILL", "l", ty("SKILL", ya), "RESUME_SKILL", "r", ty("RESUME_SKILL", ya), k1="one", k2="many")
    side("SKILL", "b", 0.5, "JOB_SKILL", "t", 0.5, label="requires", k1="one", k2="many")
    side("JOB", "r", ty("JOB", 3.1), "JOB_SKILL", "l", ty("JOB_SKILL", 3.1), k1="one", k2="many")
    side("RESUME", "b", 0.5, "APPLICATION", "t", 0.5, label="used_in")
    side("APPLICATION", "r", ty("APPLICATION", 3.3), "JOB", "l", ty("JOB", 3.3), k1="many", k2="one")
    side("CANDIDATE_PROFILE", "b", 0.5, "RECOMMENDATION", "t", 0.5, label="generates")
    # candidate -> application (M)
    p1, d1 = anc(B["CANDIDATE_PROFILE"], "b", 0.85); p2, d2 = anc(B["APPLICATION"], "t", 0.2)
    conn(f, [p1, (p1[0], 4.0), (p2[0], 4.0), p2], "one", "many", d1, d2, label="submits", lpos=0.5)
    # recommendation -> job (M:1)
    p1, d1 = anc(B["RECOMMENDATION"], "b", 0.8); p2, d2 = anc(B["JOB"], "b", 0.8)
    conn(f, [p1, (p1[0], 1.95), (p2[0], 1.95), p2], "many", "one", d1, d2, label="is_for", lpos=0.5)
    # recruiter -> job
    p1, d1 = anc(B["RECRUITER"], "r", 0.5); p2, d2 = anc(B["JOB"], "b", 0.3)
    conn(f, [p1, (2.0, p1[1]), (2.0, 1.7), (p2[0], 1.7), p2], "one", "many", d1, d2, label="posts", lpos=0.62)
    # recruiter -> org
    side("RECRUITER", "b", 0.5, "ORGANIZATION", "t", 0.5, label="belongs_to", k1="many", k2="one")
    # audit / config -> user
    p1, d1 = anc(B["AUDIT_LOG"], "l", 0.15); p2, d2 = anc(B["USER"], "l", 0.1)
    conn(f, [p1, (0.12, p1[1]), (0.12, p2[1]), p2], "many", "opt", d1, d2, label="acts", lpos=0.45)
    p1, d1 = anc(B["SYSTEM_CONFIG"], "b", 0.5); p2, d2 = anc(B["USER"], "l", 0.45)
    conn(f, [p1, (p1[0], 0.07), (0.05, 0.07), (0.05, p2[1]), p2], "many", "opt", d1, d2, label="updated_by", lpos=0.2)
    # legend
    f.rect(8.1, 0.95, 3.0, 1.15, "", "white", lw=0.8)
    xs = 6.7
    f.text(8.1, 1.45, "Legend", fs=6.8, bold=True)
    for i, (g, lab) in enumerate([("id", "Identity & profile"), ("content", "Content & skills"), ("txn", "Transactions"), ("admin", "Administration")]):
        ec, fc = GROUP[g]
        f.rect(6.82 + (i % 2) * 1.5, 1.2 - (i // 2) * 0.22 + 0.0, 0.16, 0.12, "", "white", lw=0.0) if False else None
        from matplotlib.patches import Rectangle
        f.ax.add_patch(Rectangle((6.78 + (i % 2) * 1.5, 1.17 - (i // 2) * 0.2), 0.16, 0.11, fc=ec, ec=ec, zorder=5))
        f.text(6.98 + (i % 2) * 1.5, 1.225 - (i // 2) * 0.2, lab, fs=5.8, ha="left")
    f.ax.add_patch(Rectangle((6.78, 0.76), 0.16, 0.11, fc="#FFF2CC", ec="#B7950B", zorder=5))
    f.text(6.98, 0.815, "* = addition to approved synopsis schema", fs=5.8, ha="left")
    f.text(6.78, 0.55, "PK primary key, FK foreign key, UQ unique.  Crow's foot = many; || = one; o = optional.", fs=5.4, ha="left")
    f.save(os.path.join(OUT, "er_physical.png"))


if __name__ == "__main__":
    er_chen(); er_physical()
