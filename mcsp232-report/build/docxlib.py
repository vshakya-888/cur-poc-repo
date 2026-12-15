"""Thin helper layer over python-docx used to assemble the MCSP-232 report."""
import re, copy, os
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml, OxmlElement

FONT = "Times New Roman"
MONO = "Courier New"
NAVY = RGBColor(0x1F, 0x38, 0x64)
TAGS = {
    "ok": ("1E6B2E", "E3F2E5"),
    "pend": ("9C5700", "FFF0D1"),
    "test": ("9C1C1C", "FBE3E3"),
    "ph": ("7F6000", "FFF2CC"),
    "info": ("1F3864", "DCE9F7"),
}



PPR_AFTER_PBDR = ["shd", "tabs", "suppressAutoHyphens", "kinsoku", "wordWrap", "overflowPunct", "topLinePunct",
                  "autoSpaceDE", "autoSpaceDN", "bidi", "adjustRightInd", "snapToGrid", "spacing", "ind",
                  "contextualSpacing", "mirrorIndents", "suppressOverlap", "jc", "textDirection", "textAlignment",
                  "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr", "sectPr", "pPrChange"]
TBLPR_ORDER = ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize", "tblW",
               "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook",
               "tblCaption", "tblDescription"]
SECTPR_ORDER = ["headerReference", "footerReference", "footnotePr", "endnotePr", "type", "pgSz", "pgMar", "paperSrc",
                "pgBorders", "lnNumType", "pgNumType", "cols", "formProt", "vAlign", "noEndnote", "titlePg",
                "textDirection", "bidi", "rtlGutter", "docGrid", "printerSettings"]


def insert_ordered(parent, child, order):
    """Insert child into parent respecting the schema sequence given by `order` (local names)."""
    name = child.tag.split("}")[1]
    for old in parent.findall(child.tag):
        parent.remove(old)
    idx = order.index(name)
    later = set(order[idx + 1:])
    for i, el in enumerate(list(parent)):
        if el.tag.split("}")[1] in later:
            parent.insert(i, child)
            return child
    parent.append(child)
    return child


def _set_font(run_or_style, name=FONT, size=None, bold=None, italic=None, color=None):
    f = run_or_style.font
    f.name = name
    rpr = run_or_style.element.get_or_add_rPr() if hasattr(run_or_style.element, "get_or_add_rPr") else run_or_style.element.rPr
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts"); rpr.insert(0, rfonts)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(a), name)
    if size:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    if color is not None:
        f.color.rgb = color


def shade(cell_or_par_pr, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), fill)
    if cell_or_par_pr.tag.endswith("}pPr"):
        later = set(PPR_AFTER_PBDR[1:])
        for i, el in enumerate(list(cell_or_par_pr)):
            if el.tag.split("}")[1] in later:
                cell_or_par_pr.insert(i, shd); return
    cell_or_par_pr.append(shd)


def para_border(p, side="bottom", sz=6, color="1F3864", space=1):
    pPr = p._p.get_or_add_pPr()
    pb = pPr.find(qn("w:pBdr"))
    if pb is None:
        pb = OxmlElement("w:pBdr")
        for i, el in enumerate(list(pPr)):
            if el.tag.split("}")[1] in PPR_AFTER_PBDR:
                pPr.insert(i, pb); break
        else:
            pPr.append(pb)
    el = OxmlElement(f"w:{side}")
    el.set(qn("w:val"), "single"); el.set(qn("w:sz"), str(sz)); el.set(qn("w:space"), str(space)); el.set(qn("w:color"), color)
    pb.append(el)


def add_field(par, instr, cached="1", size=None, bold=None):
    def mk(t):
        r = par.add_run()
        if size: r.font.size = Pt(size)
        if bold is not None: r.font.bold = bold
        fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), t); r._r.append(fc)
        return r
    mk("begin")
    r = par.add_run(); it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {instr} "; r._r.append(it)
    mk("separate")
    r2 = par.add_run(cached)
    if size: r2.font.size = Pt(size)
    if bold is not None: r2.font.bold = bold
    mk("end")


class Doc:
    TEXT_W_CM = 16.0

    def __init__(self, title, refs=None, toc_pages=None):
        self.d = Document()
        self.title = title
        self.refs = refs or {}
        self.new_refs = {}
        self.toc_pages = toc_pages or {}
        self.headings = []        # (level, numbered_text)
        self.figs = []            # (label, caption)
        self.tabs = []
        self.chap = 0
        self.chap_label = ""
        self.cites = []
        self.fig_files = []
        self.sec_no = [0, 0, 0]
        self.fig_n = 0
        self.tab_n = 0
        self.eq_n = 0
        self._styles()
        self._first_section()

    # ---------------------------------------------------------------- setup
    def _styles(self):
        st = self.d.styles
        n = st["Normal"]
        _set_font(n, FONT, 12)
        n.paragraph_format.space_after = Pt(6)
        n.paragraph_format.space_before = Pt(0)
        n.paragraph_format.line_spacing = 1.0
        n.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        for name, size, before, after, ital in (("Heading 1", 17, 0, 12, False), ("Heading 2", 13.5, 14, 6, False), ("Heading 3", 12, 10, 4, True)):
            h = st[name]
            _set_font(h, FONT, size, True, ital, NAVY)
            h.paragraph_format.space_before = Pt(before)
            h.paragraph_format.space_after = Pt(after)
            h.paragraph_format.keep_with_next = True
            h.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        st["Heading 1"].paragraph_format.page_break_before = True
        for name, size, bold, align, after in (("Caption", 10, True, WD_ALIGN_PARAGRAPH.CENTER, 8),):
            c = st[name]
            _set_font(c, FONT, size, bold, False, RGBColor(0, 0, 0))
            c.paragraph_format.alignment = align
            c.paragraph_format.space_after = Pt(after)
            c.paragraph_format.space_before = Pt(2)
        for nm in ("Figure Caption", "Table Caption"):
            s = st.add_style(nm, WD_STYLE_TYPE.PARAGRAPH)
            s.base_style = st["Caption"]
            _set_font(s, FONT, 10, True, False, RGBColor(0, 0, 0))
            s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
            s.paragraph_format.space_after = Pt(8)
        st["Table Caption"].paragraph_format.keep_with_next = True
        st["Table Caption"].paragraph_format.space_before = Pt(6)
        st["Table Caption"].paragraph_format.space_after = Pt(3)
        st["Figure Caption"].paragraph_format.space_before = Pt(3)
        for lvl, ind in ((1, 0), (2, 0.5), (3, 1.0)):
            s = st.add_style(f"toc {lvl}", WD_STYLE_TYPE.PARAGRAPH)
            s.base_style = st["Normal"]
            _set_font(s, FONT, 11.5 if lvl == 1 else 11, lvl == 1, False)
            s.paragraph_format.left_indent = Cm(ind)
            s.paragraph_format.space_after = Pt(2 if lvl > 1 else 3)
            s.paragraph_format.space_before = Pt(4 if lvl == 1 else 0)
            s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
            s.paragraph_format.tab_stops.add_tab_stop(Cm(self.TEXT_W_CM), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        s = st.add_style("Code Block", WD_STYLE_TYPE.PARAGRAPH)
        s.base_style = st["Normal"]
        _set_font(s, MONO, 8.2)
        s.paragraph_format.space_after = Pt(0)
        s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        s = st.add_style("Table Text", WD_STYLE_TYPE.PARAGRAPH)
        s.base_style = st["Normal"]
        _set_font(s, FONT, 9.5)
        s.paragraph_format.space_after = Pt(1)
        s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        for nm, sz in (("Syn H1", 15), ("Syn H2", 13), ("Syn H3", 11.5)):
            s = st.add_style(nm, WD_STYLE_TYPE.PARAGRAPH)
            s.base_style = st["Normal"]
            _set_font(s, FONT, sz, True, False, NAVY)
            s.paragraph_format.space_before = Pt(8)
            s.paragraph_format.space_after = Pt(4)
            s.paragraph_format.keep_with_next = True
            s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        s = st.add_style("Front Title", WD_STYLE_TYPE.PARAGRAPH)
        s.base_style = st["Normal"]
        _set_font(s, FONT, 15, True, False, NAVY)
        s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        s.paragraph_format.space_after = Pt(10)
        # bullets: tweak List Bullet
        lb = st["List Bullet"]
        _set_font(lb, FONT, 12)
        lb.paragraph_format.space_after = Pt(3)
        lb.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    def _first_section(self):
        s = self.d.sections[0]
        self._geom(s, False)

    def _geom(self, s, landscape):
        if landscape:
            s.orientation = WD_ORIENT.LANDSCAPE
            s.page_width, s.page_height = Cm(29.7), Cm(21.0)
            s.left_margin, s.right_margin = Cm(2.2), Cm(2.0)
            s.top_margin, s.bottom_margin = Cm(2.2), Cm(2.0)
        else:
            s.orientation = WD_ORIENT.PORTRAIT
            s.page_width, s.page_height = Cm(21.0), Cm(29.7)
            s.left_margin, s.right_margin = Cm(3.0), Cm(2.0)
            s.top_margin, s.bottom_margin = Cm(2.5), Cm(2.3)
        s.header_distance = Cm(1.1)
        s.footer_distance = Cm(1.0)

    def _pgnum(self, section, fmt=None, start=None):
        sp = section._sectPr
        for el in sp.findall(qn("w:pgNumType")):
            sp.remove(el)
        if fmt or start:
            el = OxmlElement("w:pgNumType")
            if fmt: el.set(qn("w:fmt"), fmt)
            if start: el.set(qn("w:start"), str(start))
            insert_ordered(sp, el, SECTPR_ORDER)

    def new_section(self, landscape=False, fmt=None, start=None, unlink=False, footer_prefix=None, header=True, footer=True):
        sec = self.d.add_section(WD_SECTION.NEW_PAGE)
        self._geom(sec, landscape)
        self._pgnum(sec, fmt, start)
        for pbx in sec._sectPr.findall(qn("w:pgBorders")):
            sec._sectPr.remove(pbx)
        if unlink:
            sec.header.is_linked_to_previous = False
            sec.footer.is_linked_to_previous = False
            self._fill_header(sec, header)
            self._fill_footer(sec, footer, footer_prefix)
        # shrink the section-break paragraph to avoid stray blank pages
        prev = self.d.paragraphs[-1]
        prev.paragraph_format.space_after = Pt(0)
        prev.paragraph_format.line_spacing = Pt(1)
        for r in prev.runs:
            r.font.size = Pt(1)
        return sec

    def _fill_header(self, sec, show):
        h = sec.header
        for p in list(h.paragraphs)[1:]:
            p._p.getparent().remove(p._p)
        p = h.paragraphs[0]
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        if not show:
            return
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(self.title)
        _set_font(r, FONT, 9.5, True, False, NAVY)
        p2 = h.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p2.add_run("MCSP-232 Project Report  |  MCA_NEW  |  Indira Gandhi National Open University")
        _set_font(r, FONT, 8.5, False, True, RGBColor(0x55, 0x55, 0x55))
        para_border(p2, "bottom", 6, "1F3864", 2)

    def _fill_footer(self, sec, show, prefix):
        f = sec.footer
        p = f.paragraphs[0]
        for r in list(p.runs):
            r._r.getparent().remove(r._r)
        if not show:
            return
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para_border(p, "top", 6, "1F3864", 3)
        r = p.add_run("Page " + (prefix or ""))
        _set_font(r, FONT, 10, True)
        add_field(p, "PAGE", "1", size=10, bold=True)

    # ---------------------------------------------------------- inline text
    TOKEN = re.compile(r"(\*\*.+?\*\*|~~.+?~~|`[^`]+`|_\{.+?\}|\^\{.+?\}|\{\{\w+:.+?\}\}|\[\[.+?\]\])")

    def _cite(self, m):
        out = []
        for k in m.group(1).split(","):
            k = k.strip()
            if k not in self.cites:
                self.cites.append(k)
            out.append(str(self.cites.index(k) + 1))
        return "[" + ", ".join(out) + "]"

    def _resolve(self, text):
        text = re.sub(r"\{cite:([\w,\s]+)\}", self._cite, text)
        def rep(m):
            kind, key = m.group(1), m.group(2)
            v = self.refs.get(f"{kind}:{key}")
            return v if v else "??"
        return re.sub(r"\{(fig|tab):(\w+)\}", rep, text)

    def runs(self, par, text, size=None, bold=None, italic=None, color=None, font=FONT):
        text = self._resolve(text)
        for tok in self.TOKEN.split(text):
            if not tok:
                continue
            r = None
            if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
                self.runs(par, tok[2:-2], size=size, bold=True, italic=italic, color=color, font=font)
                continue
            elif tok.startswith("~~") and tok.endswith("~~") and len(tok) > 4:
                self.runs(par, tok[2:-2], size=size, bold=bold, italic=True, color=color, font=font)
                continue
            elif tok.startswith("`") and tok.endswith("`"):
                r = par.add_run(tok[1:-1]); _set_font(r, MONO, (size or 12) - 1.8)
                rpr = r._r.get_or_add_rPr(); shade(rpr, "F2F2F2")
                if size is None: pass
                if bold: r.bold = True
                if italic: r.italic = True
                continue
            elif tok.startswith("_{"):
                r = par.add_run(tok[2:-1]); r.font.subscript = True
            elif tok.startswith("^{"):
                r = par.add_run(tok[2:-1]); r.font.superscript = True
            elif tok.startswith("{{"):
                kind, body = tok[2:-2].split(":", 1)
                fg, bg = TAGS.get(kind, TAGS["info"])
                r = par.add_run(" " + body + " ")
                r.bold = True; r.font.color.rgb = RGBColor.from_string(fg)
                rpr = r._r.get_or_add_rPr(); shade(rpr, bg)
                r.font.size = Pt((size or 12) - 1.5)
                _set_font(r, FONT, (size or 12) - 1.5, True, None, RGBColor.from_string(fg))
                continue
            elif tok.startswith("[[") and tok.endswith("]]"):
                r = par.add_run("[" + tok[2:-2] + "]")
                r.bold = True
                hl = OxmlElement("w:highlight"); hl.set(qn("w:val"), "yellow"); r._r.get_or_add_rPr().append(hl)
            else:
                r = par.add_run(tok)
            if size: r.font.size = Pt(size)
            if bold: r.bold = True
            if italic: r.italic = True
            if color is not None: r.font.color.rgb = color
            if font != FONT: _set_font(r, font)
        return par

    # ------------------------------------------------------------ elements
    def p(self, text, align=None, size=None, bold=None, italic=None, space_after=None, indent=None, keep_next=False, style=None, color=None, first_indent=None):
        par = self.d.add_paragraph(style=style)
        self.runs(par, text, size=size, bold=bold, italic=italic, color=color)
        if align == "center": par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif align == "left": par.alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif align == "right": par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        if space_after is not None: par.paragraph_format.space_after = Pt(space_after)
        if indent: par.paragraph_format.left_indent = Cm(indent)
        if first_indent: par.paragraph_format.first_line_indent = Cm(first_indent)
        if keep_next: par.paragraph_format.keep_with_next = True
        return par

    def bl(self, items, size=None, style="List Bullet"):
        for it in items:
            par = self.d.add_paragraph(style=style)
            self.runs(par, it, size=size)

    def nl(self, items, size=None, start=1, fmt="({})"):
        """Manually numbered list with hanging indent."""
        for i, it in enumerate(items, start):
            par = self.d.add_paragraph()
            par.paragraph_format.left_indent = Cm(1.0)
            par.paragraph_format.first_line_indent = Cm(-0.8)
            par.paragraph_format.space_after = Pt(3)
            self.runs(par, f"{fmt.format(i)}\t" + it, size=size)
            par.paragraph_format.tab_stops.add_tab_stop(Cm(1.0))

    def pagebreak(self):
        self.d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def spacer(self, pts=6):
        par = self.d.add_paragraph(); par.paragraph_format.space_after = Pt(pts); par.paragraph_format.line_spacing = Pt(2)

    # headings -------------------------------------------------------------
    def chapter(self, title, label=None, numbered=True):
        """Level-1 heading. label None => next chapter number; label str => appendix letter etc."""
        if numbered:
            if label is None:
                self.chap += 1
                self.chap_label = str(self.chap)
            else:
                self.chap_label = label
            self.sec_no = [0, 0, 0]
            self.fig_n = 0; self.tab_n = 0; self.eq_n = 0
            text = f"{self.chap_label}  {title}" if label is None else f"Appendix {label}  {title}"
        else:
            text = title
            self.chap_label = ""
        h = self.d.add_heading(text, level=1)
        para_border(h, "bottom", 8, "1F3864", 3)
        self.headings.append((1, text))
        return h

    def front(self, title):
        return self.chapter(title, numbered=False)

    def h2(self, title):
        self.sec_no[1] += 1; self.sec_no[2] = 0
        text = f"{self.chap_label}.{self.sec_no[1]}  {title}" if self.chap_label else title
        h = self.d.add_heading(text, level=2); self.headings.append((2, text)); return h

    def h3(self, title):
        self.sec_no[2] += 1
        text = f"{self.chap_label}.{self.sec_no[1]}.{self.sec_no[2]}  {title}" if self.chap_label else title
        h = self.d.add_heading(text, level=3); self.headings.append((3, text)); return h

    def h4(self, title):
        par = self.d.add_paragraph()
        self.runs(par, title, bold=True, italic=True)
        par.paragraph_format.keep_with_next = True
        par.paragraph_format.space_before = Pt(6)
        par.paragraph_format.space_after = Pt(3)
        par.alignment = WD_ALIGN_PARAGRAPH.LEFT
        return par

    # captions ---------------------------------------------------------------
    def _caption(self, kind, key, text):
        if kind == "Figure":
            self.fig_n += 1; n = f"{self.chap_label}.{self.fig_n}"
        else:
            self.tab_n += 1; n = f"{self.chap_label}.{self.tab_n}"
        label = f"{kind} {n}"
        self.new_refs[f"{'fig' if kind == 'Figure' else 'tab'}:{key}"] = label
        par = self.d.add_paragraph(style=f"{kind} Caption")
        self.runs(par, f"{label}: {text}")
        (self.figs if kind == "Figure" else self.tabs).append((label, f"{label}: {self._resolve(text)}"))
        return par

    def fig(self, path, key, caption, width_cm=15.5, keep=True):
        par = self.d.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.space_after = Pt(2)
        par.paragraph_format.keep_with_next = True
        par.add_run().add_picture(path, width=Cm(width_cm))
        self._caption("Figure", key, caption)
        self.fig_files.append((self.figs[-1][1], path))

    def tbl(self, headers, rows, widths, key, caption, size=9.5, align=None, header_fill="D9E2F3", zebra=True, first_col_bold=False, keep_caption=True, bold_rows=()):
        if key:
            self._caption_t(key, caption)
        t = self.d.add_table(rows=1, cols=len(headers))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        tblPr = t._tbl.tblPr
        lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); insert_ordered(tblPr, lay, TBLPR_ORDER)
        hdr = t.rows[0]
        trPr = hdr._tr.get_or_add_trPr()
        th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
        for i, h in enumerate(headers):
            c = hdr.cells[i]
            self._cell(c, h, size, True, header_fill, widths[i], (align[i] if align else "left"))
        for ri, row in enumerate(rows):
            r = t.add_row()
            trPr = r._tr.get_or_add_trPr()
            cs = OxmlElement("w:cantSplit"); cs.set(qn("w:val"), "true"); trPr.append(cs)
            for i, v in enumerate(row):
                fill = "F5F8FC" if (zebra and ri % 2 == 1) else None
                self._cell(r.cells[i], str(v), size, (first_col_bold and i == 0) or (ri in bold_rows), fill, widths[i], (align[i] if align else "left"))
        self._grid(t, widths)
        self.spacer(6)
        return t

    def _grid(self, t, widths):
        tbl = t._tbl
        grid = tbl.tblGrid
        cols = grid.findall(qn("w:gridCol"))
        for gc, w in zip(cols, widths):
            gc.set(qn("w:w"), str(int(Cm(w).twips)))
        tblPr = tbl.tblPr
        tw = OxmlElement("w:tblW"); tw.set(qn("w:w"), str(int(Cm(sum(widths)).twips))); tw.set(qn("w:type"), "dxa")
        insert_ordered(tblPr, tw, TBLPR_ORDER)

    def _caption_t(self, key, text):
        self._caption("Table", key, text)

    def _cell(self, cell, text, size, bold, fill, width_cm, align):
        cell.width = Cm(width_cm)
        tcPr = cell._tc.get_or_add_tcPr()
        if fill:
            shade(tcPr, fill)
        mar = OxmlElement("w:tcMar")
        for side, v in (("top", 30), ("bottom", 30), ("left", 70), ("right", 70)):
            e = OxmlElement(f"w:{side}"); e.set(qn("w:w"), str(v)); e.set(qn("w:type"), "dxa"); mar.append(e)
        tcPr.append(mar)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
        lines = text.split("\n")
        for i, line in enumerate(lines):
            par = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
            par.style = self.d.styles["Table Text"]
            self.runs(par, line, size=size, bold=bold)
            par.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT, "center": WD_ALIGN_PARAGRAPH.CENTER, "right": WD_ALIGN_PARAGRAPH.RIGHT}[align]

    def kv(self, rows, widths=(5.0, 11.0), size=10.5, fill="EEF3FA"):
        t = self.d.add_table(rows=0, cols=2)
        t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); insert_ordered(t._tbl.tblPr, lay, TBLPR_ORDER)
        for k, v in rows:
            r = t.add_row()
            self._cell(r.cells[0], k, size, True, fill, widths[0], "left")
            self._cell(r.cells[1], v, size, False, None, widths[1], "left")
        self._grid(t, widths)
        self.spacer(6)
        return t

    def callout(self, kind, title, text, size=10.5):
        fg, bg = TAGS[kind]
        t = self.d.add_table(rows=1, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        tblPr = t._tbl.tblPr
        b = parse_xml(f'<w:tblBorders {nsdecls("w")}>' + "".join(f'<w:{s} w:val="single" w:sz="8" w:space="0" w:color="{fg}"/>' for s in ("top", "left", "bottom", "right")) + "</w:tblBorders>")
        insert_ordered(tblPr, b, TBLPR_ORDER)
        c = t.rows[0].cells[0]
        c.width = Cm(self.TEXT_W_CM)
        self._grid(t, [self.TEXT_W_CM])
        shade(c._tc.get_or_add_tcPr(), bg)
        par = c.paragraphs[0]
        par.style = self.d.styles["Table Text"]
        self.runs(par, f"**{title}**  " + text.split("\n")[0], size=size, color=RGBColor.from_string(fg) if False else None)
        for line in text.split("\n")[1:]:
            q = c.add_paragraph(style="Table Text"); self.runs(q, line, size=size)
        self.spacer(6)

    def status(self, design, impl, test, extra=None):
        t = self.d.add_table(rows=2, cols=3)
        t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        heads = ["Design / documentation", "Implementation (code)", "Testing / verification"]
        vals = [design, impl, test]
        fills = [TAGS["ok"], TAGS["pend"], TAGS["test"]]
        for i in range(3):
            self._cell(t.rows[0].cells[i], heads[i], 9, True, "E7EAF0", 5.33, "center")
            self._cell(t.rows[1].cells[i], vals[i], 9, True, fills[i][1], 5.33, "center")
        self._grid(t, [5.33, 5.33, 5.34])
        self.spacer(4)

    def code(self, text, size=None):
        lines = text.strip("\n").split("\n")
        for i, line in enumerate(lines):
            par = self.d.add_paragraph(style="Code Block")
            pPr = par._p.get_or_add_pPr()
            shade(pPr, "F4F4F4")
            par.paragraph_format.left_indent = Cm(0.2)
            par.paragraph_format.keep_together = True
            if i < len(lines) - 1:
                par.paragraph_format.keep_with_next = False
            r = par.add_run(line if line else " ")
            _set_font(r, MONO, size or 8.2)
        self.spacer(6)

    def eq(self, text, label=None):
        self.eq_n += 1
        par = self.d.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.tab_stops.add_tab_stop(Cm(self.TEXT_W_CM), WD_TAB_ALIGNMENT.RIGHT)
        par.paragraph_format.space_before = Pt(4)
        par.paragraph_format.space_after = Pt(6)
        self.runs(par, text, italic=False)
        if label is not None:
            self.runs(par, f"\t({self.chap_label}.{self.eq_n})")
            par.alignment = WD_ALIGN_PARAGRAPH.LEFT
            par.paragraph_format.left_indent = Cm(1.0)
        return par

    # ---------------------------------------------------------- TOC fields
    def toc_block(self, instr, items, style_of):
        """items: list of (text, page_label); style_of(i) -> style name."""
        if not items:
            items = [("(Table will be generated when the document is built)", "0")]
        for i, (text, page) in enumerate(items):
            par = self.d.add_paragraph(style=style_of(i))
            if i == 0:
                self._fld(par, "begin"); self._instr(par, instr); self._fld(par, "separate")
            par.add_run(text)
            par.add_run("\t")
            par.add_run(str(page))
        endp = self.d.add_paragraph()
        endp.paragraph_format.space_after = Pt(0)
        self._fld(endp, "end")

    def _fld(self, par, t):
        r = par.add_run(); fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), t); r._r.append(fc)

    def _instr(self, par, s):
        r = par.add_run(); it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {s} "; r._r.append(it)

    def save(self, path):
        self.d.save(path)
