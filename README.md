# Medical Signal and Image Processing Lab

Implementations, datasets, helper utilities and technical reports for the **Medical Signal and Image Processing Laboratory** at **Sharif University of Technology** (Fall 2026).

- **Authors:** Mohammad Reza Mahdavi, Reza Kazemeini Moghaddam
- **Instructor:** Marzieh Barakat
- **Supervisor:** Mohammad Bagher Shamsollahi

The laboratory covers time-frequency analysis of electrophysiological signals, blind source separation (contrasting second-order SVD/PCA with fourth-order `CoM2` and `JADE` ICA), evoked and oscillatory EEG patterns (P300 ERP, SSVEP, ERD/ERS), ECG noise filtering and ventricular arrhythmia detection, and three-shell spherical EEG brain source localization. Every experiment comes with a full technical report in English, complete with its LaTeX source and figures.

## Contents

- [Experiments at a glance](#experiments-at-a-glance)
- [Repository structure](#repository-structure)
- [1. Biosignal time-frequency analysis](#1-biosignal-time-frequency-analysis)
- [2. EEG denoising with ICA](#2-eeg-denoising-with-independent-component-analysis-ica)
- [3. Maternal-fetal ECG separation (SVD vs. ICA)](#3-maternal-fetal-ecg-separation-svd-vs-ica)
- [4. EEG patterns: P300 ERP, SSVEP, and ERD/ERS](#4-eeg-patterns-p300-erp-ssvep-and-erders)
- [5. ECG filtering and ventricular arrhythmia detection](#5-ecg-filtering-and-ventricular-arrhythmia-detection)
- [6. EEG brain source localization](#6-eeg-brain-source-localization)
- [Reports](#reports)
- [Prerequisites and usage](#prerequisites-and-usage)
- [Data and course materials](#data-and-course-materials)
- [License](#license)

---

## Experiments at a glance

| # | Experiment | Signals | Main techniques | Headline result | Report |
|---|------------|---------|-----------------|-----------------|--------|
| 1 | [Biosignal Time-Frequency Analysis](<Medical Signal and Image Processing Lab/Biosignal-Time-Frequency-Analysis>) | EEG, ECG, EOG, EMG | DFT, Welch PSD, STFT, anti-aliased downsampling | A 256 → 128 Hz reduction keeps r = 0.986 with the raw samples; 1963 ventricular beats labeled in MIT-BIH record 201 | [PDF](<Medical Signal and Image Processing Lab/Biosignal-Time-Frequency-Analysis/report/Report_EN.pdf>) |
| 2 | [EEG Denoising with ICA](<Medical Signal and Image Processing Lab/EEG-Denoising-with-ICA>) | Simulated and real EEG | CoM2 ICA, component selection, RRMSE | RRMSE 1.778 → 0.715 at −5 dB and 5.623 → 2.084 at −15 dB | [PDF](<Medical Signal and Image Processing Lab/EEG-Denoising-with-ICA/report/Report_EN.pdf>) |
| 3 | [Maternal-Fetal ECG Separation](<Medical Signal and Image Processing Lab/Maternal-Fetal-ECG-Separation-SVD-vs-ICA>) | Simulated abdominal ECG | SVD/PCA vs. JADE ICA | Fetal ECG correlation 0.675 (SVD) vs. 0.998 (ICA) | [PDF](<Medical Signal and Image Processing Lab/Maternal-Fetal-ECG-Separation-SVD-vs-ICA/report/Report_EN.pdf>) |
| 4 | [EEG Patterns: ERP, SSVEP, ERD/ERS](<Medical Signal and Image Processing Lab/EEG-Patterns-ERP-SSVEP-ERD-ERS>) | 1-, 6-, and 30-channel EEG | Synchronous averaging, Welch PSD, CCA, Chebyshev band power | N₀ = 1200 trials for P300 stability; 15/15 SSVEP trials identified via PSD & CCA; up to −47.19 % beta ERD at CPz | [PDF](<Medical Signal and Image Processing Lab/EEG-Patterns-ERP-SSVEP-ERD-ERS/report/Report_EN.pdf>) |
| 5 | [ECG Filtering & Ventricular Arrhythmia Detection](<Medical Signal and Image Processing Lab/ECG-Ventricular-Arrhythmia-Detection>) | Normal ECG & MIT-BIH malignant VA | Zero-phase Butterworth (0.5–40 Hz), Welch PSD, single-threshold detectors | 98.99 % noise power > 40 Hz removed; 100 % dev accuracy (`n_422`, `n_424`) vs. 71.93 % on independent `n_426` | [PDF](<Medical Signal and Image Processing Lab/ECG-Ventricular-Arrhythmia-Detection/report/Report_EN.pdf>) |
| 6 | [EEG Brain Source Localization](<Medical Signal and Image Processing Lab/EEG-Source-Localization>) | 21-channel simulated interictal EEG | 3-shell spherical lead-field (21 × 3951), MNE, simulated annealing | MNE: 0.000 cm error on central radial source vs. 6.481 cm on temporal/deep; single-dipole SA recovers all 4 cases (0.000 cm) | [PDF](<Medical Signal and Image Processing Lab/EEG-Source-Localization/report/Report_EN.pdf>) |

---

## Repository structure

```text
Medical-Signal-Image-Processing-Lab/
├── README.md
├── LICENSE
├── .gitignore
└── Medical Signal and Image Processing Lab/
    ├── Biosignal-Time-Frequency-Analysis/
    │   ├── TASK.md                           task description (English translation)
    │   ├── data/
    │   │   ├── ANNOTATIONS.pdf
    │   │   ├── ECG_sig.mat
    │   │   ├── EEG_fig.png
    │   │   ├── EEG_sig.mat
    │   │   ├── EMG_sig.mat
    │   │   ├── EOG_sig.mat
    │   │   ├── MIT-BIH Arrhythmia_Introduction.pdf
    │   │   └── disp_eeg.m
    │   └── report/
    │       ├── Report_EN.pdf
    │       └── latex/                        LaTeX source and figures
    │
    ├── EEG-Denoising-with-ICA/
    │   ├── TASK.md
    │   ├── data/
    │   │   ├── COM2R.m
    │   │   ├── EMGsorsep.m
    │   │   ├── Electrodes.mat
    │   │   ├── NewData1.mat ... NewData4.mat
    │   │   ├── X_noise.mat
    │   │   ├── X_org.mat
    │   │   ├── disp_eeg.m
    │   │   ├── plotEEG.m
    │   │   ├── plottopomap.m
    │   │   └── tfuni4.m
    │   └── report/
    │       ├── Report_EN.pdf
    │       └── latex/
    │
    ├── Maternal-Fetal-ECG-Separation-SVD-vs-ICA/
    │   ├── TASK.md
    │   ├── data/
    │   │   ├── A.dat, X.dat, Z.dat, observation.dat
    │   │   ├── mecg1.dat, mecg2.dat
    │   │   ├── fecg1.dat, fecg2.dat
    │   │   ├── noise1.dat, noise2.dat
    │   │   ├── ica.m, jade.m
    │   │   └── plot3ch.m, plot3dv.m
    │   └── report/
    │       ├── Report_EN.pdf
    │       └── latex/
    │
    ├── EEG-Patterns-ERP-SSVEP-ERD-ERS/
    │   ├── TASK.md
    │   ├── data/
    │   │   ├── ERP_EEG.mat
    │   │   ├── SSVEP_EEG.mat
    │   │   └── FiveClass_EEG.mat
    │   └── report/
    │       ├── Report_EN.pdf
    │       └── latex/
    │
    ├── ECG-Ventricular-Arrhythmia-Detection/
    │   ├── TASK.md
    │   ├── data/
    │   │   ├── normal.mat
    │   │   ├── n_418.mat ... n_605.mat
    │   │   ├── atr_n*.txt
    │   │   └── va_detect.m
    │   └── report/
    │       ├── Report_EN.pdf
    │       └── latex/
    │
    └── EEG-Source-Localization/
        ├── TASK.md
        ├── code/                             standalone Python solver & report builder (Experiment 6 only)
        │   ├── solve_hw6.py
        │   ├── build_report.py
        │   └── requirements.txt
        ├── data/
        │   ├── ElecPosXYZ.mat
        │   ├── ElecPatch.mat
        │   ├── Interictal.mat
        │   ├── ForwardModel_3shell.m
        │   ├── Display_Potential_3D.m
        │   ├── Main.m
        │   └── lab6.pdf
        └── report/
            ├── Report_EN.pdf
            ├── latex/
            └── results/                      saved .mat/.npz matrices, CSV summaries & figures
```

Each `report/latex/` folder is self-contained (`main.tex`, `preamble.tex`, `authors.tex`, `sections/`, `figures/`) and can be uploaded to Overleaf as it is.

---

## 1. Biosignal time-frequency analysis

**Directory:** [`Biosignal-Time-Frequency-Analysis`](<Medical Signal and Image Processing Lab/Biosignal-Time-Frequency-Analysis>) · **Task:** [`TASK.md`](<Medical Signal and Image Processing Lab/Biosignal-Time-Frequency-Analysis/TASK.md>) · **Report:** [`Report_EN.pdf`](<Medical Signal and Image Processing Lab/Biosignal-Time-Frequency-Analysis/report/Report_EN.pdf>)

**Objective:** examine how the time-domain waveform, the one-sided DFT amplitude spectrum, the Welch power spectral density (PSD) and the short-time Fourier transform (STFT) spectrogram relate to each other across four electrophysiological modalities.

### Datasets

| Modality | File | Channels | Sampling rate | Duration (samples) | Context |
|----------|------|----------|---------------|--------------------|---------|
| EEG | `EEG_sig.mat` | 32 | 256 Hz | 64.0 s (16,384) | Epileptic seizure recording; focus on channel 5 (`C3`) |
| ECG | `ECG_sig.mat` | 2 (`MLII`, `V1`) | 360 Hz | 1805.556 s (650,000) | MIT-BIH record 201 (200 ADU/mV, baseline 1024) |
| EOG | `EOG_sig.mat` | 2 (left, right) | 128 Hz | 60.0 s (7,680) | Bilateral eye-movement recording |
| EMG | `EMG_sig.mat` | 3 subjects | 4000 Hz (from 50 kHz) | 12.715 / 27.584 / 36.965 s | Needle EMG of the *tibialis anterior*: healthy, myopathy, neuropathy |

### Key findings

**Seizure EEG (`C3`) and anti-aliased downsampling**

Four 5-s segments (1280 samples, Δf = 0.2 Hz) were analyzed:

| Segment (s) | Pattern in the manual's three-phase figure | AC RMS (a.u.) | Welch peak | Beta share (13-30 Hz) |
|-------------|---------------------------------------------|---------------|------------|-----------------------|
| 2-7 | Background | 4.58 | 5.625 Hz | 21.97 % |
| 30-35 | Rhythmic spikes ("before seizure onset") | 9.61 | 2.875 Hz | 52.92 % |
| 42-47 | Fast activity | 12.14 | 16.375 Hz | 64.82 % |
| 50-55 | Slower, irregular activity | 10.81 | 2.375 Hz | 47.32 % |

- Spectrograms used a 128-sample Hamming window (0.5 s), 64-sample overlap (0.25 s hop) and NFFT = 128 (Δf = 2 Hz).
- Downsampling segment 30-35 s from 256 to 128 Hz after a zero-phase (`filtfilt`) low-pass filter (pass 48 Hz, stop 64 Hz, 0.1 dB ripple, 60 dB single-pass / 120 dB effective attenuation) kept 96.56 % of the raw power below 48 Hz, with sample correlation r = 0.9862, RMSE = 1.609 a.u. and a 0.327 % relative Welch error over 0.5-40 Hz.

**Arrhythmia ECG (MIT-BIH record 201)**

- The mismatched 720,000-element `TIME` vector was discarded and the time axis rebuilt as t = n / 360 s for the 650,000 samples.
- **1,963 ventricular complexes** were separated from **76 non-beat annotations**:
  - beats: 1625 `N`, 198 `V`, 97 `a`, 30 `A`, 10 `j`, 2 `F`, 1 `J` (17.22 % non-`N`);
  - non-beat events: 37 `x` (non-conducted atrial P waves), 35 `+` (rhythm changes), 4 `~` (signal quality changes).
- Mean RR interval 0.920 s (median 0.863 s, range 0.336-3.772 s), giving 65.23 bpm over the whole recording.
- Consecutive normal (`N-N-N`, 3.542 s) and abnormal (`V-a-a`, 1.825 s) three-beat segments have 95 % Welch-power bandwidths of 19.86 Hz vs. 10.46 Hz in `MLII` (19.60 Hz vs. 17.40 Hz in `V1`): beat rate is not the same as QRS frequency content.

**Eye movements (EOG)**

- The two channels are negatively correlated (r = −0.409 raw, −0.424 after a 5 Hz low-pass), consistent with a lateral-electrode arrangement with a shared reference; the signals alone cannot confirm the exact electrode positions.
- 98.08 % (left) and 98.00 % (right) of the Welch power lies below 5 Hz.

**Needle EMG (first 10 s, 40,000 samples per subject)**

| Condition | AC RMS (a.u.) | Mean frequency | Median frequency | Welch peak |
|-----------|---------------|----------------|------------------|------------|
| Healthy | 820.08 | 166.49 Hz | 63.31 Hz | 6.84 Hz |
| Myopathy | 962.72 | 429.21 Hz | 238.52 Hz | 28.32 Hz |
| Neuropathy | 2325.40 | 476.86 Hz | 346.40 Hz | 172.85 Hz |

These indices describe the three recordings only; they are not general diagnostic criteria.

<p align="center">
<img src="Medical%20Signal%20and%20Image%20Processing%20Lab/Biosignal-Time-Frequency-Analysis/report/latex/figures/fig08_welch_psd_segments.png" width="48%" alt="Welch PSD of four C3 segments">
<img src="Medical%20Signal%20and%20Image%20Processing%20Lab/Biosignal-Time-Frequency-Analysis/report/latex/figures/fig28_emg_spectra.png" width="48%" alt="Spectra of the three EMG recordings">
</p>

---

## 2. EEG denoising with independent component analysis (ICA)

**Directory:** [`EEG-Denoising-with-ICA`](<Medical Signal and Image Processing Lab/EEG-Denoising-with-ICA>) · **Task:** [`TASK.md`](<Medical Signal and Image Processing Lab/EEG-Denoising-with-ICA/TASK.md>) · **Report:** [`Report_EN.pdf`](<Medical Signal and Image Processing Lab/EEG-Denoising-with-ICA/report/Report_EN.pdf>)

**Objective:** apply fourth-order cumulant ICA (`CoM2` through `COM2R.m`) to recover spiky neural sources from simulated noisy mixtures, and to remove physiological and instrumental artifacts from real 21-channel EEG while conservatively keeping ambiguous neural components.

### Method

- **Decomposition:** the mean-centered observations X<sub>c</sub> = X − μ**1**<sup>T</sup> (f<sub>s</sub> = 250 Hz) are decomposed by `COM2R.m` (SVD whitening followed by pairwise Jacobi rotations; 7 sweeps for 32 channels, 6 sweeps for 21 channels) into X<sub>c</sub> = A S. The columns of A are the scalp projections shown with `plottopomap.m` and `Electrodes.mat`.
- **Component features:** Welch PSD (2-s Hamming window, 50 % overlap, NFFT = 1024), excess kurtosis κ = E[z⁴] − 3, high-frequency ratio HF = P(30-100 Hz) / P(0.5-100 Hz), low-frequency ratio LF = P(0.5-4 Hz) / P(0.5-100 Hz), and the 60 Hz line-power ratio (59-61 Hz).

### Part 1: simulated 32-channel interictal spike denoising

`X_org.mat` plus σ·`X_noise.mat`, 40.96 s. Spiky sources were selected blindly, without tuning on `X_org`, with the joint criterion κ ≥ 6, max |z(t)| ≥ 6 and HF ≤ 0.20:

| Input SNR | σ | Retained ICs | Input RRMSE | Output RRMSE | Output SNR | SNR gain |
|-----------|---|--------------|-------------|--------------|------------|----------|
| −5 dB | 3.5822 | 8 / 32 (2, 5, 9, 10, 12, 21, 23, 32) | 1.7783 | 0.7147 | +2.92 dB | +7.92 dB |
| −15 dB | 11.3280 | 6 / 32 (7, 8, 18, 20, 30, 32) | 5.6234 | 2.0843 | −6.38 dB | +8.62 dB |

> At −15 dB the absolute error stays large (RRMSE 2.0843) and some `T3` spikes are only partly recovered, even with an 8.62 dB gain. The result illustrates the limits of blind separation under strong non-stationary muscle noise.

### Part 2: real 21-channel EEG artifact removal

`NewData1.mat` and `NewData3.mat` (5.0 s each):

| Dataset | Rejected ICs | Evidence and conservative retention | Removed energy ratio | 30-100 Hz attenuation | 0.5-4 Hz change | Median channel correlation |
|---------|--------------|--------------------------------------|----------------------|-----------------------|-----------------|----------------------------|
| `NewData1` | IC4 | Narrow-band 60.059 Hz line interference (75.1 % of its power in 59-61 Hz, HF = 0.768); the ECG-like IC7 is kept | 0.0809 | 5.80 dB | −0.02 dB | 0.9640 |
| `NewData3` | IC1, IC8 | IC1: bilateral frontal blink-like transients (LF = 0.816, frontal share 0.640); IC8: focal high-frequency noise on `T4` (HF = 0.805, weight concentration 0.971) | 0.3353 | 2.27 dB | 3.81 dB | 0.9098 |

There is no clean reference for the real data, so these indices only describe the change; they do not measure reconstruction accuracy.

<p align="center">
<img src="Medical%20Signal%20and%20Image%20Processing%20Lab/EEG-Denoising-with-ICA/report/latex/figures/fig04_channels_t3_fc5_m5db.png" width="48%" alt="Channels T3 and FC5 at -5 dB">
<img src="Medical%20Signal%20and%20Image%20Processing%20Lab/EEG-Denoising-with-ICA/report/latex/figures/fig08_rrmse_and_snr.png" width="48%" alt="RRMSE and SNR at both noise levels">
</p>

---

## 3. Maternal-fetal ECG separation (SVD vs. ICA)

**Directory:** [`Maternal-Fetal-ECG-Separation-SVD-vs-ICA`](<Medical Signal and Image Processing Lab/Maternal-Fetal-ECG-Separation-SVD-vs-ICA>) · **Task:** [`TASK.md`](<Medical Signal and Image Processing Lab/Maternal-Fetal-ECG-Separation-SVD-vs-ICA/TASK.md>) · **Report:** [`Report_EN.pdf`](<Medical Signal and Image Processing Lab/Maternal-Fetal-ECG-Separation-SVD-vs-ICA/report/Report_EN.pdf>)

**Objective:** contrast second-order orthogonal decomposition (SVD/PCA) with fourth-order statistical independence (JADE ICA) when extracting a weak fetal ECG from a 3-channel abdominal mixture (M = 2560 samples, N = 3 channels, f<sub>s</sub> = 256 Hz, 10 s).

### Source statistics and decompositions

- **Part 1, sources (`mecg1.dat`, `fecg1.dat`, `noise1.dat`):** all three are zero-mean with unit sample variance (about 1.000 mV²), but differ in higher-order statistics and spectrum: maternal ECG (β₂ = 14.042, sharp roll-off above 20 Hz), fetal ECG (β₂ = 8.990, energy reaching higher frequencies) and near-Gaussian noise (β₂ = 2.766).
- **Part 2, SVD (`X.dat`):** the economy SVD X<sub>c</sub> = UΣV<sup>T</sup> gives singular values [182.9290, 75.2962, 55.4650], covariance eigenvalues [13.0766, 2.2155, 1.2022] mV² and variance shares 79.28 %, 13.43 % and 7.29 %. Component 3 (σ₃u₃v₃<sup>T</sup>, only 7.29 % of the variance) isolates the fast fetal QRS complexes best, so ranking by variance does not identify the target source.
- **Part 3, ICA with JADE (`X.dat`):** joint diagonalization of fourth-order cumulant matrices separates the maternal component (IC1: 62.69 bpm, β₂ = 14.56, CV<sub>RR</sub> = 0.0757), the noise (IC2: β₂ = 2.85, CV<sub>RR</sub> = 0.7017) and the fetal component (IC3: 155.15 bpm, β₂ = 8.93, CV<sub>RR</sub> = 0.0728).
- **Part 4, geometry:** the PCA axes are orthogonal (90°), whereas the estimated ICA mixing columns are not (θ₁₂ = 62.03°, θ₁₃ = 71.34°, θ₂₃ = 37.61°). The third PCA direction v₃ and the ICA fetal mixing vector â₃ differ by 70.86°.

### Reconstruction against the ground-truth fetal reference

Channel 1 versus `fecg2.dat`, using Pearson correlation |ρ| and an explicit post-hoc least-squares scale alignment α\* = yᵀr / yᵀy (α\*<sub>SVD</sub> = −1.2686, α\*<sub>ICA</sub> = 0.6163). The fit plays no role in training the separators.

| Method | Selected component | \|ρ\| | Scale-aligned NRMSE | Scale-aligned MSE | Aligned SNR |
|--------|--------------------|-------|---------------------|-------------------|-------------|
| SVD / PCA | Component 3 (7.29 % of the variance) | 0.6749 | 0.7379 | 0.34831 | 2.64 dB |
| ICA (JADE) | Component 3 (155.15 bpm) | 0.9978 | 0.0657 | 0.00276 (126× lower) | 23.65 dB |

The evaluation uses one simulated 10-s record, so it shows what each method does on this data rather than how it generalizes.

<p align="center">
<img src="Medical%20Signal%20and%20Image%20Processing%20Lab/Maternal-Fetal-ECG-Separation-SVD-vs-ICA/report/latex/figures/fig08_svd_fetal_estimate.png" width="48%" alt="Fetal estimate with SVD">
<img src="Medical%20Signal%20and%20Image%20Processing%20Lab/Maternal-Fetal-ECG-Separation-SVD-vs-ICA/report/latex/figures/fig11_ica_fetal_estimate.png" width="48%" alt="Fetal estimate with ICA/JADE">
</p>

---

## 4. EEG patterns: P300 ERP, SSVEP, and ERD/ERS

**Directory:** [`EEG-Patterns-ERP-SSVEP-ERD-ERS`](<Medical Signal and Image Processing Lab/EEG-Patterns-ERP-SSVEP-ERD-ERS>) · **Task:** [`TASK.md`](<Medical Signal and Image Processing Lab/EEG-Patterns-ERP-SSVEP-ERD-ERS/TASK.md>) · **Report:** [`Report_EN.pdf`](<Medical Signal and Image Processing Lab/EEG-Patterns-ERP-SSVEP-ERD-ERS/report/Report_EN.pdf>)

**Objective:** match each electrophysiological brain response to its appropriate signal-processing paradigm—synchronous time-domain averaging for phase-locked P300 ERPs, harmonic-aware spectral estimation and CCA for SSVEP, and trial-wise squared band power for non-phase-locked ERD/ERS.

### Part 1: P300 event-related potential (`ERP_EEG.mat`)

Single-channel (`Pz`) visual oddball recording: 2,550 trials, 240 samples per trial (1.0 s post-stimulus at f<sub>s</sub> = 240 Hz).

- Across all 2,550 trials, the dominant positive P300 peak in 200–600 ms has amplitude 1.6785 a.u. at 283.33 ms.
- Applying a two-part operational waveform-stability criterion across 100-trial checkpoints (amplitude fluctuation range ≤ 10 % of local median and median successive RMS difference ≤ 1 % of peak amplitude for three consecutive checkpoints) selects **N₀ = 1,200 trials** (RMS difference 0.1660 and correlation r = 0.9872 relative to the 2,550-trial average; tightening the amplitude tolerance to 5 % raises N₀ to 1,900, while relaxing it to 15 % lowers N₀ to 700).

### Part 2: steady-state visual evoked potential (`SSVEP_EEG.mat`)

Six posterior/parietal channels (`Pz`, `Oz`, `P7`, `P8`, `O1`, `O2`) at f<sub>s</sub> = 250 Hz across 15 five-second trials covering five target frequencies (6.5, 7.35, 8.3, 9.6, and 11.61 Hz; three trials each), pre-filtered with a zero-phase 1–40 Hz Butterworth band-pass filter.

- Searching blindly for the global Welch PSD maximum in 5–40 Hz picks the **second harmonic** in 8 of 15 trials (all three 6.5 Hz and 7.35 Hz trials, plus two of three 8.3 Hz trials).
- Evaluating power across the permitted fundamental frequencies and running multi-channel **Canonical Correlation Analysis (CCA)** with fundamental, second, and third harmonic sine/cosine references both classify **15 / 15 trials** accurately.

### Part 3: event-related desynchronization / synchronization (`FiveClass_EEG.mat`)

Thirty 10-20 channels at f<sub>s</sub> = 256 Hz across 200 ten-second trials (40 trials per class; cue at t = 3 s), filtered causally with 4th-order Chebyshev Type I filters (1 dB ripple), squared per trial, averaged per class, and smoothed with a 200-sample rectangular window (`ones(1,200)/sqrt(200)`). Mean percentage power change at **`CPz`** over 3.5–9.5 s relative to the 0.5–2.5 s baseline:

| Mental task class | Delta (1–4 Hz) | Theta (4–8 Hz) | Alpha (8–13 Hz) | Beta (13–30 Hz) |
|-------------------|----------------|----------------|-----------------|-----------------|
| Word generation | −11.10 % | −31.15 % | −44.96 % | −47.19 % |
| Mental subtraction | −29.26 % | −31.75 % | −31.93 % | −44.45 % |
| Navigation | −32.06 % | −39.87 % | −30.93 % | −27.53 % |
| Hand movement imagery | −17.07 % | −15.59 % | −11.50 % | −8.46 % |
| Foot movement imagery | +3.18 % | +1.81 % | −1.86 % | −4.53 % |

<p align="center">
<img src="Medical%20Signal%20and%20Image%20Processing%20Lab/EEG-Patterns-ERP-SSVEP-ERD-ERS/report/latex/figures/fig05_comparison_of_five_averages.png" width="48%" alt="Comparison of five P300 synchronous averages">
<img src="Medical%20Signal%20and%20Image%20Processing%20Lab/EEG-Patterns-ERP-SSVEP-ERD-ERS/report/latex/figures/fig14_relative_trend_four_bands.png" width="48%" alt="Relative ERD/ERS power trends across four bands at CPz">
</p>

---

## 5. ECG filtering and ventricular arrhythmia detection

**Directory:** [`ECG-Ventricular-Arrhythmia-Detection`](<Medical Signal and Image Processing Lab/ECG-Ventricular-Arrhythmia-Detection>) · **Task:** [`TASK.md`](<Medical Signal and Image Processing Lab/ECG-Ventricular-Arrhythmia-Detection/TASK.md>) · **Report:** [`Report_EN.pdf`](<Medical Signal and Image Processing Lab/ECG-Ventricular-Arrhythmia-Detection/report/Report_EN.pdf>)

**Objective:** design a band-pass filter to attenuate baseline wander and muscle noise in resting/active ECG, and develop and independently validate a window-based ventricular fibrillation (VFIB) alarm rule on records from the MIT-BIH Malignant Ventricular Arrhythmia Database.

### Part 1: zero-phase Butterworth ECG filtering (`normal.mat`)

Recording at f<sub>s</sub> = 250 Hz (300.4 s; supine rest during 0–240 s, periodic chest-muscle contractions during 240–300 s). Based on Welch PSD analysis (4-s Hann window, 50 % overlap), an 8th-order zero-phase (`sosfiltfilt`) Butterworth band-pass filter with cutoffs **0.5–40 Hz** was applied:

| Segment | Power reduction < 0.5 Hz | Power reduction > 40 Hz | Remaining in-band power (0.5–40 Hz) |
|---------|--------------------------|--------------------------|-------------------------------------|
| Clean (30–40 s) | 96.70 % | 96.37 % | 98.78 % |
| Noisy (260–270 s) | 97.29 % | 98.99 % | 79.72 % |
| Full quiet period (0–240 s) | 97.53 % | 96.25 % | 97.93 % |
| Full muscle-activity period (240–300 s) | 97.63 % | 98.92 % | 68.71 % |

### Part 2: ventricular fibrillation detection (`n_*.mat`, `atr_n*.txt`)

Ten 5-minute recordings (75,000 samples each at 250 Hz) were segmented into **590 ten-second windows** (59 per record, 50 % overlap). Eight frequency features and seven time/morphological features were evaluated on development records `n_422` and `n_424`, keeping non-target rhythms (`VT`, `VFL`, `BI`, `NOD`, `NOISE`, `Mixed`) separate from pure `N` vs. `VFIB` evaluation.

- **Selected alarm rule:** relative power ratio R<sub>3:10</sub> = P(3–10 Hz) / P(0.5–40 Hz) > **0.570473** (whereas amplitude thresholds failed under inter-patient gain shifts).
- **Development vs. independent test performance:**

| Record | Role | Pure N / VFIB windows | Accuracy | Sensitivity | Specificity | Behavior on non-target / noisy windows |
|--------|------|-----------------------|----------|-------------|-------------|----------------------------------------|
| `n_422` | Development | 7 N / 9 VFIB | 100.00 % | 100.00 % | 100.00 % | Alarms on VT/Mixed windows reported separately |
| `n_424` | Development | 20 N / 19 VFIB | 100.00 % | 100.00 % | 100.00 % | 0 false alarms on 12 `NOD` windows |
| `n_426` | Independent test | 20 N / 37 VFIB | 71.93 % | 56.76 % | 100.00 % | 16 VFIB windows missed; 0 false alarms on N |
| `n_421`, `n_423` | Noise stress test | 22 N & 7 N | — | — | 100.00 % | **0 false alarms** across 22 and 46 pure `NOISE` windows |
| `n_429`, `n_430` | VFL / VFIB test | 0 N / 6 VFIB (`n_430`) | — | 100.00 % (`n_430`) | — | Triggers on 7/7 VFL (`n_429`) and 8/13 VFL (`n_430`) |

<p align="center">
<img src="Medical%20Signal%20and%20Image%20Processing%20Lab/ECG-Ventricular-Arrhythmia-Detection/report/latex/figures/fig04_raw_vs_filtered_clean_and_noisy.png" width="48%" alt="Raw vs. filtered ECG in clean and noisy segments">
<img src="Medical%20Signal%20and%20Image%20Processing%20Lab/ECG-Ventricular-Arrhythmia-Detection/report/latex/figures/fig16_n426_frozen_detector.png" width="48%" alt="Frozen VFIB detector output on independent record n_426">
</p>

---

## 6. EEG brain source localization

**Directory:** [`EEG-Source-Localization`](<Medical Signal and Image Processing Lab/EEG-Source-Localization>) · **Task:** [`TASK.md`](<Medical Signal and Image Processing Lab/EEG-Source-Localization/TASK.md>) · **Code:** [`code/solve_hw6.py`](<Medical Signal and Image Processing Lab/EEG-Source-Localization/code/solve_hw6.py>) · **Report:** [`Report_EN.pdf`](<Medical Signal and Image Processing Lab/EEG-Source-Localization/report/Report_EN.pdf>)

**Objective:** construct the three-shell concentric spherical lead-field matrix, simulate interictal spike potentials across 21 scalp electrodes, and compare distributed Minimum Norm Estimation (MNE) against a parametric single-dipole inverse search across superficial radial, tangential, and deep source geometries.

### Forward model and spike simulation

- **Three-shell head model:** brain, skull, and scalp radii R = [8.0, 8.5, 9.2] cm, conductivities σ = [0.0033, 8.25×10⁻⁵, 0.0033] S/cm, and Berg parameters Λ = [0.5979, 0.2037, 0.0237], μ = [0.6342, 0.9364, 1.0362].
- **Source grid:** 1 cm resolution inside r < 8 cm yields **1,317 candidate dipole positions** (`LocMat`: 3 × 1317) and a full-rank **21 × 3951** lead-field matrix (`GainMat`, rank 21; verified against scalar algebra to 1.11 × 10⁻¹⁶).
- **Measurement vector:** row 4 of `Interictal.mat` (10,240 samples) exhibits four prominent positive spikes at samples **1749, 5373, 8302, and 9361** (MAD threshold = 5). Averaging 7-sample windows (`[p − 3, p + 3]`) across all 21 channels yields the 21-element vector **m**.

### Inverse localization: MNE vs. single-dipole simulated annealing

Unweighted MNE (α = 10⁻³ tr(GGᵀ)/21 = 3.0583396) versus variable-projection single-dipole simulated annealing (6 restarts × 2,500 steps, verified by exhaustive scan over all 1,317 nodes):

| Scenario | True position (cm) | Orientation | MNE estimate (cm) | MNE location error | MNE angle error | Single-dipole (SA) error |
|----------|--------------------|-------------|-------------------|--------------------|-----------------|--------------------------|
| Random | `(0.0, 4.0, 0.2)` | Radial | `(0.0, 7.0, 0.2)` | 3.000 cm | 18.445° | 0.000 cm, 0.000° |
| Central cortex | `(0.0, 0.0, 7.2)` | Radial | `(0.0, 0.0, 7.2)` | 0.000 cm | 0.013° | 0.000 cm, 0.000° |
| Temporal cortex | `(0.0, 7.0, 3.2)` | Tangential | `(-5.0, 6.0, -0.8)` | 6.481 cm | 82.428° | 0.000 cm, 0.000° |
| Deep source | `(1.0, -1.0, 1.2)` | Oblique | `(0.0, -6.0, 5.2)` | 6.481 cm | 57.814° | 0.000 cm, 0.000° |

> Without depth weighting, MNE localizes the superficial radial central source directly beneath `Cz` with zero spatial error, but shifts tangential and deep dipoles by 6.481 cm toward outer grid nodes despite keeping relative potential residuals below 0.17 %. Under noise-free single-dipole conditions, simulated annealing recovers all four true grid nodes and orientations to machine precision (SSE ≤ 7.64 × 10⁻²⁷).

<p align="center">
<img src="Medical%20Signal%20and%20Image%20Processing%20Lab/EEG-Source-Localization/report/latex/figures/maps_random.png" width="48%" alt="Scalp topography and MNE distribution for the random dipole">
<img src="Medical%20Signal%20and%20Image%20Processing%20Lab/EEG-Source-Localization/report/latex/figures/04_method_comparison.png" width="48%" alt="Location and orientation error comparison: MNE vs. single-dipole SA">
</p>

---

## Reports

Each experiment has an English report (`report/Report_EN.pdf`) with every figure, table and equation of the original Persian report, plus the translated task statement above each answer. The LaTeX source is in `report/latex/`:

```bash
cd "Medical Signal and Image Processing Lab/<experiment>/report/latex"
pdflatex main.tex && pdflatex main.tex
```

`pdflatex` with a standard TeX Live installation is sufficient, and the folder also works on Overleaf (set `main.tex` as the main document). The author, instructor and semester shown on the title pages are set in `authors.tex`.

## Prerequisites and usage

### MATLAB (Experiments 1, 2, and 5; helper utilities in Experiments 3 and 6)

- MATLAB R2018b or newer (the reports were produced with R2025b) and the **Signal Processing Toolbox**.
- Add the experiment's `data/` directory to the path with `addpath('...')`, load the `.mat` or `.dat` files, and call the supplied functions (`disp_eeg.m`, `COM2R.m`, `plottopomap.m`, `plotEEG.m`, `jade.m`, `ica.m`, `plot3ch.m`, `plot3dv.m`, `va_detect.m`, `ForwardModel_3shell.m`, `Display_Potential_3D.m`) with the parameters documented in each report.

### Python (Experiments 3–5 analyses and Experiment 6 standalone `code/` pipeline)

- Python 3.10+ (tested on 3.14.0) with `numpy` (>= 2.0), `scipy` (>= 1.14) and `matplotlib` (>= 3.9).
- **Experiment 6 (`code/`):** install dependencies and regenerate all numerical outputs (`.mat`, `.npz`, `.csv`, `.json`) and figures in `report/results/` directly from the `EEG-Source-Localization/` folder:

```bash
cd "Medical Signal and Image Processing Lab/EEG-Source-Localization"
python -m pip install -r code/requirements.txt
python code/solve_hw6.py
```

## Data and course materials

The datasets and helper functions in each `data/` folder were supplied by the course staff of Sharif University of Technology and remain the property of their original authors. Several datasets come from public PhysioNet databases:

- MIT-BIH Arrhythmia Database (record 201): <https://physionet.org/content/mitdb/>
- PhysioNet EMG Examples Database: <https://archive.physionet.org/physiobank/database/emgdb>
- MIT-BIH Malignant Ventricular Arrhythmia Database (`n_418`–`n_605`): <https://physionet.org/content/vfdb/>

The `TASK.md` files are English translations of the lab manuals, included to document each experiment.

## License

The original code, reports and documentation in this repository are released under the [MIT License](LICENSE). Course-provided datasets, helper functions and manuals are excluded and keep their original terms.

This repository documents coursework and is shared for reference and learning. If you are taking the course, use it to understand the methods, not as a substitute for your own work.
