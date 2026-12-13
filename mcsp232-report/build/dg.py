"""Small matplotlib diagramming toolkit used for all report figures.

Coordinates are in inches (y axis points up) so figure size == printed size.
"""
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, Polygon, Rectangle, Circle
from matplotlib import font_manager

for _f in ("Liberation Sans", "Arial", "DejaVu Sans"):
    if any(_f == f.name for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = _f
        break

PAL = {
    "proc": ("#D6E8F5", "#2B6CB0"),
    "ent": ("#E2F0D9", "#4E7D32"),
    "store": ("#FDE5CC", "#C0701A"),
    "ml": ("#E6DCF2", "#6B3FA0"),
    "neutral": ("#F3F5F7", "#5A6B7B"),
    "warn": ("#FFF2CC", "#B7950B"),
    "red": ("#F8D7DA", "#B03A48"),
    "white": ("#FFFFFF", "#333333"),
    "grey": ("#E8E8E8", "#666666"),
    "teal": ("#D8F0EE", "#1F7A74"),
}
LINE = "#444444"


class Node:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h  # centre based

    @property
    def c(self):
        return (self.x, self.y)

    def t(self, dx=0.0):
        return (self.x + dx, self.y + self.h / 2)

    def b(self, dx=0.0):
        return (self.x + dx, self.y - self.h / 2)

    def l(self, dy=0.0):
        return (self.x - self.w / 2, self.y + dy)

    def r(self, dy=0.0):
        return (self.x + self.w / 2, self.y + dy)


class Fig:
    def __init__(self, w, h, dpi=220):
        self.W, self.H = w, h
        self.fig = plt.figure(figsize=(w, h), dpi=dpi)
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, w)
        self.ax.set_ylim(0, h)
        self.ax.axis("off")
        self.dpi = dpi

    # ---------- shapes (centre x, y) ----------
    def rect(self, x, y, w, h, text="", style="proc", fs=7.5, bold=False, rounded=0.06,
             ls="-", lw=1.0, tc="#111111", z=3, ha="center", va="center", italic=False):
        fc, ec = PAL[style]
        p = FancyBboxPatch((x - w / 2 + rounded, y - h / 2 + rounded), w - 2 * rounded, h - 2 * rounded,
                           boxstyle=f"round,pad={rounded},rounding_size={rounded}", fc=fc, ec=ec,
                           lw=lw, ls=ls, zorder=z)
        self.ax.add_patch(p)
        if text:
            tx = x if ha == "center" else (x - w / 2 + 0.08)
            self.ax.text(tx, y, text, ha=ha, va=va, fontsize=fs, color=tc, zorder=z + 1,
                         fontweight="bold" if bold else "normal",
                         fontstyle="italic" if italic else "normal", linespacing=1.15)
        return Node(x, y, w, h)

    def ell(self, x, y, w, h, text="", style="proc", fs=7.5, bold=False, lw=1.1, z=3, ls="-"):
        fc, ec = PAL[style]
        self.ax.add_patch(Ellipse((x, y), w, h, fc=fc, ec=ec, lw=lw, zorder=z, ls=ls))
        if text:
            self.ax.text(x, y, text, ha="center", va="center", fontsize=fs, zorder=z + 1,
                         fontweight="bold" if bold else "normal", linespacing=1.15)
        return Node(x, y, w, h)

    def diamond(self, x, y, w, h, text="", style="warn", fs=7, z=3, lw=1.0):
        fc, ec = PAL[style]
        self.ax.add_patch(Polygon([(x - w / 2, y), (x, y + h / 2), (x + w / 2, y), (x, y - h / 2)],
                                  closed=True, fc=fc, ec=ec, lw=lw, zorder=z))
        if text:
            self.ax.text(x, y, text, ha="center", va="center", fontsize=fs, zorder=z + 1, linespacing=1.1)
        return Node(x, y, w, h)

    def store(self, x, y, w, h, ident, text, fs=7.2):
        """DFD data store: open-ended rectangle with identifier cell."""
        fc, ec = PAL["store"]
        self.ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, fc=fc, ec="none", zorder=3))
        self.ax.plot([x - w / 2, x + w / 2], [y + h / 2, y + h / 2], color=ec, lw=1.2, zorder=4)
        self.ax.plot([x - w / 2, x + w / 2], [y - h / 2, y - h / 2], color=ec, lw=1.2, zorder=4)
        self.ax.plot([x - w / 2, x - w / 2], [y - h / 2, y + h / 2], color=ec, lw=1.2, zorder=4)
        idw = 0.34
        self.ax.plot([x - w / 2 + idw, x - w / 2 + idw], [y - h / 2, y + h / 2], color=ec, lw=1.0, zorder=4)
        self.ax.text(x - w / 2 + idw / 2, y, ident, ha="center", va="center", fontsize=fs, fontweight="bold", zorder=5)
        self.ax.text(x - w / 2 + idw + (w - idw) / 2, y, text, ha="center", va="center", fontsize=fs, zorder=5, linespacing=1.1)
        return Node(x, y, w, h)

    def group(self, x, y, w, h, title="", style="neutral", fs=8, ls="-", z=1, title_pos="top", bold=True):
        fc, ec = PAL[style]
        self.ax.add_patch(FancyBboxPatch((x - w / 2 + 0.08, y - h / 2 + 0.08), w - 0.16, h - 0.16,
                                         boxstyle="round,pad=0.08,rounding_size=0.1", fc=fc, ec=ec, lw=1.0,
                                         ls=ls, alpha=0.55, zorder=z))
        if title:
            ty = y + h / 2 - 0.13 if title_pos == "top" else y - h / 2 + 0.13
            self.ax.text(x, ty, title, ha="center", va="center", fontsize=fs,
                         fontweight="bold" if bold else "normal", color=ec, zorder=z + 1)
        return Node(x, y, w, h)

    def text(self, x, y, s, fs=7.5, ha="center", va="center", bold=False, italic=False, color="#111111",
             z=6, bg=None, rot=0, ls=1.15):
        kw = {}
        if bg:
            kw["bbox"] = dict(fc=bg, ec="none", pad=0.6)
        return self.ax.text(x, y, s, ha=ha, va=va, fontsize=fs, fontweight="bold" if bold else "normal",
                            fontstyle="italic" if italic else "normal", color=color, zorder=z,
                            rotation=rot, linespacing=ls, **kw)

    def line(self, pts, color=LINE, lw=0.9, ls="-", z=2):
        xs, ys = zip(*pts)
        self.ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=z, solid_capstyle="butt")

    def arrow(self, pts, label=None, lpos=0.5, loff=(0, 0), fs=6.3, color=LINE, lw=0.9, ls="-",
              head="-|>", both=False, z=2, lbg="white", lha="center", lrot=0, ms=7, hollow=False):
        """Polyline arrow. pts = [(x,y),...]. Label placed at fraction lpos of total length."""
        if len(pts) < 2:
            return
        if len(pts) > 2:
            self.line(pts[:-1], color=color, lw=lw, ls=ls, z=z)
        self.ax.annotate("", xy=pts[-1], xytext=pts[-2], zorder=z + 1,
                         arrowprops=dict(arrowstyle=head, color=color, lw=lw, ls=ls, shrinkA=0, shrinkB=0,
                                         mutation_scale=ms, **({"fc": "white"} if hollow else {})))
        if both:
            self.ax.annotate("", xy=pts[0], xytext=pts[1], zorder=z + 1,
                             arrowprops=dict(arrowstyle=head, color=color, lw=lw, shrinkA=0, shrinkB=0,
                                             mutation_scale=ms))
        if label:
            lx, ly = self._along(pts, lpos)
            self.ax.text(lx + loff[0], ly + loff[1], label, ha=lha, va="center", fontsize=fs, zorder=z + 3,
                         linespacing=1.1, rotation=lrot,
                         bbox=dict(fc=lbg, ec="none", pad=0.5) if lbg else None)

    @staticmethod
    def _along(pts, frac):
        segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
        lens = [math.dist(a, b) for a, b in segs]
        tot = sum(lens)
        target = tot * frac
        acc = 0
        for (a, b), L in zip(segs, lens):
            if acc + L >= target or (a, b) == segs[-1]:
                t = (target - acc) / L if L else 0
                return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            acc += L
        return pts[-1]

    def title(self, s, fs=9):
        self.ax.text(self.W / 2, self.H - 0.14, s, ha="center", va="center", fontsize=fs, fontweight="bold",
                     color="#1F3864")

    def save(self, path):
        self.fig.savefig(path, dpi=self.dpi, facecolor="white")
        plt.close(self.fig)
