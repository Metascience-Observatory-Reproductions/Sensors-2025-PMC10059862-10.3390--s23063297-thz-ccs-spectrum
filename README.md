# Reproducing data in "Terahertz Cross-Correlation Spectroscopy and Imaging of Large-Area Graphene" with a random number generator

**Summary**

- The last 30 points (1.466–1.755 THz) of the red "CCS" curve in Figure 4 (right panel, "Spectral Amplitude [dB]") are reproduced by NumPy's `np.random.default_rng(42).normal(size=30)`, drawn from stream position 0 and scaled as `0.1029 + 2.5157 * z` dB. All 30 of 30 plotted values agree to better than 1e-9 dB.
- The paper presents Figure 4 as measured spectra of the new THz-CCS device ("Traces (left) and spectra (right) of the commercial THz-TDS system (black) and the novel THz-CCS device (red)"). It does not say that any part of the curve was simulated or generated.
- The other 147 points of the same curve (0–1.456 THz) are, to within 2e-6 dB, the FFT of the 293-sample red time trace plotted in the left panel. That trace has Nyquist frequency 1.461 THz, so points above it cannot come from it. The reproduced block starts exactly at the first point above Nyquist.
- The block lies above the 1.4 THz bandwidth the paper gives for the CCS device (Table 1). Its values scatter around 0 dB (mean 0.15 dB, SD 1.95 dB) with no autocorrelation, as a noise floor would.

## Paper

Bjørn Hübschmann Mølvig, Thorsten Bæk, Jie Ji, Peter Bøggild, Simon Jappe Lange, Peter Uhd Jepsen, "Terahertz Cross-Correlation Spectroscopy and Imaging of Large-Area Graphene", *Sensors* 2023, 23(6), 3297.
DOI: [10.3390/s23063297](https://doi.org/10.3390/s23063297) · Europe PMC: [PMC10059862](https://europepmc.org/article/PMC/PMC10059862)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table or Dataset

Figure 4 (page 6 of the PDF, right panel) plots the amplitude spectra of two instruments against frequency (0–2.5 THz): a commercial THz time-domain system (black, 380 markers) and the authors' cross-correlation device (red, 177 markers, 0–1.755 THz). The figure is an embedded vector graphic, so the plotted marker positions can be read from the PDF; `extract_figure.py` does this and converts them to dB with the figure's own gridlines. There is no table or spreadsheet behind it (the data availability statement says: "Data underlying the results presented in this paper are not publicly available at this time but may be obtained from the authors upon reasonable request.").

What the paper says about it:

- Caption: "Traces (left) and spectra (right) of the commercial THz-TDS system (black) and the novel THz-CCS device (red). The TDS trace has been offset. Key metrics are summarized in Table 1."
- Section 6, Experimental Results: "In Figure 4, example time traces (left) and spectra (right) of both devices are shown. A Tukey window function with a taper length of 5 ps has been applied to both traces."
- Table 1: CCS bandwidth "1.4 THz", dynamic range "58 dB @ 100 GHz", delay "100 ps".
- The only simulation the paper mentions is for Figure 11 (Section 7, Discussion of Results): "the linear correlation between the peak-to-peak value and the DC conductivity has been simulated for an identical experimental setup." Figure 4 is not described as simulated.

## Finding

```python
import numpy as np
z = np.random.default_rng(42).normal(size=30)     # PCG64, seed 42, draws 0..29
dB = 0.1029479354 + 2.515730555 * z               # points 147..176 of the red CCS spectrum
```

- **Where.** Points 147–176 of 177 of the red CCS spectrum (frequency 1.4659–1.7551 THz, step 9.972 GHz), in plotting order. The detector found it as 30 consecutive marker heights.
- **Distribution.** Normal draws with mean 0.103 dB and SD 2.516 dB. These two constants are not round numbers; they are what the plotted coordinates imply (`replay.py`), and nothing in the paper or this repository says where they come from.
- **Stream position.** The 30 values are draws 0–29 of a freshly seeded generator: no draws were skipped before them. No other window of the red or black curve matched any generator (`screen/out/`).
- **Precision.** The PDF stores marker coordinates to about 1e-10; the largest difference between plotted and generated values is 6e-10 dB (`replay.py`). The detector's estimate of the chance of such a match is about 10^-59 (`log10_chance` −59.4 in `screen/out/fig4_ccs_dB.csv.*.json`).
- **Everything else in the figure.** The other 147 red points, and the black TDS curve, are not reproduced by any generator (`screen/out/`; see "Not explained").
- The paper does not say that any part of the spectrum was simulated or generated.

Run it: `python replay.py` prints

```
largest |difference| in dB: 5.96e-10
30 of 30 values reproduced (Figure 4 right, red CCS spectrum, points 147-176, tolerance 1e-08 dB)
```

![Figure 4 rendered from the article PDF, with the 30 generated values drawn as blue rings on the red CCS markers between 1.466 and 1.755 THz; the lower panel zooms in on 1.30-1.85 THz and marks the 1.461 THz Nyquist frequency of the red time trace](figure4_overlay.png)

*Figure 4 as rendered from the article PDF, with the 30 generated values overlaid as blue rings. The lower panel enlarges 1.30–1.85 THz; the dashed line is the Nyquist frequency of the red time trace (1.461 THz). Each ring is placed from the generator output and the figure's own axis gridlines, and lands within 1e-8 pixels of the plotted marker. Made by `python overlay_figure4.py`.*

## Published vs generated values

"Published" is the marker position drawn in the PDF, expressed in dB (and in the figure's own y coordinate), as read by `extract_figure.py`. Rows are built from `compare.csv`; all 30 rows are there.

<table>
<tr><th rowspan="2">point</th><th rowspan="2">frequency [THz]</th><th colspan="3">Spectral Amplitude [dB]</th><th colspan="2">figure y coordinate</th></tr>
<tr><th>published</th><th>generated</th><th>diff</th><th>published</th><th>generated</th></tr>
<tr><td>147</td><td>1.4659</td><td>0.869534</td><td>0.869534</td><td>-1.43e-10</td><td>69.429217</td><td>69.429217</td></tr>
<tr><td>148</td><td>1.4759</td><td>-2.513372</td><td>-2.513372</td><td>2.99e-10</td><td>62.355951</td><td>62.355951</td></tr>
<tr><td>149</td><td>1.4858</td><td>1.990881</td><td>1.990881</td><td>-2.98e-10</td><td>71.773824</td><td>71.773824</td></tr>
<tr><td>150</td><td>1.4958</td><td>2.469155</td><td>2.469155</td><td>-3.61e-10</td><td>72.773841</td><td>72.773841</td></tr>
<tr><td>151</td><td>1.5058</td><td>-4.805331</td><td>-4.805331</td><td>5.96e-10</td><td>57.563729</td><td>57.563729</td></tr>
<tr><td colspan="7">… (22 more rows in compare.csv) …</td></tr>
<tr><td>174</td><td>1.7351</td><td>1.022307</td><td>1.022307</td><td>-6.76e-11</td><td>69.748647</td><td>69.748647</td></tr>
<tr><td>175</td><td>1.7451</td><td>1.141272</td><td>1.141272</td><td>-6.72e-11</td><td>69.997390</td><td>69.997390</td></tr>
<tr><td>176</td><td>1.7551</td><td>1.186777</td><td>1.186777</td><td>-7.32e-11</td><td>70.092537</td><td>70.092537</td></tr>
</table>

## Figure overlays

Red ring: a published point that `replay.py` reproduces. Black `+`: the generated value, at the point's own frequency (x position). Grey ring: any other point of the figure that `extract_figure.py` read out of the PDF (`python make_overlays.py`).

![Figure 4: 30 of 1451 points reproduced](overlays/figure_4_overlay.png)

Figure 4 of Mølvig et al. 2023 (CC BY 4.0), with markers added.

![Figure 4, red CCS spectrum, points 147-176 (close-up): 30 points reproduced](overlays/figure_4_zoom_ccs_block.png)

Close-up of Figure 4 (right panel, 1.47-1.76 THz) of Mølvig et al. 2023 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. **The spectrum is the FFT of the plotted trace, up to Nyquist.** The red time trace in the left panel has 293 samples at 0.3423 ps (span 100.28 ps). The spectrum's frequency step, 9.972 GHz, equals 1/(100.28 ps). For bins 1–146, the plotted dB equals 20·log10|rfft(trace)| plus a constant 4.2512 dB, with a largest deviation of 2.1e-6 dB. No window is needed to get this match.
2. **The block has no FFT bin.** An unpadded FFT of 293 samples has 147 bins (0–146), Nyquist 1.4609 THz. The spectrum has 177 points, 30 more than that, and those 30 are exactly the reproduced block (starting at 1.4659 THz). If the spectrum had continued as a real FFT it would mirror bins 146 down to 117; the block differs from that mirror by up to 12.4 dB.
3. **The block is noise-like.** Mean 0.15 dB, SD 1.95 dB, lag-1 autocorrelation −0.09, range −4.81 to 3.18 dB. The preceding 30 points (the FFT part) have mean 5.17 dB, SD 5.93 dB and lag-1 autocorrelation 0.61. The black TDS curve above 2.3 THz (28 points) has similar statistics (mean 0.11 dB, SD 1.31 dB, autocorrelation −0.11), so the picture alone does not distinguish the block from a measured noise floor.
4. **Table 1.** The CCS bandwidth is "1.4 THz"; the block starts at 1.466 THz, above it. The plotted CCS value at 99.7 GHz is 61.07 dB (maximum 65.15 dB at 79.8 GHz) against "58 dB @ 100 GHz" in Table 1; the paper does not define "dynamic range", so this is not a mismatch we can interpret.
5. **TDS curve not tested** (`checks.py`, item 7). The plotted TDS trace (601 samples, 100 ps shown of a 130 ps delay) zero-padded and transformed correlates 0.976 with the TDS spectrum but does not reproduce it, so the same test could not be made.

6. **Constants.** See item 8 of `python checks.py` and "Not explained".

## Not explained

- **Where the constants come from.** Offset 0.1029 dB and scale 2.5157 dB are not round, and no run of 5 or more of the other CCS points has both this mean and this SD to within 0.01 dB (`checks.py`, item 8).
- **Why the figure has points above Nyquist.** An innocent possibility is that the curve was extended to the plot's frequency range with a noise floor (a simulated or illustrative one); the paper says nothing about this. This repository cannot say which.
- **Other curves.** The black TDS spectrum (380 points), and the left-panel time traces (601 and 293 points) show no match to any generator in the main index (`screen/out/*.json`, run on the figure coordinates; the left-panel files hold figure coordinates, not dB).
- Other figures and pages of the paper were not screened here beyond the detector's original run, which reported only this block.

## Open checks

- The raw data behind Figure 4 are available only from the authors on request.
- A check of the spectrum code (whether it zero-pads, windows, or appends points) would settle how the 30 points entered the figure.
- Whether Figure 4's CCS part was meant to be illustrative (the text calls them "example time traces (left) and spectra (right)") is the authors' to say.

## Technical notes

- NumPy `default_rng(seed)` uses PCG64; `normal()` uses the ziggurat method. Seed 42, 30 draws, no skipped draws: the matched stream block is the first 30 normals.
- The figure is a PDF form object `bandwidths.pdf`. Markers are drawn as "1 0 0 1 dx dy cm /M3 Do", each shifted from the previous one; `extract_figure.py` sums the shifts. Right-panel gridlines at y = 67.611122 (0 dB) and 193.064203 (60 dB), x = 328.296116 (0.0 THz) and 372.30095 (0.5 THz) convert to dB and THz.
- The replay kit's own check (below) counts values reproduced at the printed precision; a figure has no printed precision, so it reports 0 of 30 claimed. The match here is at the PDF's stored coordinate precision. Use this repository's `replay.py` for the result.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF figure screen, 2026-11-17).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10059862.1/PMC10059862.1.pdf [page 6], y 'p6-fam1' | `rng = np.random.default_rng(42)`, then `192.01787181349897 + -3.6608735502526586 * rng.standard_normal(30)` | — | 0–29 | 0 of 30 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `Sensors-2025-PMC10059862-10.3390--s23063297-thz-ccs-spectrum.csv` | the 177 plotted points of the red CCS spectrum (frequency, dB, figure coordinates) |
| `sensors_fig4_tds_all.csv`, `sensors_fig4_left_ccs_trace.csv` | the black TDS spectrum and the red CCS time trace of Figure 4 |
| `extract_figure.py` | reads the marker coordinates out of the article PDF (needs `pymupdf` and the PDF in `sources/`) |
| `replay.py` | regenerates the 30 values with NumPy, writes `compare.csv`, exits non-zero on any mismatch |
| `checks.py` | the supporting observations above |
| `overlay_figure4.py`, `figure4_overlay.png` | renders Figure 4 from the PDF and overlays the generated points (needs `pymupdf`, `matplotlib` and the PDF in `sources/`) |
| `make_overlays.py`, `overlays/` | draws the reproduced points on Figure 4 as rendered from the article PDF: red rings on the published points, black `+` at the generated values, grey rings on the other points (needs `pymupdf`, `matplotlib`, `numpy` and the PDF in `sources/`; run `replay.py` first) |
| `compare.csv` | published, generated and difference for each of the 30 values |
| `screen/` | figure coordinates fed to `rngdetect screen` and its output (`screen/out/`) |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding statement). "We acknowledge partial support from the Independent Research Fund Denmark (project 9040-00360B, ULTRA-TED), the Innovation Fund Denmark (project TRIM), and DTU Elektro."
