import os, subprocess, textwrap
from dg import Fig, PAL

OUT = os.path.join(os.path.dirname(__file__), "..", "diagrams")


def circ_x(cx, cy, r, y, side):
    import math
    dy = y - cy
    dx = math.sqrt(max(r * r - dy * dy, 0))
    return cx - dx if side == "l" else cx + dx


def dfd0():
    f = Fig(6.3, 4.45)
    cx, cy, r = 3.15, 2.2, 0.82
    f.ell(cx, cy, 2 * r, 2 * r, "0\nIntelligent Resume\nScreening and Job\nRecommendation\nSystem", "proc", fs=7.6, bold=True, lw=1.6)
    cand = f.rect(0.68, cy, 1.18, 0.55, "Candidate", "ent", fs=8.5, bold=True)
    rec = f.rect(cx, 4.12, 1.5, 0.5, "Recruiter", "ent", fs=8.5, bold=True)
    adm = f.rect(cx, 0.33, 1.5, 0.5, "Administrator", "ent", fs=8.5, bold=True)
    # candidate flows
    yu, yd = cy + 0.22, cy - 0.22
    f.arrow([(cand.r()[0], yu), (circ_x(cx, cy, r, yu, "l"), yu)])
    f.arrow([(circ_x(cx, cy, r, yd, "l"), yd), (cand.r()[0], yd)])
    f.text(1.72, yu + 0.52, "Credentials, profile data,\nresume file (PDF/DOCX),\njob applications", fs=6.4, ls=1.1)
    f.text(1.72, yd - 0.52, "Parsed-resume summary,\njob recommendations,\napplication status", fs=6.4, ls=1.1)
    # recruiter flows (vertical)
    xl, xr = cx - 0.42, cx + 0.42
    f.arrow([(xl, rec.b()[1]), (xl, cy + (r * 0.9))])
    f.arrow([(xr, cy + (r * 0.9)), (xr, rec.b()[1])])
    f.text(xl - 0.08, 3.38, "Credentials, job postings with\nrequired skills, application-status\nupdates, report requests", fs=6.4, ha="right", ls=1.1)
    f.text(xr + 0.08, 3.38, "Ranked candidate shortlist,\napplication pipeline,\nreports (PDF/CSV)", fs=6.4, ha="left", ls=1.1)
    # administrator flows
    f.arrow([(xl, adm.t()[1]), (xl, cy - (r * 0.9))], head="-|>")
    f.arrow([(xr, cy - (r * 0.9)), (xr, adm.t()[1])])
    f.text(xl - 0.08, 1.05, "Credentials, skill-master updates,\nscoring-weight configuration,\nuser-management actions", fs=6.4, ha="right", ls=1.1)
    f.text(xr + 0.08, 1.05, "Audit-log extracts, usage\nstatistics, user list", fs=6.4, ha="left", ls=1.1)
    # fix directions: administrator -> system goes up (arrowhead at process)
    f.save(os.path.join(OUT, "dfd0.png"))



def dfd1():
    from fig_dfd1 import draw
    draw(OUT)


def dfd2():
    f = Fig(6.3, 7.7)
    f.text(3.15, 7.5, "Level-2 decomposition of Process 4.0 - Matching and Screening Engine", fs=8, bold=True, color="#1F3864")
    d2 = f.store(1.7, 6.85, 1.6, 0.4, "D2", "Resume", fs=7.4)
    d3 = f.store(3.95, 6.85, 1.6, 0.4, "D3", "Job", fs=7.4)
    p6 = f.ell(0.78, 5.7, 1.45, 0.8, "6.0\nApplication\nTracking", "proc", fs=7, bold=True)
    p1 = f.ell(2.85, 5.7, 2.1, 0.9, "4.1\nText Pre-processing", "proc", fs=8, bold=True)
    d4 = f.store(5.15, 5.7, 1.5, 0.4, "D4", "Skill", fs=7.4)
    p2 = f.ell(2.85, 4.2, 2.1, 0.9, "4.2\nEmbedding /\nVectorisation", "proc", fs=8, bold=True)
    p3 = f.ell(5.0, 4.2, 2.0, 0.9, "4.3\nWeighted Skill\nMatching", "proc", fs=8, bold=True)
    p4 = f.ell(2.85, 2.65, 2.1, 0.9, "4.4\nSimilarity\nScoring", "proc", fs=8, bold=True)
    d7 = f.store(5.2, 2.0, 1.7, 0.4, "D7", "Audit & Config", fs=7.4)
    p5 = f.ell(2.85, 1.2, 2.1, 0.9, "4.5\nRank &\nShortlist", "proc", fs=8, bold=True)
    d5 = f.store(2.85, 0.28, 1.9, 0.4, "D5", "Application", fs=7.4)
    k = dict(fs=6.3, lw=0.85)
    f.arrow([(p6.r()[0], 5.7), (p1.l()[0] + 0.03, 5.7)], "F32", lpos=0.5, loff=(0, -0.13), lbg=None, **k)
    f.text(1.25, 6.28, "scoring request from 6.0", fs=6.3, ha="center")
    f.arrow([(1.7, d2.b()[1]), (1.7, 6.15), (2.3, 6.1)], "F16: resume text", lpos=0.45, lha="right", loff=(-0.06, 0), lbg=None, **k)
    f.arrow([(3.95, d3.b()[1]), (3.95, 6.15), (3.4, 6.1)], "F17: job description", lpos=0.45, lha="left", loff=(0.06, 0), lbg=None, **k)
    f.arrow([(2.85, p1.b()[1]), (2.85, p2.t()[1])], "cleaned tokens, lemmas", lpos=0.5, **k)
    f.arrow([(5.15, d4.b()[1]), (5.0, p3.t()[1])], "F18: skill sets\nand weights", lpos=0.5, lha="left", loff=(0.08, 0), lbg=None, **k)
    f.arrow([(2.85, p2.b()[1]), (2.85, p4.t()[1])], "dense vectors / TF-IDF vectors\n(cosine inputs)", lpos=0.5, **k)
    f.arrow([(p3.b()[0] - 0.5, p3.b()[1] + 0.02), (3.7, 2.9)], "weighted_skill_overlap\n(0 to 1)", lpos=0.45, lha="left", loff=(0.12, -0.05), lbg=None, **k)
    f.arrow([(d7.l()[0], 2.0), (3.75, 2.42)], "F19: weights w1, w2", lpos=0.5, loff=(-0.35, -0.2), lbg=None, **k)
    f.arrow([(2.85, p4.b()[1]), (2.85, p5.t()[1])], "composite match score (0-100)\nper resume-job pair", lpos=0.5, **k)
    f.arrow([(2.85, p5.b()[1]), (2.85, d5.t()[1])], "F20: match_score, rank", lpos=0.5, **k)
    f.save(os.path.join(OUT, "dfd2.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    dfd0(); dfd1(); dfd2()
