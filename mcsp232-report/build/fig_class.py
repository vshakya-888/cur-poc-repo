import os
import matplotlib.patches as mp
from dg import Fig, Node

OUT = os.path.join(os.path.dirname(__file__), "..", "diagrams")
LH = 0.118


def cbox(f, name, attrs, meths, cx, cy, w=1.62, stereo=None, fc="#FFFFFF", ec="#1F5FA8"):
    n_lines = max(len(attrs), 1) + (max(len(meths), 1) if meths is not None else 0)
    head = 0.24 + (0.1 if stereo else 0)
    h = head + len(attrs) * LH + 0.06 + ((len(meths) * LH + 0.06) if meths else 0)
    x0, y0 = cx - w / 2, cy + h / 2
    f.ax.add_patch(mp.Rectangle((x0, y0 - h), w, h, fc=fc, ec=ec, lw=1.0, zorder=3))
    f.ax.add_patch(mp.Rectangle((x0, y0 - head), w, head, fc="#DCE9F7", ec=ec, lw=1.0, zorder=4))
    if stereo:
        f.text(cx, y0 - 0.09, stereo, fs=5.6, italic=True, z=6)
        f.text(cx, y0 - head + 0.11, name, fs=6.6, bold=True, z=6)
    else:
        f.text(cx, y0 - head / 2, name, fs=6.6, bold=True, z=6)
    yy = y0 - head - 0.03
    for a in attrs:
        yy -= LH / 2
        f.text(x0 + 0.05, yy, a, fs=5.5, ha="left", z=6)
        yy -= LH / 2
    if meths:
        f.line([(x0, yy - 0.02), (x0 + w, yy - 0.02)], color=ec, lw=0.8, z=5)
        yy -= 0.04
        for m in meths:
            yy -= LH / 2
            f.text(x0 + 0.05, yy, m, fs=5.5, ha="left", z=6)
            yy -= LH / 2
    return dict(x=cx, y=cy, w=w, h=h, x0=x0, y0=y0)


def pt(b, side, t=0.5):
    if side == "t":
        return (b["x0"] + b["w"] * t, b["y0"])
    if side == "b":
        return (b["x0"] + b["w"] * t, b["y0"] - b["h"])
    if side == "l":
        return (b["x0"], b["y0"] - b["h"] * t)
    return (b["x0"] + b["w"], b["y0"] - b["h"] * t)


def assoc(f, pts, m1, m2, name=None, p1=(0.08, 0.08), p2=(0.08, 0.08), dash=False, arrow=False):
    f.line(pts, color="#333333", lw=0.8, ls=(0, (3, 2)) if dash else "-", z=2)
    if arrow:
        f.arrow([pts[-2], pts[-1]], None, lw=0.8, ms=6, ls=(0, (3, 2)) if dash else "-")
    a, b = pts[0], pts[1]
    c, d = pts[-1], pts[-2]
    def off(p, q, o):
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = max((dx * dx + dy * dy) ** 0.5, 1e-6)
        return (p[0] + dx / L * 0.17 + (-dy / L) * o[1] * 1.6, p[1] + dy / L * 0.17 + (dx / L) * o[1] * 1.6)
    if m1:
        x, y = off(a, b, p1); f.text(x, y, m1, fs=5.8, bold=True, color="#B03A48")
    if m2:
        x, y = off(c, d, p2); f.text(x, y, m2, fs=5.8, bold=True, color="#B03A48")
    if name:
        mx, my = f._along(pts, 0.5)
        f.text(mx, my, name, fs=5.5, italic=True, bg="white", color="#444444")


def domain():
    f = Fig(9.7, 6.0)
    X = [1.05, 3.0, 4.95, 6.9, 8.85]
    B = {}
    B["User"] = cbox(f, "User", ["user_id", "full_name", "email", "password_hash", "role", "is_active", "created_at"], ["register()", "authenticate()", "has_role(role)"], X[0], 5.0)
    B["Cand"] = cbox(f, "CandidateProfile", ["candidate_id", "phone", "location", "headline", "total_experience", "education_level"], ["update_profile()", "active_resume()"], X[1], 5.0)
    B["Resume"] = cbox(f, "Resume", ["resume_id", "file_path", "parsed_text", "embedding", "total_experience", "uploaded_at"], ["skills()"], X[2], 5.0)
    B["RS"] = cbox(f, "ResumeSkill", ["proficiency"], None, X[3], 5.0, fc="#F6F6F6")
    B["Skill"] = cbox(f, "Skill", ["skill_id", "skill_name", "category", "aliases"], ["canonical_name()"], X[4], 5.0)
    B["Rec"] = cbox(f, "Recruiter", ["recruiter_id", "designation"], ["post_job()", "update_status()"], X[0], 2.75)
    B["Rcm"] = cbox(f, "Recommendation", ["recommendation_id", "score", "generated_at"], None, X[1], 2.95)
    B["App"] = cbox(f, "Application", ["application_id", "match_score", "semantic_score", "skill_score", "status", "applied_at"], ["change_status(new)"], X[2], 2.75)
    B["Job"] = cbox(f, "Job", ["job_id", "title", "description", "min_experience", "location", "employment_type", "status", "posted_date", "embedding"], ["open()", "close()", "required_skills()"], X[3], 2.6)
    B["JS"] = cbox(f, "JobSkill", ["weight"], None, X[4], 3.0, fc="#F6F6F6")
    B["Org"] = cbox(f, "Organization", ["org_id", "org_name", "industry", "location"], None, X[0], 0.72)
    B["Log"] = cbox(f, "AuditLog", ["log_id", "action", "entity_type", "entity_id", "details", "created_at"], None, X[1], 0.75)
    B["Cfg"] = cbox(f, "SystemConfig", ["config_key", "config_value", "updated_at"], None, X[2], 0.75)
    P = lambda k, s, t=0.5: pt(B[k], s, t)
    assoc(f, [P("User", "r", 0.2), P("Cand", "l", 0.2)], "1", "0..1", "has")
    assoc(f, [P("User", "b", 0.5), P("Rec", "t", 0.5)], "1", "0..1", "acts as")
    assoc(f, [P("Cand", "r", 0.2), P("Resume", "l", 0.2)], "1", "*", "uploads")
    assoc(f, [P("Resume", "r", 0.2), P("RS", "l", 0.2)], "1", "*")
    assoc(f, [P("RS", "r", 0.2), P("Skill", "l", 0.2)], "*", "1")
    assoc(f, [P("Skill", "b", 0.5), P("JS", "t", 0.5)], "1", "*")
    assoc(f, [P("JS", "l", 0.3), P("Job", "r", 0.3)], "*", "1")
    assoc(f, [P("Resume", "b", 0.5), P("App", "t", 0.5)], "1", "*", "used in")
    assoc(f, [P("App", "r", 0.3), P("Job", "l", 0.3)], "*", "1", "for")
    assoc(f, [P("Cand", "b", 0.5), P("Rcm", "t", 0.5)], "1", "*", "generates")
    p1 = P("Cand", "b", 0.85); p2 = P("App", "t", 0.2)
    assoc(f, [p1, (p1[0], 3.95), (p2[0], 3.95), p2], "1", "*", "submits")
    p1 = P("Rcm", "b", 0.8); p2 = P("Job", "b", 0.8)
    assoc(f, [p1, (p1[0], 1.55), (p2[0], 1.55), p2], "*", "1", "is for")
    p1 = P("Rec", "r", 0.3); p2 = P("Job", "b", 0.3)
    assoc(f, [p1, (2.0, p1[1]), (2.0, 1.35), (p2[0], 1.35), p2], "1", "*", "posts")
    assoc(f, [P("Rec", "b", 0.5), P("Org", "t", 0.5)], "*", "1", "belongs to")
    p1 = P("Log", "l", 0.3); p2 = P("User", "l", 0.5)
    assoc(f, [p1, (0.12, p1[1]), (0.12, p2[1]), p2], "*", None, "acts (0..1)")
    f.save(os.path.join(OUT, "class_domain.png"))


def services():
    f = Fig(6.3, 5.5)
    B = {}
    B["Parser"] = cbox(f, "ResumeParser", ["- extractor: SkillExtractor", "- backend: SimilarityBackend"], ["parse(file): ParsedResume", "extract_text(file)", "segment(text)", "extract_entities(text)", "compute_experience(spans)"], 1.2, 4.35, w=2.2)
    B["SkillX"] = cbox(f, "SkillExtractor", ["- matcher: PhraseMatcher"], ["build_matcher(skills)", "extract(text): set[skill_id]"], 1.2, 2.55, w=2.2)
    B["Iface"] = cbox(f, "SimilarityBackend", [], ["vectorise(text): vector", "similarity(a, b): float"], 4.75, 4.75, w=2.1, stereo="<<interface>>")
    B["Emb"] = cbox(f, "EmbeddingBackend", ["- model: SentenceTransformer"], ["encode_chunks(text)"], 3.55, 3.2, w=1.85)
    B["Tf"] = cbox(f, "TfidfBackend", ["- vectoriser (frozen)"], ["fit(corpus)", "transform(text)"], 5.75, 3.2, w=1.05) if False else cbox(f, "TfidfBackend", ["- vectoriser (frozen)"], ["fit(corpus)", "transform(text)"], 5.35, 3.2, w=1.3)
    B["Match"] = cbox(f, "MatchingEngine", ["- w1, w2 (from SYSTEM_CONFIG)"], ["match_score(resume, job)", "weighted_skill_overlap(r, j)", "rank(job_id, top_k)"], 3.7, 1.7, w=2.3)
    B["Reco"] = cbox(f, "RecommendationEngine", ["- top_n, min_score"], ["recommend(candidate_id)"], 1.0, 0.5, w=1.85)
    B["AppS"] = cbox(f, "ApplicationService", [], ["apply(candidate, job, resume)", "change_status(app, new)"], 3.3, 0.5, w=1.9)
    B["Rep"] = cbox(f, "ReportService", [], ["shortlist_report(job)", "skill_gap_report(job)", "export_csv / export_pdf"], 5.3, 0.55, w=1.75)
    P = lambda k, s, t=0.5: pt(B[k], s, t)
    dk = dict(lw=0.8, ls=(0, (3, 2)), ms=6, fs=5.6)
    f.arrow([P("Parser", "r", 0.2), P("Iface", "l", 0.35)], "uses", lpos=0.5, loff=(0, 0.09), **dk)
    f.arrow([P("Parser", "b", 0.5), P("SkillX", "t", 0.5)], "uses", lpos=0.5, loff=(0.2, 0), **dk)
    f.arrow([P("Emb", "t", 0.5), P("Iface", "b", 0.2)], None, lw=0.8, ms=9, hollow=True, ls=(0, (3, 2)))
    f.arrow([P("Tf", "t", 0.5), P("Iface", "b", 0.8)], None, lw=0.8, ms=9, hollow=True, ls=(0, (3, 2)))
    f.text(4.55, 3.95, "implements", fs=5.6, italic=True, bg="white")
    mr = P("Match", "r", 0.4)
    f.arrow([mr, (6.15, mr[1]), (6.15, P("Iface", "r", 0.7)[1]), P("Iface", "r", 0.7)], "uses", lpos=0.3, loff=(-0.13, 0), **dk)
    f.arrow([P("Reco", "t", 0.5), (1.0, 1.0), (P("Match", "l", 0.5)[0], 1.0) if False else (2.1, 1.0), (2.1, P("Match", "l", 0.5)[1]), P("Match", "l", 0.5)], "uses", lpos=0.35, loff=(0, 0.09), **dk)
    f.arrow([P("AppS", "t", 0.5), (3.3, 1.12), (3.3, P("Match", "b", 0.5)[1])] if False else [P("AppS", "t", 0.5), P("Match", "b", 0.3)], "uses", lpos=0.5, loff=(0.2, 0), **dk)
    f.arrow([P("Rep", "l", 0.5), P("AppS", "r", 0.5)], "reads", lpos=0.5, loff=(0, 0.09), **dk)
    f.save(os.path.join(OUT, "class_services.png"))


if __name__ == "__main__":
    domain(); services()
