import importlib
import c_front

MODULES = ["c_ch1", "c_ch2a", "c_ch2b", "c_ch2c", "c_ch3a", "c_ch3b", "c_ch3c", "c_ch4", "c_ch5", "c_ch6", "c_ch7", "c_ch8", "c_back"]


def build(d):
    importlib.reload(c_front)
    # ---- cover section (no header / footer)
    c_front.cover(d)
    c_front.notice(d)
    # ---- Part A: approved proposal (footer A-n)
    d.new_section(fmt="decimal", start=1, unlink=True, footer_prefix="A-")
    c_front.proforma_pages(d)
    c_front.synopsis(d)
    # ---- Part B: front matter (roman)
    d.new_section(fmt="lowerRoman", start=1, unlink=True)
    c_front.certificate(d)
    c_front.declaration(d)
    c_front.acknowledgement(d)
    c_front.abstract(d)
    c_front.contents(d)
    c_front.abbreviations(d)
    # ---- Part C: body (arabic)
    d.new_section(fmt="decimal", start=1, unlink=True)
    for m in MODULES:
        mod = importlib.import_module(m)
        importlib.reload(mod)
        mod.run(d)
