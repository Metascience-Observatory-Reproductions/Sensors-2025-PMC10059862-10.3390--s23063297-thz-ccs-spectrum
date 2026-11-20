"""Overlay the generated values on Figure 4 (page 6) of the article PDF.

Writes overlays/figure_4_overlay.png (left: the figure as published; right: the same figure with
markers) and overlays/figure_4_zoom_ccs_block.png (close-up of the reproduced block).

  red ring    a published point that replay.py reproduces (rows of compare.csv)
  black +     the generated value, at the point's own x position and the generated value's y position
  grey ring   any other point of Figure 4 that extract_figure.py read out of the PDF

Figure 4 is the form XObject Im9 on page 6, placed with  cm 1 0 0 1 166.394 602.667  and a scale of
0.69597, so figure coordinate (fx, fy) sits at page (166.394 + s*fx, 602.667 + s*fy) in PDF points
(y up). The CSVs written by extract_figure.py hold the figure coordinates of every marker.
compare.csv holds the figure y coordinate of each generated value (replay.py).
Needs PyMuPDF, NumPy and matplotlib, and the article PDF in sources/. Run replay.py first
(it writes compare.csv).
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s23063297.pdf"
OUT = HERE / "overlays"
CCS = HERE / "Sensors-2025-PMC10059862-10.3390--s23063297-thz-ccs-spectrum.csv"
TDS = HERE / "sensors_fig4_tds_all.csv"
LEFT_RED = HERE / "sensors_fig4_left_ccs_trace.csv"
LEFT_BLACK = HERE / "screen" / "left_m0_black_trace.csv"
PAGE = 5                                       # page 6 of the PDF (0-based index)
TX, TY, SC = 166.394, 602.667, 0.69597         # placement of the figure form on the page
ZOOM = 6                                       # pixels per PDF point
LABEL = "draws 0-29\n0.1029 + 2.516 z"
GENERATOR = "NumPy default_rng(42).normal()"
RED = "#d62728"


def read(path, xk="fig_x", yk="fig_y"):
    return [(int(r["point"]), float(r[xk]), float(r[yk])) for r in csv.DictReader(open(path))]


def render(page, clip, zoom):
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def main():
    OUT.mkdir(exist_ok=True)
    doc = fitz.open(PDF)
    page = doc[PAGE]
    H = page.rect.height

    def to_page(fx, fy):                       # figure coordinates -> page coordinates (y down)
        return TX + SC * np.asarray(fx), H - (TY + SC * np.asarray(fy))

    # reproduced points: rows of compare.csv, located through the CCS points CSV
    ccs = {i: (x, y) for i, x, y in read(CCS)}
    rep = []                                   # (point, page x, page y, page y of generated value, diff)
    for r in csv.DictReader(open(HERE / "compare.csv")):
        i = int(r["point"])
        fx, fy = ccs[i]
        assert abs(fy - float(r["fig_y_published"])) < 1e-6, i      # same marker as the published value
        px, py = to_page(fx, fy)
        _, gy = to_page(fx, float(r["fig_y_generated"]))
        rep.append((i, float(px), float(py), float(gy), float(r["spectral_amplitude_dB_diff"])))
    rep_idx = {r[0] for r in rep}

    # every other extracted point of the figure
    others = []
    for path in (LEFT_BLACK, LEFT_RED, TDS):
        others += [(x, y) for _, x, y in read(path)]
    others += [(x, y) for i, (x, y) in ccs.items() if i not in rep_idx]
    ox, oy = to_page([p[0] for p in others], [p[1] for p in others])
    n_all = len(others) + len(rep)
    n_rep = len(rep)
    rx = np.array([r[1] for r in rep]); ry = np.array([r[2] for r in rep]); gy = np.array([r[3] for r in rep])
    max_diff_db = max(abs(r[4]) for r in rep)

    clip = fitz.Rect(164, 84, 561, 240)        # the whole figure: both panels, axes, tick labels, legend
    img = render(page, clip, ZOOM)
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]

    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec=RED, label="published point, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.5", ms=4, label="published point, not reproduced"),
    ]

    # ---- main figure
    fig, axes = plt.subplots(1, 2, figsize=(20, 20 * clip.height / clip.width / 2 + 1.4), dpi=110)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1); ax.set_ylim(clip.y1, clip.y0); ax.axis("off")
    axes[0].set_title("Figure 4 as published", fontsize=12)
    axes[1].set_title(f"Figure 4: {n_rep} of {n_all} points reproduced by {GENERATOR}", fontsize=12)
    ax = axes[1]
    ax.scatter(ox, oy, s=7, facecolors="none", edgecolors="0.5", linewidths=0.3, alpha=0.8)
    ax.scatter(rx, ry, s=36, facecolors="none", edgecolors=RED, linewidths=1.0)
    ax.scatter(rx, gy, s=22, marker="+", color="black", linewidths=0.8)
    ax.annotate(LABEL, (rx.mean(), ry.min() - 3), xytext=(rx.max() + 22, ry.min() - 45), ha="center", va="bottom",
                fontsize=9, color=RED, bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=RED, lw=0.6),
                arrowprops=dict(arrowstyle="-", color=RED, lw=0.7))
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=10, frameon=False)
    fig.text(0.5, 0.075, f"max |published - generated| in this figure: {max_diff_db:.1e} dB",
             ha="center", fontsize=9.5, color="0.3")
    fig.subplots_adjust(left=0.005, right=0.995, top=0.93, bottom=0.14, wspace=0.02)
    fig.savefig(OUT / "figure_4_overlay.png")
    plt.close(fig)

    # ---- close-up of the reproduced block
    pad = 5
    zc = fitz.Rect(rx.min() - pad, min(ry.min(), gy.min()) - pad, rx.max() + pad, max(ry.max(), gy.max()) + pad)
    zimg = render(page, zc, 30)
    fz, axz = plt.subplots(figsize=(8, 8 * zc.height / zc.width + 0.9), dpi=130)
    axz.imshow(zimg, extent=[zc.x0, zc.x1, zc.y1, zc.y0], interpolation="lanczos")
    inside = (ox > zc.x0) & (ox < zc.x1) & (oy > zc.y0) & (oy < zc.y1)
    axz.scatter(ox[inside], oy[inside], s=500, facecolors="none", edgecolors="0.6", linewidths=1.5)
    axz.scatter(rx, ry, s=700, facecolors="none", edgecolors=RED, linewidths=1.8)
    axz.scatter(rx, gy, s=160, marker="+", color="black", linewidths=1.2)
    axz.set_xlim(zc.x0, zc.x1); axz.set_ylim(zc.y1, zc.y0); axz.axis("off")
    axz.set_title(f"Figure 4, right panel, red CCS spectrum, points {rep[0][0]}-{rep[-1][0]} (close-up)\n"
                  f"red ring = published point, black + = generated value ({LABEL.replace(chr(10), ': ')})",
                  fontsize=9)
    fz.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False)
    fz.subplots_adjust(left=0.01, right=0.99, top=0.9, bottom=0.07)
    fz.savefig(OUT / "figure_4_zoom_ccs_block.png")
    plt.close(fz)
    print(f"{n_rep} of {n_all} points reproduced; max |diff| {max_diff_db:.1e} dB")
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
