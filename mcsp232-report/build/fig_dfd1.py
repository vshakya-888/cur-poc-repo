import math, os
from dg import Fig, Node

ROWS = [5.3, 3.9, 2.5, 1.1]
XPA, XSA = 1.95, 4.0         # column A: process, stores
XSB, XPB = 5.7, 7.55       # column B: stores, process
SW, SH, PITCH = 1.3, 0.25, 0.29


def draw(out):
    f = Fig(9.7, 6.35)
    P = {}

    def proc(key, x, y, text):
        n = f.ell(x, y, 1.5, 0.82, text, fs=7.1, bold=True)
        P[key] = n
        return n

    def stores(cx, y, items):
        n = len(items)
        res = {}
        top = y + (n - 1) * PITCH / 2
        for i, (ident, name) in enumerate(items):
            yy = top - i * PITCH
            res[ident + name] = f.store(cx, yy, SW, SH, ident, name, fs=6.8)
        return res

    def ep(n, tgt):
        dx, dy = tgt[0] - n.x, tgt[1] - n.y
        a, b = n.w / 2, n.h / 2
        t = 1 / math.sqrt((dx / a) ** 2 + (dy / b) ** 2)
        return (n.x + dx * t, n.y + dy * t)

    def link(p, st, code, direction, side, both=False):
        """direction: 'out' process->store, 'in' store->process."""
        sx = st.l()[0] if side == "right" else st.r()[0]
        pt = (sx, st.y)
        pp = ep(p, pt)
        a, b = (pp, pt) if direction == "out" else (pt, pp)
        f.arrow([a, b], code, lpos=0.5, fs=6, lw=0.75, ms=5.5, both=both)

    def cell(key, x, y, text, items, side):
        p = proc(key, x, y, text)
        sx = XSA if side == "right" else XSB
        st = stores(sx, y, [(i, n) for i, n, _, _ in items])
        for (i, n, code, d) in items:
            node = st[i + n]
            if d == "both":
                link(p, node, code, "out", side, both=True)
            else:
                link(p, node, code, d, side)
        return p

    r1, r2, r3, r4 = ROWS
    p10 = cell("1.0", XPA, r1, "1.0\nUser &\nAuthentication", [("D1", "User", "F05", "both"), ("D7", "Audit & Config", "F06", "out")], "right")
    p80 = cell("8.0", XPB, r1, "8.0\nAdministration", [("D4", "Skill", "F40", "both"), ("D1", "User", "F41", "both"), ("D7", "Audit & Config", "F42", "both")], "left")
    p20 = cell("2.0", XPA, r2, "2.0\nResume Upload\n& Parsing", [("D4", "Skill", "F09 / F11", "both"), ("D2", "Resume", "F10", "out")], "right")
    p30 = cell("3.0", XPB, r2, "3.0\nJob Posting &\nManagement", [("D3", "Job", "F14", "out"), ("D4", "Skill", "F15", "both")], "left")
    p50 = cell("5.0", XPA, r3, "5.0\nJob\nRecommendation", [("D2", "Resume", "F21", "in"), ("D3", "Job", "F22", "in"), ("D4", "Skill", "F23", "in"), ("D6", "Recommendation", "F24", "out")], "right")
    p70 = cell("7.0", XPB, r3, "7.0\nReports &\nDashboard", [("D5", "Application", "F33", "in"), ("D3", "Job", "F34", "in"), ("D4", "Skill", "F35", "in")], "left")
    p60 = cell("6.0", XPA, r4, "6.0\nApplication\nTracking", [("D5", "Application", "F30", "both"), ("D7", "Audit & Config", "F31", "out")], "right")
    p40 = cell("4.0", XPB, r4, "4.0\nMatching &\nScreening Engine", [("D2", "Resume", "F16", "in"), ("D3", "Job", "F17", "in"), ("D4", "Skill", "F18", "in"), ("D7", "Audit & Config", "F19", "in"), ("D5", "Application", "F20", "out")], "left")

    # external entities
    cand = f.rect(0.36, 3.2, 0.62, 4.55, "", "ent")
    f.text(0.36, 3.2, "Candidate", fs=9, bold=True, rot=90)
    rec = f.rect(9.15, 3.2, 0.72, 1.15, "", "ent")
    f.text(9.15, 3.2, "Recruiter", fs=8.5, bold=True, rot=90)
    adm = f.rect(9.15, 5.3, 0.72, 1.1, "", "ent")
    f.text(9.15, 5.3, "Administrator", fs=7.6, bold=True, rot=90)

    def hz(ent_x, p, code, dy=0.0, ent_side="r", both=True):
        y = p.y + dy
        pe = ep(p, (ent_x, y))
        f.arrow([(ent_x, y), pe], code, lpos=0.5, fs=6, lw=0.75, ms=5.5, both=both)

    hz(cand.r()[0], p10, "F01 / F02", 0.0)
    hz(cand.r()[0], p20, "F07 / F08", 0.0)
    hz(cand.r()[0], p50, "F26 / F25", 0.0)
    hz(cand.r()[0], p60, "F27 / F28", 0.0)
    hz(adm.l()[0], p80, "F38 / F39", 0.0)
    hz(rec.l()[0], p30, "F12 / F13", 0.0)
    hz(rec.l()[0], p70, "F37 / F36", 0.0)
    # buses: recruiter / administrator <-> 1.0 (top), recruiter -> 6.0 (bottom)
    top1 = (XPA + 0.2, r1 + 0.41)
    f.arrow([(9.15, adm.t()[1]), (9.15, 6.0), (XPA + 0.35, 6.0), (XPA + 0.35, r1 + 0.405)], "F43 / F44", lpos=0.62, fs=6, lw=0.75, both=True, ms=5.5)
    f.arrow([(rec.r()[0], 3.4), (9.6, 3.4), (9.6, 6.2), (XPA - 0.35, 6.2), (XPA - 0.35, r1 + 0.34)], "F03 / F04", lpos=0.8, fs=6, lw=0.75, both=True, ms=5.5)
    f.arrow([(rec.b()[0] - 0.15, rec.b()[1]), (rec.b()[0] - 0.15, 0.08), (XPA - 0.1, 0.08), (XPA - 0.1, r4 - 0.41)], "F29", lpos=0.62, fs=6, lw=0.75, ms=5.5)
    f.arrow([(XPA + 0.6, r4 - 0.33), (XPA + 0.6, 0.27), (XPB + 0.0, 0.27), (XPB, r4 - 0.41)], "F32", lpos=0.45, fs=6, lw=0.75, ms=5.5)
    f.text(4.85, 6.3, "", fs=1)
    f.save(os.path.join(out, "dfd1.png"))


if __name__ == "__main__":
    draw(os.path.join(os.path.dirname(__file__), "..", "diagrams"))
