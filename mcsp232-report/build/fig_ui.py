"""Low-fidelity UI wireframes (design mock-ups; NOT screenshots of a working system)."""
import os
import matplotlib.patches as mp
from dg import Fig

OUT = os.path.join(os.path.dirname(__file__), "..", "diagrams")
BLUE = "#2B6CB0"
GREY = "#BBBBBB"


class Wire:
    def __init__(self, title, url, h=3.7, user="role: -"):
        self.f = Fig(6.3, h)
        f = self.f
        self.h = h
        f.ax.add_patch(mp.Rectangle((0.03, 0.03), 6.24, h - 0.06, fc="white", ec="#555555", lw=1.2, zorder=1))
        f.ax.add_patch(mp.Rectangle((0.03, h - 0.33), 6.24, 0.3, fc="#E3E6EA", ec="#555555", lw=1.0, zorder=2))
        for i, c in enumerate(("#E06C75", "#E5C07B", "#98C379")):
            f.ax.add_patch(mp.Circle((0.16 + i * 0.13, h - 0.18), 0.045, fc=c, ec="none", zorder=3))
        f.rect(3.3, h - 0.18, 3.2, 0.19, url, "white", fs=5.8, rounded=0.03, lw=0.6, z=3)
        f.ax.add_patch(mp.Rectangle((0.03, h - 0.65), 6.24, 0.32, fc="#1F3864", ec="none", zorder=2))
        f.text(0.15, h - 0.49, "IRSJR System", fs=7, bold=True, color="white", ha="left", z=4)
        f.text(6.15, h - 0.49, user, fs=5.8, color="white", ha="right", z=4)
        self.top = h - 1.0

    def nav(self, items, x0=1.7, active=0):
        for i, t in enumerate(items):
            self.f.text(x0 + i * 0.8, self.h - 0.49, t, fs=5.8, color="#FFFFFF" if i != active else "#FFD966", bold=i == active, z=4)

    def box(self, x, y, w, h, text="", style="white", fs=6, **kw):
        return self.f.rect(x, y, w, h, text, style, fs=fs, rounded=0.03, lw=0.8, **kw)

    def field(self, x, y, w, label, val="", h=0.2):
        self.f.text(x, y + 0.17, label, fs=5.6, ha="left", color="#333333")
        self.f.rect(x + w / 2, y, w, h, val, "white", fs=5.5, rounded=0.02, lw=0.7, ha="left", tc="#777777")

    def btn(self, x, y, w, text, primary=True, h=0.22):
        self.f.rect(x, y, w, h, text, "proc" if primary else "grey", fs=5.8, bold=True, rounded=0.04, lw=0.9)

    def chip(self, x, y, text, st="ent"):
        w = 0.11 + 0.052 * len(text)
        self.f.rect(x + w / 2, y, w, 0.17, text, st, fs=5.3, rounded=0.08, lw=0.7)
        return w

    def bar(self, x, y, w, frac, label=None):
        self.f.ax.add_patch(mp.Rectangle((x, y - 0.045), w, 0.09, fc="#E8E8E8", ec="#888888", lw=0.5, zorder=3))
        self.f.ax.add_patch(mp.Rectangle((x, y - 0.045), w * frac, 0.09, fc="#7FB3E6", ec="none", zorder=4))
        if label:
            self.f.text(x + w + 0.05, y, label, fs=5.4, ha="left")

    def table(self, x, y, widths, header, rows, rh=0.19):
        cx = x
        tot = sum(widths)
        self.f.ax.add_patch(mp.Rectangle((x, y - rh), tot, rh, fc="#DCE9F7", ec="#777777", lw=0.6, zorder=3))
        for w, h in zip(widths, header):
            self.f.text(cx + 0.04, y - rh / 2, h, fs=5.4, bold=True, ha="left", z=5)
            cx += w
        for r, row in enumerate(rows):
            yy = y - rh * (r + 2)
            self.f.ax.add_patch(mp.Rectangle((x, yy), tot, rh, fc="white", ec="#AAAAAA", lw=0.5, zorder=3))
            cx = x
            for w, c in zip(widths, row):
                self.f.text(cx + 0.04, yy + rh / 2, c, fs=5.3, ha="left", z=5, color="#444444")
                cx += w

    def note(self, text):
        self.f.text(3.15, 0.1, text, fs=5.2, italic=True, color="#777777")

    def save(self, name):
        self.note("Design wireframe (mock-up). Not a screenshot of an implemented system; all values are placeholders.")
        self.f.save(os.path.join(OUT, name))


def login():
    w = Wire("Wireframe W1: Registration and login", "https://<host>/accounts/login/", 3.7)
    f = w.f
    w.box(1.6, 1.95, 2.6, 2.25, "", "white")
    f.text(1.6, 2.85, "Sign in", fs=8, bold=True)
    w.field(0.55, 2.5, 2.1, "E-mail", "name@example.com")
    w.field(0.55, 2.05, 2.1, "Password", "••••••••")
    w.btn(1.6, 1.65, 2.1, "Login")
    f.text(1.6, 1.3, "New user?  Register as Candidate / Recruiter", fs=5.6, color=BLUE)
    w.box(4.7, 1.95, 2.6, 2.25, "", "white")
    f.text(4.7, 2.85, "Register", fs=8, bold=True)
    w.field(3.65, 2.5, 2.1, "Full name", "")
    w.field(3.65, 2.1, 2.1, "E-mail", "")
    w.field(3.65, 1.7, 2.1, "Password (min. length enforced)", "")
    f.text(4.1, 1.38, "Role:  (o) Candidate   ( ) Recruiter", fs=5.6)
    w.btn(4.7, 1.1, 2.1, "Create account")
    w.save("wf_login.png")


def cand_dash():
    w = Wire("Wireframe W2: Candidate dashboard", "https://<host>/candidate/dashboard/", 3.9, "role: Candidate")
    w.nav(["Dashboard", "Profile", "Resume", "Jobs", "Applications"])
    f = w.f
    for i, (t, v) in enumerate([("Profile completeness", "--%"), ("Active resume", "<file name>"), ("Applications", "--"), ("Recommendations", "--")]):
        x = 0.85 + i * 1.5
        w.box(x, 2.75, 1.35, 0.7, "", "white")
        f.text(x, 2.9, t, fs=5.6, color="#555555"); f.text(x, 2.62, v, fs=7.2, bold=True)
    f.text(0.2, 2.2, "Top recommended jobs", fs=6.8, bold=True, ha="left")
    w.table(0.2, 2.1, [2.2, 1.4, 0.9, 1.4], ["Job title / organisation", "Location", "Match", ""], [["<Job title> - <Organisation>", "<City>", "--.-%", "[View]  [Apply]"]] * 3 + [["...", "", "", ""]], rh=0.21)
    f.text(0.2, 0.95, "Recent application status", fs=6.8, bold=True, ha="left")
    w.table(0.2, 0.85, [2.8, 1.5, 1.6], ["Job", "Applied on", "Status"], [["<Job title>", "<date>", "Applied / Shortlisted / ..."]] * 2, rh=0.19)
    w.save("wf_cand_dash.png")


def resume_up():
    w = Wire("Wireframe W3: Resume upload and parsed-resume review", "https://<host>/candidate/resume/upload/", 4.1, "role: Candidate")
    w.nav(["Dashboard", "Profile", "Resume", "Jobs", "Applications"], active=2)
    f = w.f
    w.box(1.5, 2.85, 2.6, 0.95, "", "grey", ls="--") if False else None
    f.rect(1.5, 2.85, 2.6, 0.95, "Drag and drop resume here\nor  [Browse]   (PDF / DOCX, size limit shown)", "grey", fs=6.3, rounded=0.04, ls="--", lw=0.9)
    w.btn(1.5, 2.2, 1.5, "Upload and parse")
    f.text(0.25, 1.85, "Processing status:  Uploaded > Text extracted > Parsed > Embedded", fs=5.6, ha="left", color="#555555")
    w.box(4.65, 2.5, 3.15, 1.65, "", "white")
    f.text(4.65, 3.17, "Parsed summary (editable before saving)", fs=6.4, bold=True)
    w.field(3.2, 2.85, 1.45, "Name", "<parsed name>"); w.field(4.75, 2.85, 1.45, "E-mail", "<parsed e-mail>")
    w.field(3.2, 2.4, 1.45, "Phone", "<parsed phone>"); w.field(4.75, 2.4, 1.45, "Experience (years)", "<x.x>")
    w.field(3.2, 1.95, 3.0, "Education", "<parsed qualification>")
    f.text(0.25, 1.45, "Extracted skills (click x to remove; + to add from the skill master)", fs=6, bold=True, ha="left")
    x = 0.25
    for s in ["<skill 1>", "<skill 2>", "<skill 3>", "<skill 4>", "<skill 5>", "<skill 6>"]:
        x += w.chip(x, 1.15, s + " x") + 0.08
    w.btn(5.2, 0.55, 1.6, "Confirm and save")
    w.btn(0.95, 0.55, 1.4, "Cancel", primary=False)
    w.save("wf_resume.png")


def job_search():
    w = Wire("Wireframe W4: Job search and personalised recommendations", "https://<host>/candidate/jobs/", 4.2, "role: Candidate")
    w.nav(["Dashboard", "Profile", "Resume", "Jobs", "Applications"], active=3)
    f = w.f
    w.box(0.75, 2.2, 1.3, 2.0, "", "white")
    f.text(0.75, 3.05, "Filters", fs=6.4, bold=True)
    for i, t in enumerate(["Keyword", "Location", "Employment type", "Min. experience"]):
        w.field(0.2, 2.75 - i * 0.4, 1.1, t, "")
    w.btn(0.75, 1.3, 1.0, "Apply filters")
    f.text(1.6, 3.2, "Recommended for you  (ordered by match score)", fs=6.5, bold=True, ha="left")
    for i in range(3):
        y = 2.65 - i * 0.82
        w.box(3.95, y - 0.05, 4.4, 0.72, "", "white")
        f.text(1.75, y + 0.22, "<Job title> - <Organisation>, <Location>", fs=6.3, bold=True, ha="left")
        w.bar(1.75, y - 0.0, 1.5, 0.6 - i * 0.12, "Match --.-%")
        f.text(1.75, y - 0.17, "Matched skills:", fs=5.3, ha="left"); x = 2.55
        for s in ["<s1>", "<s2>"]:
            x += w.chip(x, y - 0.17, s) + 0.05
        f.text(3.65, y - 0.17, "Missing:", fs=5.3, ha="left"); x = 4.05
        for s in ["<s3>"]:
            x += w.chip(x, y - 0.17, s, "red") + 0.05
        w.btn(5.45, y + 0.1, 0.8, "View"); w.btn(5.45, y - 0.18, 0.8, "Apply")
    w.save("wf_jobs.png")


def post_job():
    w = Wire("Wireframe W5: Recruiter - post / edit job", "https://<host>/recruiter/jobs/new/", 4.2, "role: Recruiter")
    w.nav(["Dashboard", "My jobs", "Candidates", "Reports"], active=1)
    f = w.f
    w.field(0.25, 3.0, 2.9, "Job title", "<title>"); w.field(3.3, 3.0, 2.7, "Location", "<city>")
    w.field(0.25, 2.55, 2.9, "Employment type", "full-time / part-time / intern"); w.field(3.3, 2.55, 2.7, "Minimum experience (years)", "<x.x>")
    f.rect(1.7, 1.85, 3.2, 0.7, "Job description (free text; used for the semantic embedding)", "white", fs=5.8, rounded=0.03, lw=0.7)
    f.text(3.45, 2.2, "Required skills and importance weights", fs=6.2, bold=True, ha="left")
    w.table(3.45, 2.1, [1.5, 1.0, 0.3], ["Skill (from master)", "Weight (0-1]", ""], [["<skill>", "<0.xx>", "x"]] * 3 + [["+ add skill", "", ""]], rh=0.19)
    w.btn(0.9, 0.75, 1.3, "Save as draft", primary=False); w.btn(2.4, 0.75, 1.3, "Publish (status = open)")
    f.text(0.25, 0.45, "Validation: title and description mandatory; weights in (0,1]; at least one skill.", fs=5.4, ha="left", italic=True)
    w.save("wf_postjob.png")


def shortlist():
    w = Wire("Wireframe W6: Recruiter - ranked candidate shortlist for a job", "https://<host>/recruiter/jobs/<id>/ranking/", 4.1, "role: Recruiter")
    w.nav(["Dashboard", "My jobs", "Candidates", "Reports"], active=2)
    f = w.f
    f.text(0.2, 3.1, "Job: <title>      Weights in use:  w1 = <0.xx>,  w2 = <0.xx>", fs=6.2, bold=True, ha="left")
    w.table(0.2, 2.95, [0.4, 1.35, 0.8, 0.8, 0.8, 0.75, 1.1], ["#", "Candidate", "Match score", "Semantic", "Skill overlap", "Exp. (y)", "Status"],
            [["1", "<Candidate A>", "--.--", "-.---", "-.---", "x.x", "[Applied v]"], ["2", "<Candidate B>", "--.--", "-.---", "-.---", "x.x", "[Applied v]"],
             ["3", "<Candidate C>", "--.--", "-.---", "-.---", "x.x", "[Applied v]"], ["...", "", "", "", "", "", ""]], rh=0.21)
    w.btn(1.1, 1.3, 1.5, "View resume / profile", primary=False); w.btn(2.9, 1.3, 1.6, "Export shortlist (PDF/CSV)", primary=False)
    f.text(0.2, 0.85, "Row details (on click): matched skills, missing skills, parsed experience, resume download.", fs=5.6, ha="left", italic=True)
    f.text(0.2, 0.62, "Status options: Applied, Shortlisted, Interview, Rejected (changes are written to the audit log).", fs=5.6, ha="left", italic=True)
    w.save("wf_shortlist.png")


def tracking():
    w = Wire("Wireframe W7: Application tracking (candidate and recruiter views)", "https://<host>/applications/", 3.8)
    f = w.f
    f.text(1.6, 3.0, "Candidate view", fs=6.6, bold=True)
    w.table(0.2, 2.9, [1.2, 0.8, 0.9], ["Job", "Applied", "Status"], [["<Job title>", "<date>", "Applied"], ["<Job title>", "<date>", "Shortlisted"], ["<Job title>", "<date>", "Interview"]], rh=0.21)
    f.text(4.7, 3.0, "Recruiter pipeline for one job", fs=6.6, bold=True)
    for i, t in enumerate(["Applied", "Shortlisted", "Interview", "Rejected"]):
        x = 3.45 + i * 0.7
        w.box(x, 1.9, 0.64, 1.7, "", "grey" if t != "Rejected" else "red")
        f.text(x, 2.65, t, fs=5.6, bold=True)
        for j in range(2 if i < 2 else 1):
            w.box(x, 2.3 - j * 0.4, 0.54, 0.3, "<cand.>\n--.-", "white", fs=4.9)
    f.text(1.6, 1.0, "Status is read-only for the candidate; only recruiters can change it.", fs=5.4, italic=True)
    w.save("wf_tracking.png")


def admin():
    w = Wire("Wireframe W8: Administration console", "https://<host>/admin-console/", 4.2, "role: Administrator")
    w.nav(["Skills", "Users", "Scoring weights", "Audit log"], active=2)
    f = w.f
    f.text(0.25, 3.15, "Scoring weights (Module 8)", fs=6.8, bold=True, ha="left")
    f.text(0.25, 2.8, "w1  semantic similarity weight", fs=5.9, ha="left"); w.bar(2.2, 2.8, 2.2, 0.5, "<0.xx>")
    f.text(0.25, 2.45, "w2  weighted skill-overlap weight", fs=5.9, ha="left"); w.bar(2.2, 2.45, 2.2, 0.5, "<0.xx>")
    f.text(0.25, 2.15, "Validation: w1 >= 0, w2 >= 0 and w1 + w2 = 1 (w2 is derived from w1).", fs=5.4, ha="left", italic=True)
    w.btn(5.3, 2.6, 1.2, "Save weights")
    f.text(0.25, 1.75, "Skill master", fs=6.8, bold=True, ha="left")
    w.table(0.25, 1.65, [1.6, 1.2, 1.9, 0.8], ["Skill name", "Category", "Aliases", "Action"], [["<skill>", "<category>", "<alias 1>, <alias 2>", "Edit / Delete"], ["<skill>", "<category>", "<alias>", "Edit / Delete"], ["+ Add skill", "", "", ""]], rh=0.19)
    w.save("wf_admin.png")


def dashboard():
    w = Wire("Wireframe W9: Recruiter reports and dashboard", "https://<host>/recruiter/reports/", 4.2, "role: Recruiter")
    w.nav(["Dashboard", "My jobs", "Candidates", "Reports"], active=3)
    f = w.f
    for i, (t) in enumerate(["Open jobs", "Applications", "Shortlisted", "Interviews"]):
        x = 0.85 + i * 1.5
        w.box(x, 3.05, 1.35, 0.55, "", "white")
        f.text(x, 3.18, t, fs=5.6, color="#555555"); f.text(x, 2.93, "--", fs=8, bold=True)
    w.box(1.6, 1.85, 3.0, 1.35, "", "white")
    f.text(1.6, 2.4, "Applications per job\n(bar chart placeholder)", fs=5.8, color="#777777")
    for i, hh in enumerate([0.3, 0.55, 0.4, 0.7]):
        f.ax.add_patch(mp.Rectangle((0.7 + i * 0.5, 1.3), 0.3, hh, fc="#C9DDF2", ec="#7FA6D1", lw=0.6, zorder=4))
    w.box(4.7, 1.85, 3.0, 1.35, "", "white")
    f.text(4.7, 2.4, "Top skill gaps for selected job\n(horizontal bars placeholder)", fs=5.8, color="#777777")
    for i, ww in enumerate([1.2, 0.9, 0.5]):
        f.ax.add_patch(mp.Rectangle((3.5, 1.35 + i * 0.15), ww, 0.1, fc="#F3C9CF", ec="#B03A48", lw=0.5, zorder=4))
    w.btn(1.2, 0.72, 1.6, "Export shortlist (PDF)", primary=False); w.btn(3.0, 0.72, 1.6, "Export pipeline (CSV)", primary=False)
    w.btn(5.0, 0.72, 1.6, "Skill-gap report", primary=False)
    w.save("wf_dashboard.png")


if __name__ == "__main__":
    login(); cand_dash(); resume_up(); job_search(); post_job(); shortlist(); tracking(); admin(); dashboard()
