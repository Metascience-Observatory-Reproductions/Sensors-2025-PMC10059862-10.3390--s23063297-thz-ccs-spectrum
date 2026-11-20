"""Overlay the NumPy-generated points on Figure 4 as rendered from the article PDF.

The figure is form XObject Im9 on page 6, placed with  cm 1 0 0 1 166.394 602.667  then  .69597 scale,
so figure coordinate (fx, fy) sits at page (166.394 + s*fx, 602.667 + s*fy) in PDF points (y up).
Generated points: dB = C + S * np.random.default_rng(42).normal(size=30), frequencies of points 147-176.
Writes figure4_overlay.png. Needs pymupdf, numpy, matplotlib.
"""
import csv
import fitz, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PDF = "sources/10.3390--s23063297.pdf"
TX, TY, SC = 166.394, 602.667, 0.69597
Y0, K = 67.611122, (193.064203 - 67.611122) / 60.0            # fig y of 0 dB, fig units per dB
XT0, KX = 328.296116, (372.30095 - 328.296116) / 0.5          # fig x of 0 THz, fig units per THz
C, S = 0.1029479354, 2.515730555
DPI = 600

doc = fitz.open(PDF); page = doc[5]; H = page.rect.height
clip = fitz.Rect(164, 84, 561, 240)                           # Figure 4 in page coords (y down)
pix = page.get_pixmap(dpi=DPI, clip=clip)
img = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]
z = DPI / 72.0
def to_px(fx, fy):                                           # figure coords -> pixel in the crop
    X = TX + SC * np.asarray(fx); Y = H - (TY + SC * np.asarray(fy))
    return (X - clip.x0) * z, (Y - clip.y0) * z

rows = list(csv.DictReader(open("Sensors-2025-PMC10059862-10.3390--s23063297-thz-ccs-spectrum.csv")))
blk = rows[147:177]
f_thz = np.array([float(r["frequency_THz"]) for r in blk])
gen_db = C + S * np.random.default_rng(42).normal(size=30)
gx, gy = to_px(XT0 + KX * f_thz, Y0 + K * gen_db)
pub_x, pub_y = to_px([float(r["fig_x"]) for r in blk], [float(r["fig_y"]) for r in blk])
print("max pixel offset generated vs published:", np.max(np.hypot(gx - pub_x, gy - pub_y)))

fig = plt.figure(figsize=(11, 11.5))
gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.25], width_ratios=[1, 1.05])
a = fig.add_subplot(gs[0, :]); b = fig.add_subplot(gs[1, 0]); t = fig.add_subplot(gs[1, 1]); t.axis("off")
ring = "generated: 0.1029 + 2.5157 * z  dB,  z = np.random.default_rng(42).normal(size=30)"
a.imshow(img); a.set_xticks([]); a.set_yticks([])
a.scatter(gx, gy, s=70, facecolors="none", edgecolors="#0090ff", linewidths=1.6, label=ring)
a.set_title("Figure 4 of Sensors 2023, 23, 3297 (page 6), rendered from the PDF, with the 30 generated points overlaid", fontsize=11)
a.legend(loc="upper center", bbox_to_anchor=(0.5, -0.01), fontsize=9.5, frameon=False)

# zoom: re-render only the region 1.30-1.85 THz, -9..22 dB at higher resolution (no stretching)
ZD = 1600; zz = ZD / 72.0
def page_xy(fx, fy): return TX + SC * fx, H - (TY + SC * fy)
X0, Yt = page_xy(XT0 + KX * 1.30, Y0 + K * 22); X1, Yb = page_xy(XT0 + KX * 1.85, Y0 + K * -9)
zc = fitz.Rect(X0, Yt, X1, Yb)
zp = page.get_pixmap(dpi=ZD, clip=zc)
zimg = np.frombuffer(zp.samples, np.uint8).reshape(zp.h, zp.w, zp.n)[..., :3]
def to_zpx(fx, fy):
    X, Y = page_xy(np.asarray(fx), np.asarray(fy)); return (X - zc.x0) * zz, (Y - zc.y0) * zz
b.imshow(zimg); b.set_xticks([]); b.set_yticks([])
zx, zy = to_zpx(XT0 + KX * f_thz, Y0 + K * gen_db)
b.scatter(zx, zy, s=170, facecolors="none", edgecolors="#0090ff", linewidths=1.8)
nx, _ = to_zpx(XT0 + KX * 1.4609, 0)
b.axvline(nx, color="#c07000", ls="--", lw=1.3)
b.text(nx - 8, zimg.shape[0] * 0.03, "Nyquist of red\ntime trace\n1.461 THz", ha="right", va="top",
       color="#c07000", fontsize=9.5, bbox=dict(fc="white", ec="none", alpha=0.85))
for f, lab in ((1.5, "1.5 THz"), (1.75, "1.75 THz")):
    px, _ = to_zpx(XT0 + KX * f, 0); b.text(px, zimg.shape[0] * 1.01, lab, ha="center", va="top", fontsize=9)
for dbv in (0, 20):
    _, py = to_zpx(0, Y0 + K * dbv); b.text(-6, py, f"{dbv} dB", ha="right", va="center", fontsize=9)
b.set_title("Zoom: right panel, 1.30\u20131.85 THz", fontsize=11)
t.text(0.02, 0.95,
    "Red markers: the CCS spectrum as drawn in the PDF\n"
    "(vector marker positions, stored to ~1e-10).\n\n"
    "Blue rings: NumPy PCG64, seed 42, draws 0\u201329,\n"
    "scaled 0.1029 + 2.5157 * z dB, at the plotted\n"
    "frequencies of points 147\u2013176 (1.466\u20131.755 THz).\n\n"
    "All 30 coincide; largest difference 6e-10 dB.\n\n"
    "Points 0\u2013146 (up to 1.456 THz) are the FFT of the\n"
    "293-sample red time trace in the left panel.\n"
    "The generated block starts at the first point\n"
    "above that trace's Nyquist frequency (dashed).",
    va="top", ha="left", fontsize=10.5, linespacing=1.35)
fig.tight_layout(); fig.savefig("figure4_overlay.png", dpi=150)
print("wrote figure4_overlay.png")
