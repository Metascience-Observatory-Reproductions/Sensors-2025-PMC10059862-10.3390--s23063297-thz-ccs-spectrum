"""Consistency checks on Figure 4 (right) that need no random-number generator. NumPy only."""
import csv
import numpy as np

def col(path, name):
    return np.array([float(r[name]) for r in csv.DictReader(open(path))])

CCS = "Sensors-2025-PMC10059862-10.3390--s23063297-thz-ccs-spectrum.csv"
f, d, fy = (col(CCS, k) for k in ("frequency_THz", "spectral_amplitude_dB", "fig_y"))
Y0, K = 67.611122, (193.064203 - 67.611122) / 60.0
blk = slice(147, 177)

print("1. Data sizes")
print(f"   red CCS spectrum: {len(d)} points, {f[0]:.4f} to {f[-1]:.4f} THz; "
      f"black TDS spectrum: {len(col('sensors_fig4_tds_all.csv', 'frequency_THz'))} points")

print("2. Stored coordinates vs dB column")
print(f"   max |(fig_y - Y0)/K - dB| = {np.abs((fy - Y0) / K - d).max():.1e} dB (same data, two units)")

print("3. Frequency grid and the time trace plotted on the left")
t, ty = col("sensors_fig4_left_ccs_trace.csv", "time_ps"), col("sensors_fig4_left_ccs_trace.csv", "fig_y")
dt, n = np.diff(t).mean(), len(t)
df = np.diff(f).mean()
print(f"   time trace: {n} samples, step {dt:.4f} ps, span n*dt = {n*dt:.2f} ps; spectrum step {df*1e3:.4f} GHz = 1/({1/df:.2f} ps)")
print(f"   an unpadded FFT of {n} samples has {n//2+1} bins (0..{n//2}), Nyquist {1/(2*dt):.4f} THz; "
      f"the spectrum has {len(d)} points, so {len(d) - (n//2+1)} lie beyond the trace's own bandwidth")

print("4. Spectrum = FFT of the plotted time trace, bins 1-146 (shape check, no generator)")
F = np.fft.rfft(ty - ty.mean())
db = 20 * np.log10(np.abs(F))
nb = n // 2 + 1
off = d[1:nb] - db[1:nb]
print(f"   dB(plot) - 20 log10|rfft(trace)| over bins 1..{nb-1}: mean {off.mean():.6f} dB, "
      f"max deviation from the mean {np.abs(off - off.mean()).max():.1e} dB")
print(f"   points {nb}..{len(d)-1} (f = {f[nb]:.4f}-{f[-1]:.4f} THz) have no FFT bin: the block starts at point {blk.start}")
mirror = db[1:nb][::-1][:30] + off.mean()       # a real FFT's bins beyond Nyquist would mirror (conjugate) the lower ones
print(f"   if the spectrum had continued as a real FFT it would mirror bins 146..117; "
      f"block vs mirror: max |difference| {np.abs(d[blk] - mirror).max():.1f} dB (mean abs {np.abs(d[blk] - mirror).mean():.1f})")

print("5. Statistics of the 30-point block against its neighbours")
def stats(x):
    x = np.asarray(x); z = x - x.mean()
    return x.mean(), x.std(ddof=1), (z[1:] * z[:-1]).sum() / (z * z).sum(), (z**3).mean() / x.std()**3
for lab, x in (("block, points 147-176", d[blk]), ("previous 30, points 117-146", d[117:147]),
               ("TDS above 2.3 THz", None)):
    if x is None:
        tf, td = col("sensors_fig4_tds_all.csv", "frequency_THz"), col("sensors_fig4_tds_all.csv", "spectral_amplitude_dB")
        x = td[tf > 2.3]
    m, s, r1, sk = stats(x)
    print(f"   {lab:30s} n={len(x):3d} mean {m:6.2f} dB  SD {s:5.2f} dB  lag-1 autocorr {r1:6.2f}  skew {sk:5.2f}")
print(f"   block min/max: {d[blk].min():.2f} / {d[blk].max():.2f} dB; the 0 dB gridline is at fig y = {Y0}")

print("6. Table 1 and the text against the figure")
i = np.argmin(abs(f - 0.1))
print(f"   Table 1: CCS bandwidth 1.4 THz; the block starts at {f[blk.start]:.3f} THz, above it")
print(f"   Table 1: CCS dynamic range 58 dB @ 100 GHz; plotted value at {f[i]*1e3:.1f} GHz is {d[i]:.2f} dB, "
      f"plotted maximum {d.max():.2f} dB at {f[d.argmax()]*1e3:.1f} GHz (definition of 'dynamic range' not given in the paper)")
print(f"   Table 1: CCS delay 100 ps; trace span {n*dt:.2f} ps")

print("7. Same test on the black TDS curve (not conclusive)")
bx, by = col("screen/left_m0_black_trace.csv", "fig_x"), col("screen/left_m0_black_trace.csv", "fig_y")
bdt = np.diff(bx).mean() * 20.0 / (81.293864 - 37.650869)          # ps per sample
tf, td = col("sensors_fig4_tds_all.csv", "frequency_THz"), col("sensors_fig4_tds_all.csv", "spectral_amplitude_dB")
npad = int(round(1 / tf[1] / bdt))
bd = 20 * np.log10(np.abs(np.fft.rfft(by - by.mean(), n=npad)))
m = min(len(bd), len(td))
print(f"   plotted TDS trace: {len(by)} samples, step {bdt:.4f} ps (100 ps shown; Table 1 gives a 130 ps delay); "
      f"spectrum step {tf[1]*1e3:.3f} GHz = 1/({1/tf[1]:.2f} ps)")
print(f"   FFT of the plotted trace zero-padded to {npad} samples vs the TDS spectrum, bins 1-{m-1}: "
      f"correlation {np.corrcoef(bd[1:m], td[1:m])[0, 1]:.3f}, residual SD {np.std(td[1:m] - bd[1:m] - (td[1:m] - bd[1:m]).mean()):.1f} dB "
      "(not an exact match: the plotted trace is only part of the measured one)")

print("8. Are the constants (0.1029 dB, 2.5157 dB) the mean and SD of some other run of CCS points?")
Cc, Ss = 0.1029479354, 2.515730555
best, hits = None, 0
for i in range(0, 147):
    for j in range(i + 5, 148):
        w = d[i:j]
        for ddof in (0, 1):
            e = max(abs(w.mean() - Cc), abs(w.std(ddof=ddof) - Ss))
            hits += e < 0.01
            if best is None or e < best[0]:
                best = (e, i, j - 1, ddof, w.mean(), w.std(ddof=ddof))
print(f"   runs of >=5 points among points 0-146 matching both within 0.01 dB: {hits}; "
      f"closest: points {best[1]}-{best[2]} (ddof={best[3]}) mean {best[4]:.3f}, SD {best[5]:.3f} (max miss {best[0]:.3f} dB)")
