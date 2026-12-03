# EEG Brain Source Localization

**Medical Signal and Image Processing Lab, Experiment 6 (English translation of the lab manual)**

*Note: The Persian manual labels the items with the letters alef, be, pe, te, se, jim, che, he, khe, dal. They are written here as (a) to (i) plus (Bonus).*

---

## Introduction and Head Model Setup

In this experiment, we solve the brain source localization problem using a three-shell concentric spherical head model:

- **Three-shell spherical head model:** Radii of the three shells are 8, 8.5, and 9.2 cm from inside to outside.
- **Electrode positions:** Given in `ElecPosXYZ.mat` as normalized unit vectors; each vector must be multiplied by the outer head radius (9.2 cm) to determine the exact 3-D coordinates of the 21 electrodes.
- **Candidate dipole grid:** Dipole locations are defined volumetrically inside and on the upper hemisphere (inner shell) with a chosen spatial resolution (distance between adjacent grid points).
- **Supplied MATLAB routines:**
  - `ForwardModel_3shell.m`: Computes the candidate dipole grid (`LocMat`) and the lead-field / gain matrix (`GainMat`) for arbitrary dipole orientations, given the desired grid resolution and `ModelParams` (called in `Main.m`).
  - `Display_Potential_3D.m`: Displays the interpolated EEG potential distribution across the scalp surface given the head radius and the potential vector at the 21 electrodes.

---

## Tasks

- **(a)** Using a grid resolution of 1 cm and `ForwardModel_3shell.m`, generate all possible dipole locations, plot them in 3-D space (e.g., with `scatter3`), and compute and save the lead-field (gain) matrix.
- **(b)** On the figure from part (a), plot the 21 electrode positions and label each electrode next to its marker.
- **(c)** Select a random grid location for a single dipole with a radial orientation, and mark the dipole position on the figure from part (b).
- **(d)** Assign an interictal epileptic spike time course corresponding to one row of `Interictal.mat` to the selected dipole. Using the dipole orientation and the gain matrix, compute the generated potential at all 21 electrodes and plot all electrode potentials over time with each electrode's label beside its trace.
- **(e)** Identify the positive peak occurrence times of all spikes across the electrodes, extract a 7-sample window centered on each spike peak, and compute the mean potential of every electrode across all windows. Save this 21-element vector and display the potential distribution across the scalp as a color map using `Display_Potential_3D.m`.
- **(f)** Apply the Minimum Norm Estimate (MNE) algorithm to the mean electrode potentials to solve the inverse problem.
- **(g)** Estimate the dipole source location by computing the estimated dipole moment norm at each grid point and selecting the dipole with the largest amplitude; also determine the estimated dipole unit orientation.
- **(h)** Using the results of part (g), compute the localization error and orientation error of the estimated dipole.
- **(i)** Repeat parts (d) through (h) while varying the dipole location and orientation from part (c), and compare the results. Consider at least three scenarios:
  1. A dipole on the central cortex surface (inner shell),
  2. A dipole on the temporal cortex surface, and
  3. A deep dipole inside the brain volume.
- **(Bonus)** Solve the inverse problem using a parametric model assuming a single active dipole. Treat the dipole location index as one discrete unknown and the three dipole moment components along the x, y, and z axes as three continuous unknowns. Using a search algorithm such as simulated annealing or a genetic algorithm, estimate the dipole location and orientation by minimizing the cost function ||m - Gq||_2^2, and repeat parts (h) and (i).
