"""Regenerate the last 30 points of the red CCS spectrum in Figure 4 (right) with NumPy only.

The 'published' values are the marker positions drawn in the PDF figure (figure coordinates,
stored to ~1e-10), converted to dB with the figure's own axis gridlines (extract_figure.py).
Points 147-176 (1.466-1.755 THz) equal  C + S * z,  z = np.random.default_rng(42).normal(size=30),
where C and S are not round numbers: they are the offset and scale recovered from the figure.
Exits non-zero if any of the 30 values differs by more than TOL.
"""
import csv, sys
import numpy as np

CSV = "Sensors-2025-PMC10059862-10.3390--s23063297-thz-ccs-spectrum.csv"
FIRST = 147                      # index of the first point of the block (0-based)
C, S = 0.1029479354, 2.515730555  # dB = C + S * z
Y0, K = 67.611122, (193.064203 - 67.611122) / 60.0   # figure y of 0 dB, figure units per dB
TOL = 1e-8                       # dB; the figure stores coordinates to about 1e-10

rows = list(csv.DictReader(open(CSV)))
z = np.random.default_rng(42).normal(size=30)         # NumPy PCG64, seed 42, draws 0..29
gen_db = C + S * z
gen_y = Y0 + K * gen_db

out, n_ok = [], 0
for j in range(30):
    r = rows[FIRST + j]
    pub_db, pub_y = float(r["spectral_amplitude_dB"]), float(r["fig_y"])
    d_db, d_y = pub_db - gen_db[j], pub_y - gen_y[j]
    ok = abs(d_db) <= TOL
    n_ok += ok
    fmt = lambda d: "0" if d == 0 else f"{d:.2e}"
    out.append([r["point"], r["frequency_THz"], repr(pub_db), repr(float(gen_db[j])), fmt(d_db),
                repr(pub_y), repr(float(gen_y[j])), fmt(d_y)])

with open("compare.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["point", "frequency_THz", "spectral_amplitude_dB_published", "spectral_amplitude_dB_generated",
                "spectral_amplitude_dB_diff", "fig_y_published", "fig_y_generated", "fig_y_diff"])
    w.writerows(out)

print(f"largest |difference| in dB: {max(abs(float(o[4])) for o in out):.2e}")
print(f"{n_ok} of 30 values reproduced (Figure 4 right, red CCS spectrum, points {FIRST}-{FIRST+29}, tolerance {TOL:g} dB)")
sys.exit(0 if n_ok == 30 else 1)
