"""Standalone diagrams pack: one captioned page per figure (PDF) and a ZIP of the PNG files."""
import json, os, zipfile
from PIL import Image
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "output")
pdfmetrics.registerFont(TTFont("LibSerif", "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"))
pdfmetrics.registerFont(TTFont("LibSerifB", "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"))
TITLE = "Intelligent Resume Screening and Job Recommendation System"
figs = json.load(open(os.path.join(HERE, "figfiles.json")))
pdf_path = os.path.join(OUT, "MCSP232_Diagrams_Pack.pdf")
c = canvas.Canvas(pdf_path, pagesize=A4)
c.setTitle("MCSP-232 - Diagrams pack - " + TITLE)

def wrap(text, font, size, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if pdfmetrics.stringWidth(t, font, size) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines

# cover page
W, H = A4
c.setFont("LibSerifB", 20); 
for i, ln in enumerate(wrap(TITLE.upper(), "LibSerifB", 20, W - 5 * cm)):
    c.drawCentredString(W / 2, H - 7 * cm - i * 24, ln)
c.setFont("LibSerif", 14)
c.drawCentredString(W / 2, H - 10.5 * cm, "MCSP-232  |  MCA_NEW  |  IGNOU")
c.drawCentredString(W / 2, H - 12 * cm, "Diagrams pack: all figures of the project report, one per page")
c.setFont("LibSerif", 11)
c.drawCentredString(W / 2, H - 13.2 * cm, "Design-phase diagrams and wireframes. Wireframes are mock-ups, not screenshots of a working system.")
c.drawCentredString(W / 2, H - 14.2 * cm, f"{len(figs)} figures. The same images are embedded in the report (DOCX / PDF).")
c.showPage()
seen = set()
for caption, path in figs:
    if path in seen:
        continue
    seen.add(path)
    im = Image.open(path)
    w, h = im.size
    land = w / h > 1.15
    size = landscape(A4) if land else A4
    c.setPageSize(size)
    PW, PH = size
    margin = 1.5 * cm
    cap_lines = wrap(caption, "LibSerifB", 11, PW - 2 * margin)
    cap_h = len(cap_lines) * 14 + 10
    avail_w, avail_h = PW - 2 * margin, PH - 2 * margin - cap_h - 20
    scale = min(avail_w / w, avail_h / h)
    dw, dh = w * scale, h * scale
    x, y = (PW - dw) / 2, PH - margin - 14 - dh
    c.setFont("LibSerif", 8.5)
    c.drawString(margin, PH - margin + 2, TITLE + "  -  Diagrams pack")
    c.drawImage(path, x, y, dw, dh)
    c.setFont("LibSerifB", 11)
    for i, ln in enumerate(cap_lines):
        c.drawCentredString(PW / 2, y - 18 - i * 14, ln)
    c.setFont("LibSerif", 8.5)
    c.drawCentredString(PW / 2, margin / 2, f"Page {c.getPageNumber()}")
    c.showPage()
c.save()
zpath = os.path.join(OUT, "MCSP232_Diagrams_PNG.zip")
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    for caption, path in figs:
        label = caption.split(":")[0].replace("Figure ", "Fig_").replace(".", "_")
        z.write(path, f"{label}_{os.path.basename(path)}")
print(pdf_path, zpath, len(seen), "figures")
