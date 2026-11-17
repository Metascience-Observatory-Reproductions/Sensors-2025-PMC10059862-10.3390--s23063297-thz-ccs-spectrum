"""Read the plotted marker coordinates of Figure 4 (right panel) out of the article PDF.

Needs PyMuPDF (`pip install pymupdf`) and the article PDF in sources/. The committed CSV
(Sensors-2025-PMC10059862-10.3390--s23063297-thz-ccs-spectrum.csv, the red CCS series;
sensors_fig4_tds_all.csv, the black TDS series) was written by this script; replay.py and checks.py do not need it.

Figure 4 is an embedded vector figure (form XObject 'bandwidths.pdf' on page 6). Its markers are
drawn as "1 0 0 1 dx dy cm /Mk Do" lines, each shifted relative to the previous one, so the
absolute marker position is the running sum. The axis gridlines of the right panel give the
y scale (0, 20, 40, 60 dB) and the x scale (0.0 ... 2.5 THz).
"""
import re, sys, csv
import fitz  # PyMuPDF

PDF = sys.argv[1] if len(sys.argv) > 1 else "sources/10.3390--s23063297.pdf"
doc = fitz.open(PDF)
page = doc[5]                                   # page 6 of 12
xref = [x for x in page.get_xobjects() if x[1] == "Im9"][0][0]
s = doc.xref_stream(xref).decode("latin1")

pat = re.compile(r"1 0 0 1 (\S+) (\S+) cm /(M\d) Do")
ms = list(pat.finditer(s))
blocks, cur = [], [ms[0]]
for a, b in zip(ms, ms[1:]):
    if s[a.end():b.start()].strip() == "":
        cur.append(b)
    else:
        blocks.append(cur); cur = [b]
blocks.append(cur)
# blocks: M0 601 + M1 293 (left panel, time traces), M2 380 (right, black TDS), M3 177 (right, red CCS)
def pts(bl):
    x = y = 0.0; out = []
    for m in bl:
        x += float(m.group(1)); y += float(m.group(2)); out.append((x, y))
    return out

# right-panel gridlines in figure units (read from the 'm ... l S' dotted-line commands)
Y0, Y60 = 67.611122, 193.064203                  # y of 0 dB and 60 dB (20 dB = 41.817694)
XT0, XT05 = 328.296116, 372.30095                # x of 0.0 THz and 0.5 THz
def to_db(y): return (y - Y0) / ((Y60 - Y0) / 60.0)
def to_thz(x): return (x - XT0) / ((XT05 - XT0) / 0.5)

for name, bl in (("tds", blocks[2]), ("ccs", blocks[3])):
    rows = pts(bl)
    with open(("Sensors-2025-PMC10059862-10.3390--s23063297-thz-ccs-spectrum.csv" if name == "ccs" else "sensors_fig4_tds_all.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["point", "frequency_THz", "spectral_amplitude_dB", "fig_x", "fig_y"])
        for i, (x, y) in enumerate(rows):
            w.writerow([i, repr(to_thz(x)), repr(to_db(y)), repr(x), repr(y)])
print("wrote the CCS and TDS series CSVs")

# left panel (time traces, normalised amplitude, no numeric y axis): figure-unit coordinates only
for name, bl in (("left_m0_black_trace", blocks[0]), ("left_m1_red_trace", blocks[1])):
    with open(f"screen/{name}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["point", "fig_x", "fig_y"])
        for i, (x, y) in enumerate(pts(bl)):
            w.writerow([i, repr(x), repr(y)])
# one-column files for the generator screen
for name in ("tds", "ccs"):
    rows = list(csv.DictReader(open(("Sensors-2025-PMC10059862-10.3390--s23063297-thz-ccs-spectrum.csv" if name == "ccs" else "sensors_fig4_tds_all.csv"))))
    with open(f"screen/fig4_{name}_dB.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow([f"{name}_dB"])
        for r in rows: w.writerow([r["spectral_amplitude_dB"]])

# the red time trace of the left panel (CCS, 293 samples) is kept for checks.py
XT0_T, XT20_T = 37.650869, 81.293864             # x of 0.0 ps and 20.0 ps on the left panel
with open("sensors_fig4_left_ccs_trace.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["point", "time_ps", "fig_x", "fig_y"])
    for i, (x, y) in enumerate(pts(blocks[1])):
        w.writerow([i, repr((x - XT0_T) / (XT20_T - XT0_T) * 20.0), repr(x), repr(y)])
