"""Lab 6: EEG source localization with the supplied three-shell head model.

Run from any directory: python code/solve_hw6.py
The original MATLAB files and MAT data belong in ../data/ (relative to this file).
All figures, matrices, event lists, and numerical estimates go to ./results/.

Dependencies: numpy, scipy, matplotlib. Units: cm (position), samples (time),
and arbitrary amplitude units (the MAT files specify neither Fs nor calibration).
"""

from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
import numpy as np
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from scipy.io import loadmat, savemat
from scipy.signal import find_peaks
from scipy.spatial import cKDTree


ROOT = Path(__file__).resolve().parent.parent  # experiment folder (contains data/, code/, report/)
RESOLUTION = 1.0
R = np.array([8.0, 8.5, 9.2])
SIGMA = np.array([3.3e-3, 8.25e-5, 3.3e-3])
LAMBDA = np.array([0.5979, 0.2037, 0.0237])
MU = np.array([0.6342, 0.9364, 1.0362])
MNE_RELATIVE_LAMBDA = 1e-3
PEAK_MAD_THRESHOLD = 5.0
WINDOW_RADIUS = 3
SA_RESTARTS = 6
SA_STEPS = 2500

COLORS = {"dark": "#172d43", "grid": "#98aec3", "true": "#cf493f", "mne": "#137e74"}
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.titlesize": 12,
    "axes.labelsize": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "figure.facecolor": "white",
    "axes.facecolor": "white", "axes.labelcolor": COLORS["dark"],
    "text.color": COLORS["dark"], "xtick.color": COLORS["dark"],
    "ytick.color": COLORS["dark"], "savefig.facecolor": "white",
})


@dataclass(frozen=True)
class Case:
    key: str
    title: str
    index: int
    direction: np.ndarray
    description: str


def load_inputs(data_dir: Path):
    """Read the three supplied MAT files; MATLAB faces are 1-based."""
    electrode_structs = loadmat(
        data_dir / "ElecPosXYZ.mat", squeeze_me=True, struct_as_record=False
    )["ElecPos"].ravel()
    names = np.array([str(e.Name) for e in electrode_structs])
    normalized = np.stack([np.asarray(e.XYZ, dtype=float).reshape(3) for e in electrode_structs])
    faces = np.asarray(loadmat(data_dir / "ElecPatch.mat")["ElecPatch"], dtype=int) - 1
    interictal = np.asarray(loadmat(data_dir / "Interictal.mat")["Interictal"], dtype=float)
    assert normalized.shape == (21, 3) and len(names) == 21
    assert faces.shape == (28, 3) and faces.min() >= 0 and faces.max() < 21
    assert interictal.ndim == 2 and np.isfinite(interictal).all()
    return names, normalized, faces, interictal


def matlab_colon(start: float, stop: float, step: float) -> np.ndarray:
    """Equivalent to MATLAB start:step:stop, including an endpoint if reached."""
    if step <= 0:
        raise ValueError("Grid resolution must be positive.")
    count = int(np.floor((stop - start) / step + 1e-10)) + 1
    return start + step * np.arange(count, dtype=float)


def forward_model_3shell(resolution: float, normalized_electrodes: np.ndarray):
    """Direct NumPy translation of ForwardModel_3shell.m (same point/column order).

    The provided model uses the inner radius, 8 cm, for the effective electrode
    coordinates *inside the formula*. In the geometry and scalp maps we use
    the actual outer radius, 9.2 cm, as specified by the lab.

    Returns LocMat [3, N], GainMat [21, 3*N], and blocks [N, 21, 3].
    The columns 3*i:3*i+3 of GainMat are the x,y,z gains of dipole i.
    """
    radius = R[0]
    xy = matlab_colon(-radius, radius, resolution)
    z = matlab_colon(-0.1 * radius, radius, resolution)
    X, Y, Z = np.meshgrid(xy, xy, z, indexing="xy")
    points = np.column_stack([a.ravel(order="F") for a in (X, Y, Z)])
    points = points[np.sum(points**2, axis=1) < radius**2]

    # Shapes: electrode E = (21, 1, 3), candidate r = (1, N, 3).
    E = (radius * normalized_electrodes)[:, None, :]
    e2 = np.sum(E**2, axis=2)
    en = np.sqrt(e2)
    transfer = np.zeros((len(E), len(points), 3), dtype=float)
    for weight, scale in zip(LAMBDA, MU):
        r = (scale * points)[None, :, :]
        r2 = np.sum(r**2, axis=2)
        delta = E - r
        d2 = np.sum(delta**2, axis=2)
        dn = np.sqrt(d2)
        dot = np.sum(r * E, axis=2)
        c1 = 2 * np.sum(delta * r, axis=2) / d2**1.5 + 1 / dn - 1 / en
        c2 = 2 / d2**1.5 + (dn + en) / (en * dn * (en * dn + e2 - dot))

        # Handle the analytic r -> 0 limit if a different grid includes origin.
        zero = r2[0] == 0
        safe_r2 = np.where(r2 == 0, 1.0, r2)
        h = ((c1 - c2 * dot)[..., None] * r + (c2 * r2)[..., None] * E)
        h /= (4 * np.pi * SIGMA[2] * safe_r2)[..., None]
        if np.any(zero):
            h[:, zero, :] = 3 * E / (4 * np.pi * SIGMA[2] * en[..., None]**3)
        transfer += weight * h

    gain = transfer.reshape(len(E), -1)
    blocks = transfer.transpose(1, 0, 2).copy()
    assert np.isfinite(gain).all()
    return points.T.copy(), gain, blocks


def scalar_forward_check(point: np.ndarray, direction: np.ndarray, E: np.ndarray) -> float:
    """Independent scalar evaluation of one electrode/dipole projection."""
    result = 0.0
    for w, mu in zip(LAMBDA, MU):
        r = mu * point
        d = E - r
        rr, ee, de = np.dot(r, r), np.linalg.norm(E), np.linalg.norm(d)
        if rr == 0.0:
            h = 3 * E / (4 * np.pi * SIGMA[2] * ee**3)
        else:
            c1 = 2 * np.dot(d, r) / de**3 + 1 / de - 1 / ee
            c2 = 2 / de**3 + (de + ee) / (ee * de * (ee * de + ee**2 - np.dot(r, E)))
            h = ((c1 - c2 * np.dot(r, E)) * r + c2 * rr * E) / (4 * np.pi * SIGMA[2] * rr)
        result += w * np.dot(h, direction)
    return float(result)


def verify_forward(points, gain, blocks, normalized):
    """Check column order and compare a few blocks to the original scalar algebra."""
    assert gain.shape == (21, 3 * len(points))
    assert np.all(np.sum(points**2, axis=1) < R[0]**2)
    max_error = 0.0
    for i in (0, len(points) // 2, len(points) - 1):
        np.testing.assert_allclose(gain[:, 3 * i:3 * i + 3], blocks[i])
        for e in (0, 9, 20):
            for k, u in enumerate(np.eye(3)):
                reference = scalar_forward_check(points[i], u, R[0] * normalized[e])
                max_error = max(max_error, abs(reference - blocks[i, e, k]))
                np.testing.assert_allclose(reference, blocks[i, e, k], rtol=1e-9, atol=1e-10)
    return max_error


def unit(x):
    a = np.asarray(x, dtype=float)
    norm = np.linalg.norm(a)
    if norm <= 1e-14:
        raise ValueError("A dipole direction must not be the zero vector.")
    return a / norm


def make_cases(points, seed: int):
    """(p) Random radial dipole, then the three required comparison cases (kh)."""
    rng = np.random.default_rng(seed)
    # The supplied MATLAB model includes z=-0.8 cm for completeness. Choose the
    # random example from z >= 0 so the simulated source is in the upper half.
    eligible = np.flatnonzero((points[:, 2] >= 0) & (np.linalg.norm(points, axis=1) > 0))
    random_index = int(rng.choice(eligible))

    def nearest(target):
        return int(np.argmin(np.linalg.norm(points - np.asarray(target), axis=1)))

    central = nearest([0, 0, 7.2])
    temporal = nearest([0, 7, 3.2])
    deep = nearest([1, -1, 1.2])
    return [
        Case("random", "Random / radial", random_index, unit(points[random_index]), "radial"),
        Case("central", "Central cortex / radial", central, unit(points[central]), "radial"),
        Case("temporal", "Temporal cortex / tangential", temporal, unit([1, 0, 0]), "tangential"),
        Case("deep", "Deep source / oblique", deep, unit([1, 1, -0.5]), "oblique"),
    ]


def detect_positive_spikes(trace):
    """Detect prominent positive local maxima with robust baseline/noise scale.

    Both minimum height above the median and minimum prominence use 5 robust
    standard deviations (1.4826*MAD). The distance of seven samples prevents
    overlapping seven-point epochs. Peaks near array boundaries are excluded.
    """
    trace = np.asarray(trace, dtype=float)
    baseline = float(np.median(trace))
    robust_sigma = float(1.4826 * np.median(np.abs(trace - baseline)))
    if robust_sigma <= np.finfo(float).eps:
        raise ValueError("The reference trace has no measurable variation.")
    peaks, _ = find_peaks(
        trace,
        height=baseline + PEAK_MAD_THRESHOLD * robust_sigma,
        prominence=PEAK_MAD_THRESHOLD * robust_sigma,
        distance=2 * WINDOW_RADIUS + 1,
    )
    peaks = peaks[(peaks >= WINDOW_RADIUS) & (peaks < len(trace) - WINDOW_RADIUS)]
    if not len(peaks):
        raise ValueError("No positive spike reached the stated threshold.")
    return peaks, baseline, robust_sigma


def minimum_norm_estimate(gain, m, reg):
    """(j) Unweighted, regularized MNE: G.T @ (G @ G.T + reg*I)^(-1) @ m."""
    return gain.T @ np.linalg.solve(gain @ gain.T + reg * np.eye(gain.shape[0]), m)


def angle_error(u_true, u_est):
    """Directed angle in degrees (0 means the same orientation and polarity)."""
    u, v = unit(u_true), unit(u_est)
    # atan2 is stable, including angles close to zero and 180 degrees.
    return float(np.degrees(np.arctan2(np.linalg.norm(np.cross(u, v)), np.clip(u @ v, -1, 1))))


def simulated_annealing(blocks, inverses, m, neighbors, rng):
    """(Bonus) Search dipole index; solve its three moment components by LS.

    Only a proposed index's profiled cost is calculated (and cached). Some
    proposals are uniform global jumps; others use adjacent grid locations.
    The proposal mixture plus multiple starts reduces local-minimum risk.
    No true location or direction is passed to this procedure.
    """
    count = len(blocks)
    norm2 = float(m @ m)
    cache = {}

    def cost(i):
        i = int(i)
        if i not in cache:
            q = inverses[i] @ m
            error = m - blocks[i] @ q
            cache[i] = (float(error @ error / norm2), q)
        return cache[i][0]

    best_i, best_c = -1, float("inf")
    history = []
    temps = np.geomspace(0.2, 1e-9, SA_STEPS)
    evaluation_steps = 0
    for _ in range(SA_RESTARTS):
        i = int(rng.integers(count))
        ci = cost(i)
        if ci < best_c:
            best_i, best_c = i, ci
        for temp in temps:
            near = neighbors[i]
            if rng.random() < 0.35 or not len(near):
                j = int(rng.integers(count))
            else:
                j = int(rng.choice(near))
            cj = cost(j)
            if cj < best_c:
                best_i, best_c = j, cj
            delta = cj - ci
            if delta <= 0 or rng.random() < np.exp(-delta / temp):
                i, ci = j, cj
            evaluation_steps += 1
            history.append((evaluation_steps, best_c))
    q = cache[best_i][1]
    return best_i, q, best_c * norm2, np.asarray(history), len(cache)


def solve_case(case, points, blocks, gain, names, source, reg, inverses, neighbors, rng):
    # (t) One simulated source q(t) = unit orientation * Interictal row.
    # The 21 x 3 block is exactly the matching three columns of the full G.
    Gi = blocks[case.index]
    spatial_gain = Gi @ case.direction
    eeg = spatial_gain[:, None] * source[None, :]

    # (th) Use a single high-SNR positive-polarity reference. In this simulation
    # polarity is known because the forward model was used to create the EEG.
    # All electrode epochs must have the SAME event times to preserve signed
    # spatial distribution (not independent positive peaks on inverted traces).
    reference = int(np.argmax(spatial_gain))
    if spatial_gain[reference] <= 0:
        raise ValueError("No electrode has positive gain for this simulation.")
    peak_indices, baseline, robust_sigma = detect_positive_spikes(eeg[reference])
    # Positive-gain channels must have identical detected events under scaling.
    for j in np.flatnonzero(spatial_gain > spatial_gain[reference] * 1e-6):
        pj, _, _ = detect_positive_spikes(eeg[j])
        np.testing.assert_array_equal(pj, peak_indices)
    window_indices = peak_indices[:, None] + np.arange(-WINDOW_RADIUS, WINDOW_RADIUS + 1)
    windows = eeg[:, window_indices]  # [21, number_of_events, 7]
    m = windows.mean(axis=(1, 2))
    mean_source = float(source[window_indices].mean())
    np.testing.assert_allclose(m, spatial_gain * mean_source, rtol=1e-12, atol=1e-12)
    if mean_source <= 0:
        raise ValueError("Positive spike epochs did not produce a positive mean source moment.")

    # (j), (ch), (h) Solve distributed inverse and identify maximum vector norm.
    q_mne_flat = minimum_norm_estimate(gain, m, reg)
    q_mne = q_mne_flat.reshape(len(points), 3)
    amplitudes = np.linalg.norm(q_mne, axis=1)
    mne_index = int(np.argmax(amplitudes))
    mne_dir = unit(q_mne[mne_index])
    mne_distance = float(np.linalg.norm(points[mne_index] - points[case.index]))
    mne_angle = angle_error(case.direction, mne_dir)
    mne_resid = float(np.linalg.norm(m - gain @ q_mne_flat) / np.linalg.norm(m))

    # (d, bonus) Actual simulated-annealing search, followed by an independent
    # exhaustive profiled least-squares scan to verify the finite-grid optimum.
    sa_index, q_sa, sa_sse, sa_history, sa_unique = simulated_annealing(
        blocks, inverses, m, neighbors, rng
    )
    q_profile = np.einsum("nkm,m->nk", inverses, m)
    errors = m[None, :] - np.einsum("nmk,nk->nm", blocks, q_profile)
    profile_sse = np.sum(errors**2, axis=1)
    exact_index = int(np.argmin(profile_sse))
    q_exact = q_profile[exact_index]
    exact_sse = float(profile_sse[exact_index])
    # In noiseless matched-grid simulation the residual must be almost zero.
    assert exact_sse / (m @ m) < 1e-18

    return {
        "case": case, "gain_vector": spatial_gain, "eeg": eeg,
        "reference_index": reference, "peak_indices": peak_indices,
        "window_indices": window_indices, "windows": windows, "m": m,
        "reference_baseline": baseline, "reference_sigma": robust_sigma,
        "mean_source": mean_source, "q_mne": q_mne, "amplitudes": amplitudes,
        "mne_index": mne_index, "mne_dir": mne_dir,
        "mne_distance": mne_distance, "mne_angle": mne_angle, "mne_resid": mne_resid,
        "sa_index": sa_index, "q_sa": q_sa, "sa_dir": unit(q_sa),
        "sa_sse": sa_sse, "sa_history": sa_history, "sa_unique": sa_unique,
        "sa_distance": float(np.linalg.norm(points[sa_index] - points[case.index])),
        "sa_angle": angle_error(case.direction, q_sa), "profile_sse": profile_sse,
        "q_profile": q_profile, "exact_index": exact_index, "q_exact": q_exact,
        "exact_sse": exact_sse,
        "exact_distance": float(np.linalg.norm(points[exact_index] - points[case.index])),
        "exact_angle": angle_error(case.direction, q_exact),
    }


# ------------------------------ Figures -----------------------------------

def finish_figure(fig, path):
    fig.savefig(path, dpi=190, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


def set_head_axes(ax, radius=R[-1]):
    ax.set(xlim=(-radius * 1.15, radius * 1.15), ylim=(-radius * 1.15, radius * 1.15),
           zlim=(-radius * 0.33, radius * 1.16), xlabel="x (cm)", ylabel="y (cm)", zlabel="z (cm)")
    ax.set_box_aspect((2.3, 2.3, 1.49))
    ax.view_init(elev=27, azim=-55)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor((0.95, 0.97, 0.99, 0.45))
        axis.pane.set_edgecolor((0.82, 0.86, 0.91, 1))


def electrode_labels_top(ax, electrodes, names, fontsize=7.8):
    # Horizontal coordinate -y makes the left scalp appear to the viewer's left.
    uv = np.column_stack([-electrodes[:, 1], electrodes[:, 0]])
    for i, (u, v) in enumerate(uv):
        d = np.hypot(u, v)
        if d < 0.5:
            ox, oy = 5, 5
        else:
            ox, oy = 8 * u / d, 8 * v / d
        ax.annotate(names[i], (u, v), xytext=(ox, oy), textcoords="offset points",
                    ha="left" if ox > 1 else "right" if ox < -1 else "center",
                    va="bottom" if oy > 1 else "top" if oy < -1 else "center",
                    fontsize=fontsize, fontweight="normal", color=COLORS["dark"])


def set_top_axes(ax):
    ax.set_aspect("equal")
    ax.set(xlim=(-10.7, 10.7), ylim=(-10.8, 10.8), xlabel="-y (cm)", ylabel="x (cm)")
    ax.set_xticks([-8, -4, 0, 4, 8])
    ax.set_yticks([-8, -4, 0, 4, 8])
    ax.grid(alpha=0.16)


def plot_grid(points, electrodes, names, case, folder):
    """(a), (b), (p): all locations, outer-scalp electrodes and random source."""
    pos = points[case.index]
    fig = plt.figure(figsize=(12.0, 5.4), layout="constrained")
    ax = fig.add_subplot(121, projection="3d", computed_zorder=False)
    ax.scatter(*points.T, s=7, c=COLORS["grid"], alpha=0.32, depthshade=False, label="Candidate dipoles")
    ax.scatter(*electrodes.T, s=30, c="#eb9a39", edgecolors="white", linewidths=0.7,
               depthshade=False, label="Electrodes")
    for name, p in zip(names, electrodes):
        ax.text(*(p + np.array([0.1, 0.1, 0.28])), name, fontsize=7)
    ax.scatter(*pos, s=110, marker="*", color=COLORS["true"], edgecolor="white", depthshade=False,
               label="True random dipole", zorder=10)
    ax.quiver(*pos, *case.direction, length=2.3, color=COLORS["true"], linewidth=2,
              arrow_length_ratio=0.25)
    set_head_axes(ax)
    ax.set_title(f"3-D source grid ({len(points):,} positions)")
    ax.legend(loc="upper left", bbox_to_anchor=(0, 0.97), fontsize=8, framealpha=.9)

    ax2 = fig.add_subplot(122)
    ax2.scatter(-points[:, 1], points[:, 0], s=8, c=COLORS["grid"], alpha=0.25)
    angle = np.linspace(0, 2 * np.pi, 180)
    ax2.plot(R[-1] * np.cos(angle), R[-1] * np.sin(angle), color="#d3dae2", lw=1)
    ax2.scatter(-electrodes[:, 1], electrodes[:, 0], s=36, color="#eb9a39", edgecolors="white", zorder=3)
    electrode_labels_top(ax2, electrodes, names)
    ax2.scatter(-pos[1], pos[0], s=110, marker="*", color=COLORS["true"], edgecolor="white", zorder=4)
    ax2.set_title("Electrode positions (anterior up)")
    set_top_axes(ax2)
    finish_figure(fig, folder / "01_grid_electrodes.png")


def plot_eeg(result, names, folder):
    """(t): display all 21 channels on the same amplitude scale."""
    eeg = result["eeg"]
    offset = 2.25 * float(np.max(np.abs(eeg)))
    base = np.arange(len(names) - 1, -1, -1) * offset
    samples = np.arange(1, eeg.shape[1] + 1)
    fig, ax = plt.subplots(figsize=(11.8, 7.2), layout="constrained")
    ref = result["reference_index"]
    for i, trace in enumerate(eeg):
        color = "#cb6932" if i == ref else "#234b68"
        ax.plot(samples, trace + base[i], color=color, lw=0.58 if i == ref else 0.48)
        ax.axhline(base[i], color="#c8d3dc", lw=0.35, zorder=0)
        ax.scatter(result["peak_indices"] + 1, trace[result["peak_indices"]] + base[i],
                   s=11, c="#c44741", edgecolor="none", zorder=5)
    for p in result["peak_indices"]:
        ax.axvline(p + 1, color="#c44741", lw=0.65, ls="--", alpha=0.42)
    ax.set_yticks(base, [f"{name} *" if i == ref else name for i, name in enumerate(names)])
    ax.set(xlim=(1, len(samples)), ylim=(-offset * .7, base[0] + offset * .75),
           xlabel="Sample index (1-based; Fs not provided)", ylabel="Electrode (vertically offset)")
    fig.suptitle(f"{result['case'].title} | 21 simulated EEG traces", fontsize=13, fontweight="bold")
    ax.set_title(f"* {names[ref]}: positive reference   |   red markers: common spike times",
                 loc="right", fontweight="normal", fontsize=10, color="#8f4e34", pad=5)
    # Amplitude calibration segment (the MAT file does not specify physical units).
    x0, y0 = 620, -0.55 * offset
    ax.plot([x0, x0], [y0, y0 + offset * .35], lw=2, color=COLORS["dark"])
    ax.text(x0 + 100, y0 + .175 * offset, f"{offset * .35:.2f} a.u.", va="center", fontsize=8)
    finish_figure(fig, folder / f"eeg_{result['case'].key}.png")


def plot_peak_windows(result, names, folder):
    """(th): enlarged positive maxima and the exact [peak-3, peak+3] windows."""
    trace = result["eeg"][result["reference_index"]]
    peaks = result["peak_indices"]
    cols = min(len(peaks), 4)
    rows = int(np.ceil(len(peaks) / cols))
    fig, axs = plt.subplots(rows, cols, figsize=(3.05 * cols, 2.7 * rows),
                            squeeze=False, layout="constrained", sharey=True)
    for n, ax in enumerate(axs.flat):
        if n >= len(peaks):
            ax.set_visible(False)
            continue
        p = peaks[n]
        idx = np.arange(max(0, p - 45), min(p + 46, len(trace)))
        win = result["window_indices"][n]
        ax.plot(idx + 1, trace[idx], color="#234b68", lw=1.3)
        ax.axvspan(win[0] + 1, win[-1] + 1, color="#eead65", alpha=.45)
        ax.scatter(win + 1, trace[win], s=15, c="#b66d23", zorder=3)
        ax.scatter(p + 1, trace[p], s=40, c=COLORS["true"], zorder=4)
        ax.axhline(0, color="#c8d3dc", lw=.7)
        ax.set_title(f"Spike {n+1}: sample {p+1}", fontsize=10)
        ax.set_xlabel("Sample index", fontsize=9)
        if n % cols == 0:
            ax.set_ylabel("Potential (a.u.)", fontsize=9)
    fig.suptitle(f"7-sample windows on {names[result['reference_index']]}", fontsize=13, fontweight="bold")
    finish_figure(fig, folder / "02_spike_windows.png")


def potential_norm(m):
    vmax = max(float(np.max(np.abs(m))), np.finfo(float).eps)
    return Normalize(-vmax, vmax)


def plot_topography(ax, electrodes, faces, names, m):
    """Top-view equivalent of MATLAB's interpolated Display_Potential_3D patch."""
    uv = np.column_stack([-electrodes[:, 1], electrodes[:, 0]])
    # Supplied triangular connectivity; Gouraud interpolates vertex potentials.
    tri = mtri.Triangulation(uv[:, 0], uv[:, 1], triangles=faces)
    norm = potential_norm(m)
    artist = ax.tripcolor(tri, m, shading="gouraud", cmap="RdBu_r", norm=norm)
    ax.scatter(*uv.T, c=m, cmap="RdBu_r", norm=norm, s=24, linewidths=.6,
               edgecolors="#263d50", zorder=3)
    electrode_labels_top(ax, electrodes, names, fontsize=7.2)
    set_top_axes(ax)
    ax.set_title("Mean scalp potential | top view")
    ax.set_axisbelow(True)
    return artist


def display_potential_3d(ax, electrodes, faces, names, m, subdivisions=9):
    """Python analogue of Display_Potential_3D.m with true vertex interpolation.

    Each input triangular 3-D face is subdivided barycentrically. Color is the
    linearly interpolated potential at the centroid of each small triangle.
    This approximates MATLAB's FaceColor='interp' without altering geometry.
    """
    triangles, values = [], []
    n = subdivisions
    for face in faces:
        xyz, v = electrodes[face], m[face]

        def interpolate(i, j):
            b = np.array([1 - (i + j) / n, i / n, j / n])
            return b @ xyz, b @ v

        def add(indices):
            items = [interpolate(i, j) for i, j in indices]
            triangles.append(np.stack([q[0] for q in items]))
            values.append(np.mean([q[1] for q in items]))

        for i in range(n):
            for j in range(n - i):
                add([(i, j), (i + 1, j), (i, j + 1)])
                if i + j + 2 <= n:
                    add([(i + 1, j), (i + 1, j + 1), (i, j + 1)])
    norm = potential_norm(m)
    cmap = plt.get_cmap("RdBu_r")
    patch = Poly3DCollection(triangles, facecolor=cmap(norm(values)), edgecolor="none", antialiased=False)
    ax.add_collection3d(patch)
    ax.scatter(*electrodes.T, c=m, cmap=cmap, norm=norm, edgecolors="#283c4e", s=20, depthshade=False)
    for name, pos in zip(names, electrodes):
        ax.text(*(pos + np.array([0.0, 0.0, 0.25])), name, fontsize=7)
    set_head_axes(ax)
    ax.view_init(elev=40, azim=45)
    ax.set_title("Interpolated triangular scalp surface")
    return ScalarMappable(norm=norm, cmap=cmap)


def plot_mne(ax, result, points):
    amp = result["amplitudes"]
    relative = amp / amp.max()
    order = np.argsort(relative)
    ax.scatter(*points[order].T, c=relative[order], s=5 + 24 * relative[order],
               cmap="viridis", vmin=0, vmax=1, alpha=.42, depthshade=False, zorder=1)
    true_pos = points[result["case"].index]
    mne_pos = points[result["mne_index"]]
    sa_pos = points[result["sa_index"]]
    ax.scatter(*true_pos, marker="*", s=145, color=COLORS["true"], edgecolor="white",
               linewidth=.7, depthshade=False, label="True", zorder=10)
    ax.scatter(*mne_pos, marker="X", s=100, color="#21abb0", edgecolor="#0c4548",
               linewidth=.7, depthshade=False, label="MNE max", zorder=11)
    ax.scatter(*sa_pos, marker="o", s=190, facecolors="none", edgecolor="#111827",
               linewidth=1.15, depthshade=False, label="Single-dipole SA", zorder=12)
    ax.quiver(*true_pos, *result["case"].direction, length=2.0, arrow_length_ratio=.25,
              color=COLORS["true"], linewidth=2, zorder=13)
    ax.quiver(*mne_pos, *result["mne_dir"], length=2.0, arrow_length_ratio=.25,
              color="#078c92", linewidth=2, zorder=13)
    set_head_axes(ax, radius=R[0])
    ax.set_title("MNE amplitude & estimated locations")
    ax.legend(loc="upper left", bbox_to_anchor=(-.04, .94), fontsize=7.5, framealpha=.94)
    return ScalarMappable(norm=Normalize(0, 1), cmap="viridis")


def plot_case_maps(result, points, electrodes, faces, names, folder):
    fig = plt.figure(figsize=(11.2, 5.0), layout="constrained")
    ax = fig.add_subplot(121)
    a = plot_topography(ax, electrodes, faces, names, result["m"])
    fig.colorbar(a, ax=ax, shrink=.78, pad=.04, label="Potential (a.u.)")
    ax2 = fig.add_subplot(122, projection="3d", computed_zorder=False)
    b = plot_mne(ax2, result, points)
    fig.colorbar(b, ax=ax2, shrink=.72, pad=.04, label="Relative |q| (max = 1)")
    fig.suptitle(result["case"].title, fontsize=14, fontweight="bold")
    finish_figure(fig, folder / f"maps_{result['case'].key}.png")


def plot_scalp_3d(result, electrodes, faces, names, folder):
    fig = plt.figure(figsize=(11.5, 5.0), layout="constrained")
    ax = fig.add_subplot(121, projection="3d")
    a = display_potential_3d(ax, electrodes, faces, names, result["m"])
    ax2 = fig.add_subplot(122)
    plot_topography(ax2, electrodes, faces, names, result["m"])
    fig.colorbar(a, ax=[ax, ax2], shrink=.77, label="Mean potential (a.u.)")
    fig.suptitle(f"Scalp potential distribution: {result['case'].title}", fontweight="bold", fontsize=14)
    name = "03_random_scalp_3d.png" if result["case"].key == "random" else f"scalp3d_{result['case'].key}.png"
    finish_figure(fig, folder / name)


def plot_comparison(results, folder):
    names = [r["case"].key.title() for r in results]
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 3.6), layout="constrained")
    for ax, field, other, label in [
        (axes[0], "mne_distance", "sa_distance", "Location error (cm)"),
        (axes[1], "mne_angle", "sa_angle", "Orientation error (deg)"),
    ]:
        y = np.arange(len(results))
        mne = np.array([r[field] for r in results])
        sa = np.array([r[other] for r in results])
        ax.barh(y - .17, mne, .31, color="#397c9b", label="MNE")
        ax.barh(y + .17, sa, .31, color="#e19d45", label="SA")
        margin = max(mne.max(), sa.max(), .1) * .04
        for j in range(len(y)):
            ax.text(mne[j] + margin / 2, y[j] - .17, f"{mne[j]:.2f}", va="center", fontsize=9)
            ax.text(sa[j] + margin / 2, y[j] + .17, f"{sa[j]:.2f}", va="center", fontsize=9)
        ax.set_yticks(y, names)
        ax.invert_yaxis()
        ax.set(xlabel=label, xlim=(0, max(mne.max(), sa.max(), .1) * 1.28))
        ax.grid(axis="x", alpha=.18)
        ax.set_axisbelow(True)
    axes[1].legend(loc="upper right", fontsize=8)
    fig.suptitle("Distributed MNE versus single-dipole simulated annealing", fontweight="bold", fontsize=13)
    finish_figure(fig, folder / "04_method_comparison.png")


def plot_sa_history(results, folder):
    fig, ax = plt.subplots(figsize=(10.4, 3.5), layout="constrained")
    colors = ["#376f98", "#b15752", "#2c9278", "#9b6aa4"]
    for result, color in zip(results, colors):
        h = result["sa_history"]
        ax.semilogy(h[:, 0], np.maximum(h[:, 1], 1e-34), lw=1.4, label=result["case"].key.title(), color=color)
    for x in range(SA_STEPS, SA_RESTARTS * SA_STEPS, SA_STEPS):
        ax.axvline(x, color="#ccd4dd", lw=.7, ls=":")
    ax.set(xlabel="Annealing proposals (six restarts)", ylabel="Best relative squared residual",
           title="Single-dipole search convergence")
    ax.grid(alpha=.2, which="major")
    ax.legend(ncol=4, loc="upper right", fontsize=8)
    finish_figure(fig, folder / "05_annealing_convergence.png")


# ------------------------- Save actual numerical outputs -------------------

def write_csv(path, fieldnames, rows):
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def result_record(result, points, names):
    c = result["case"]
    return {
        "case": c.key, "title": c.title, "orientation_type": c.description,
        "true_index_1based": c.index + 1, "true_xyz_cm": points[c.index].tolist(),
        "true_direction": c.direction.tolist(), "depth_from_inner_surface_cm": float(R[0] - np.linalg.norm(points[c.index])),
        "reference_electrode": str(names[result["reference_index"]]),
        "peak_samples_1based": (result["peak_indices"] + 1).tolist(),
        "window_samples_1based": (result["window_indices"] + 1).tolist(),
        "reference_peak_values": result["eeg"][result["reference_index"], result["peak_indices"]].tolist(),
        "reference_baseline": result["reference_baseline"], "reference_robust_sigma": result["reference_sigma"],
        "mean_source": result["mean_source"], "mean_potentials": result["m"].tolist(),
        "directional_gains": result["gain_vector"].tolist(),
        "mne_index_1based": result["mne_index"] + 1, "mne_xyz_cm": points[result["mne_index"]].tolist(),
        "mne_direction": result["mne_dir"].tolist(), "mne_peak_amplitude": float(result["amplitudes"][result["mne_index"]]),
        "mne_location_error_cm": result["mne_distance"], "mne_angle_error_deg": result["mne_angle"],
        "mne_relative_residual": result["mne_resid"],
        "sa_index_1based": result["sa_index"] + 1, "sa_xyz_cm": points[result["sa_index"]].tolist(),
        "sa_direction": result["sa_dir"].tolist(), "sa_moment": result["q_sa"].tolist(),
        "sa_location_error_cm": result["sa_distance"], "sa_angle_error_deg": result["sa_angle"],
        "sa_sse": result["sa_sse"], "sa_relative_residual": float(np.sqrt(result["sa_sse"]) / np.linalg.norm(result["m"])),
        "sa_unique_visited": result["sa_unique"],
        "exact_index_1based": result["exact_index"] + 1, "exact_xyz_cm": points[result["exact_index"]].tolist(),
        "exact_direction": unit(result["q_exact"]).tolist(), "exact_moment": result["q_exact"].tolist(),
        "exact_sse": result["exact_sse"], "exact_location_error_cm": result["exact_distance"],
        "exact_angle_error_deg": result["exact_angle"],
    }


def save_outputs(folder, loc, gain, blocks, points, names, normalized, faces, source, results,
                 interictal_shape, row, seed, reg, check_error):
    electrodes = R[-1] * normalized
    # The assignment explicitly asks to compute and store the lead-field matrix.
    matrix_data = {
        "LocMat": loc, "GainMat": gain, "ElecPosXYZ_cm": electrodes,
        "ElecPosXYZ_normalized": normalized, "ElecPosXYZ_model_cm": R[0] * normalized,
        "ElecNames": names, "ElecPatch_1based": faces + 1, "R": R, "Sigma": SIGMA,
        "Lambda": LAMBDA, "Mu": MU, "Resolution_cm": RESOLUTION,
    }
    savemat(folder / "forward_model.mat", matrix_data, do_compression=True)
    np.savez_compressed(folder / "forward_model.npz", **matrix_data, GainBlocks=blocks)
    records = [result_record(r, points, names) for r in results]
    for r in results:
        c = r["case"]
        output_data = {
            "true_index_1based": c.index + 1, "true_xyz_cm": points[c.index], "true_direction": c.direction,
            "source_signal": source, "EEG": r["eeg"], "directional_gain": r["gain_vector"],
            "reference_index_1based": r["reference_index"] + 1, "ElecNames": names,
            "peak_samples_1based": r["peak_indices"] + 1, "window_samples_1based": r["window_indices"] + 1,
            "EEG_windows": r["windows"], "mean_potential": r["m"], "mean_source": r["mean_source"],
            "MNE_q": r["q_mne"], "MNE_amplitude": r["amplitudes"], "MNE_lambda": reg,
            "MNE_index_1based": r["mne_index"] + 1, "MNE_xyz_cm": points[r["mne_index"]], "MNE_direction": r["mne_dir"],
            "MNE_location_error_cm": r["mne_distance"], "MNE_angle_error_deg": r["mne_angle"],
            "SA_index_1based": r["sa_index"] + 1, "SA_xyz_cm": points[r["sa_index"]], "SA_moment": r["q_sa"],
            "SA_direction": r["sa_dir"], "SA_location_error_cm": r["sa_distance"], "SA_angle_error_deg": r["sa_angle"],
            "SA_sse": r["sa_sse"], "SA_history": r["sa_history"],
            "profile_sse": r["profile_sse"], "profile_moments": r["q_profile"],
            "exhaustive_index_1based": r["exact_index"] + 1, "exhaustive_moment": r["q_exact"],
            "exhaustive_sse": r["exact_sse"],
        }
        np.savez_compressed(folder / f"case_{c.key}.npz", **output_data)
        savemat(folder / f"case_{c.key}.mat", output_data, do_compression=True)

    columns = ["case", "true_index", "true_x_cm", "true_y_cm", "true_z_cm", "true_ux", "true_uy", "true_uz",
               "mne_index", "mne_x_cm", "mne_y_cm", "mne_z_cm", "mne_ux", "mne_uy", "mne_uz",
               "mne_location_error_cm", "mne_angle_error_deg", "mne_peak_amplitude", "mne_relative_residual",
               "sa_index", "sa_x_cm", "sa_y_cm", "sa_z_cm", "sa_ux", "sa_uy", "sa_uz",
               "sa_location_error_cm", "sa_angle_error_deg", "sa_sse", "sa_relative_residual",
               "exhaustive_index", "exhaustive_sse", "exhaustive_location_error_cm", "exhaustive_angle_error_deg"]
    table = []
    for rec in records:
        row_data = {"case": rec["case"]}
        for method in ("true", "mne", "sa"):
            row_data[f"{method}_index"] = rec[f"{method}_index_1based"]
            for axis, value in zip("xyz", rec[f"{method}_xyz_cm"]):
                row_data[f"{method}_{axis}_cm"] = value
            for axis, value in zip("xyz", rec[f"{method}_direction"]):
                row_data[f"{method}_u{axis}"] = value
        for key in ("mne_location_error_cm", "mne_angle_error_deg", "mne_peak_amplitude", "mne_relative_residual",
                    "sa_location_error_cm", "sa_angle_error_deg", "sa_sse", "sa_relative_residual"):
            row_data[key] = rec[key]
        row_data.update(exhaustive_index=rec["exact_index_1based"], exhaustive_sse=rec["exact_sse"],
                        exhaustive_location_error_cm=rec["exact_location_error_cm"], exhaustive_angle_error_deg=rec["exact_angle_error_deg"])
        table.append(row_data)
    write_csv(folder / "summary.csv", columns, table)

    elec_rows = []
    elec_columns = ["electrode", "x_cm", "y_cm", "z_cm"] + [f"{r['case'].key}_mean_potential" for r in results]
    for i, name in enumerate(names):
        er = dict(electrode=name, x_cm=electrodes[i, 0], y_cm=electrodes[i, 1], z_cm=electrodes[i, 2])
        er.update({f"{r['case'].key}_mean_potential": r["m"][i] for r in results})
        elec_rows.append(er)
    write_csv(folder / "electrode_means.csv", elec_columns, elec_rows)

    peak_rows = []
    for r in results:
        for n, (p, w) in enumerate(zip(r["peak_indices"], r["window_indices"])):
            peak_rows.append({"case": r["case"].key, "reference_electrode": names[r["reference_index"]],
                              "spike": n + 1, "peak_sample_1based": p + 1,
                              "window_start_1based": w[0] + 1, "window_end_1based": w[-1] + 1,
                              "reference_peak_potential": r["eeg"][r["reference_index"], p],
                              "source_window_mean": float(source[w].mean())})
    write_csv(folder / "spike_peaks.csv", list(peak_rows[0]), peak_rows)

    metadata = {
        "resolution_cm": RESOLUTION, "R_cm": R.tolist(), "Sigma": SIGMA.tolist(), "Lambda": LAMBDA.tolist(),
        "Mu": MU.tolist(), "N_sources": len(points), "n_electrodes": len(names),
        "LocMat_shape": list(loc.shape), "GainMat_shape": list(gain.shape), "GainMat_rank": int(np.linalg.matrix_rank(gain)),
        "grid_min_cm": points.min(axis=0).tolist(), "grid_max_cm": points.max(axis=0).tolist(),
        "max_grid_radius_cm": float(np.max(np.linalg.norm(points, axis=1))),
        "forward_validation_max_abs_error": check_error, "interictal_shape": list(interictal_shape),
        "source_row_1based": row, "source_samples": len(source), "seed": seed,
        "mne_relative_lambda": MNE_RELATIVE_LAMBDA, "mne_lambda": reg,
        "peak_mad_threshold": PEAK_MAD_THRESHOLD, "window_length": 2 * WINDOW_RADIUS + 1,
        "sa_restarts": SA_RESTARTS, "sa_steps_per_restart": SA_STEPS, "source_mean_per_window": [float(source[w].mean()) for w in results[0]["window_indices"]],
        "electrode_names": names.tolist(), "electrode_positions_cm": electrodes.tolist(), "cases": records,
    }
    (folder / "numerical_results.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data")
    parser.add_argument("--out-dir", type=Path, default=ROOT / "report" / "results")
    parser.add_argument("--row", type=int, default=4, help="1-based Interictal row (default 4: four distinct spikes)")
    parser.add_argument("--seed", type=int, default=42, help="Seed for random location and annealing")
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    names, normalized, faces, interictal = load_inputs(args.data_dir)
    if not 1 <= args.row <= len(interictal):
        parser.error(f"--row must be between 1 and {len(interictal)}")
    source = interictal[args.row - 1]

    # (a) Compute grid and G, (b) plot outer electrode positions, (p) put source on grid.
    loc, gain, blocks = forward_model_3shell(RESOLUTION, normalized)
    points = loc.T
    check_error = verify_forward(points, gain, blocks, normalized)
    electrodes = R[-1] * normalized
    cases = make_cases(points, args.seed)
    reg = MNE_RELATIVE_LAMBDA * float(np.trace(gain @ gain.T) / gain.shape[0])
    # A common regularization parameter is used in all comparisons.
    inverses = np.linalg.pinv(blocks, rcond=1e-12)
    tree = cKDTree(points)
    neighbors = [np.array([j for j in js if j != i], dtype=int)
                 for i, js in enumerate(tree.query_ball_point(points, RESOLUTION * 1.01))]
    print(f"Grid N = {len(points)}; LocMat {loc.shape}; GainMat {gain.shape}; lambda = {reg:.8g}")
    print(f"Forward scalar/vector verification: max abs error {check_error:.3e}")
    results = []
    for i, case in enumerate(cases):
        result = solve_case(case, points, blocks, gain, names, source, reg, inverses, neighbors,
                            np.random.default_rng(args.seed + 1000 + i))
        results.append(result)
        print(f"{case.key:9s}: true={points[case.index]}, MNE={points[result['mne_index']]}, "
              f"MNE err={result['mne_distance']:.4f} cm / {result['mne_angle']:.4f} deg; "
              f"SA={points[result['sa_index']]}, SA err={result['sa_distance']:.4f} cm / {result['sa_angle']:.6f} deg; "
              f"spikes={(result['peak_indices'] + 1).tolist()}")
    # Save numerical outputs before rendering, so results never depend on images.
    save_outputs(args.out_dir, loc, gain, blocks, points, names, normalized, faces, source, results,
                 interictal.shape, args.row, args.seed, reg, check_error)
    plot_grid(points, electrodes, names, cases[0], args.out_dir)
    plot_peak_windows(results[0], names, args.out_dir)
    for result in results:
        plot_eeg(result, names, args.out_dir)
        plot_case_maps(result, points, electrodes, faces, names, args.out_dir)
        plot_scalp_3d(result, electrodes, faces, names, args.out_dir)
    plot_comparison(results, args.out_dir)
    plot_sa_history(results, args.out_dir)
    print(f"Saved successfully: {args.out_dir}")


if __name__ == "__main__":
    main()
