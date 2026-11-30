# ECG Signal Patterns and Methods for Detecting Cardiac Abnormalities

**Medical Signal and Image Processing Lab, Experiment 5 (English translation of the lab manual)**

*Note: the Persian manual labels the items of Part 2 with the letters alef, be, pe, te, se, jim, che, he, khe, dal, zal, re, ze, zhe, sin. They are written here as a) to o).*

---

## Introduction: The Electrocardiogram (ECG) Signal

The electrocardiogram (ECG) is a signal recorded from the body surface that reflects the electrical activity of the heart. Recording and interpreting the ECG has a long history, and it is an important part of the clinical evaluation of the state and overall health of the heart. In this experiment, the goal is to design filters for extracting the features and the abnormal rhythms of the ECG.

### 1. Morphology of the ECG beat

A normal heartbeat starts with an electrical discharge from the sinoatrial (SA) node in the right atrium. The electrical activity then spreads over the atria as a wave (at a speed of about 0.5 m/s) and takes about 120 ms to reach the atrioventricular (AV) node. Under normal conditions, the AV node is the only electrical connection between the ventricles and the atria. In addition, the conduction speed through the AV node is markedly slower (about 0.05 m/s), so there appears to be a brief pause of about 80 ms in the AV node (which lets the atria finish their contraction before the ventricular activity begins), during which the ECG is at its own zero potential (isoelectric). The wave then emerges on the other side of the AV node and spreads quickly through all the inner parts of the ventricle through the His-Purkinje system at 2 to 4 m/s. The overall activation of the ventricular muscle takes about 100 ms. The stated time intervals can vary by 10 to 30 percent with age, activity level and sex. The timing of these ECG-related activities also depends on the location and region of observation.

The waveform of an ECG signal associated with one heartbeat cycle consists of three distinct temporal waveforms: the P wave, the QRS complex and the T wave. The P wave results from the electrical excitation of the two atria, and its amplitude range is approximately 0.15 mV. The QRS complex is the electrical excitation of the two ventricles, and its peak amplitude is approximately 1.5 mV. The T wave results from the repolarization of the ventricles; its amplitude range is approximately 0.1 to 0.5 mV, and it ends about 350 to 450 ms after the beginning of the QRS complex. The region between the QRS complex and the T wave is called the ST segment; it is a quiet interval between ventricular depolarization and repolarization and is isoelectric under normal conditions. Algorithms that detect ECG beats generally concentrate on detecting the QRS complex, because of its short duration and relatively high amplitude.

Although most of the useful clinical information of the ECG lies in the frequency range of 0.5 to 50 Hz, the bandwidth of the ECG is not defined rigidly, because the transient waveforms that make up the ECG change in amplitude and duration with the heart rate. Therefore, although there are relatively clear clinical interpretations of the ECG components and of the features extracted from it, designing a suitable filter that preserves the amplitude and phase information of the ECG is very important.

### 2. Noise

Noise is a serious problem for ECG analysis. Fortunately, the SNR of the ECG at rest is usually high. During activity, however, low-frequency noise components (< 15 Hz) caused by electrode movement and high-frequency noise components (> 15 Hz) caused by muscle activity are present to a serious degree. In addition, single-frequency noise at 50 Hz (or 60 Hz in some countries) and its harmonics may exist because of mains power-line noise.

### 3. Arrhythmias

All normal beats begin with an electrical discharge in the tissue pacemakers of the SA node. A sequence of normal beats is called normal sinus rhythm. The term arrhythmia refers to an irregularity in the rhythm of the heartbeat. Most arrhythmias are related to electrical instability and, consequently, abnormal mechanical activity of the heart. Arrhythmias are generally classified according to the origin of the abnormal cardiac activity. Although all normal beats originate from the SA node, abnormal beats can originate from the atria, the ventricles and the atrioventricular node. Arrhythmias can include isolated abnormal beats, a sequence of abnormal beats mixed with normal beats, or a sequence of abnormal beats. Clinically, the severity of an arrhythmia depends on the degree to which it interferes with the heart's ability to circulate oxygenated blood to itself and to the rest of the body. Isolated abnormal beats usually do not interfere with the function of the heart, although they indicate an underlying pathology in the cardiac tissue. Rhythms in which abnormal beats dominate are usually problematic. Many of them can be treated with medication, whereas severe arrhythmias are fatal if not treated immediately.

Arrhythmias are generally caused by ectopic foci (non-pacemaker cells that act as pacemaker sites) or by a mechanism called reentry. Reentry arises from a loop of conduction pathway that usually includes an area of blocked conduction and an area of slow propagation, so that when the action potential reaches the point of origin it finds tissue that is excitable, and the oscillation around the loop can occur one or more times. Reentry can occur in a small local area or, for example, between the atria and the ventricles (global reentry).

In the analysis of arrhythmia, the distinction between atrial and ventricular arrhythmia is important. While the former can lead to bothersome symptoms such as palpitations, angina, fatigue and reduced tolerance of physical activity, ventricular arrhythmias are life-threatening.

- Atrial flutter (AFL) is thought to arise from a reentrant rhythm in the right or left atrium. A premature electrical impulse is generated in the atria, and then differences in the properties of the tissue create a loop of reentry that travels along the atrium.
- In atrial fibrillation (AFib), the regular impulses produced by the SA node are swamped by rapid, random electrical discharges produced by larger regions of atrial tissue. AFL can be distinguished from AFib by the fact that AFL is a more organized electrical circuit that produces distinctive sawtooth waves in the ECG. The AFL rate is usually 300 bpm with 2:1 AV conduction (two P waves for each QRS complex), which results in a ventricular response rate of 150 bpm (see Figures 1 and 2).
- Two dangerous arrhythmias are ventricular flutter (VFL) and ventricular fibrillation (VFib). The most probable mechanism of these arrhythmias is reentry, although the exact underlying mechanism is debated (Ideker and Rogers, 2006). In VFL, the ventricles contract at a high rate that leaves no time for them to fill with blood, so there is practically no cardiac output (see Figure 3). Untreated VFL almost always leads to VFib.
- In VFib, the irregular contraction of the heart muscle prevents coordinated pumping of the heart and results in no cardiac output (see Figure 4). VFib is an emergency condition that needs treatment with an electric shock to return the heart to normal sinus rhythm.

*Figure 1: Atrial flutter. The P waves occur in a rapid sequence and each is identical to the following ones.*

*Figure 2: Atrial fibrillation. Note the irregular atrial rhythm (the timing of the P waves). In this case there is a rapid ventricular response (about 150 per minute), and nonspecific ST-T changes can also be seen.*

*Figure 3: Ventricular flutter. Note the appearance of the smooth sinusoidal wave.*

*Figure 4: Ventricular flutter almost always turns into ventricular fibrillation (as shown here) and requires cardiopulmonary resuscitation and defibrillation. VFib appears as irregular contraction in the ventricles.*

### 4. Automatic arrhythmia detection

Much effort has been made to develop automatic arrhythmia detection systems for monitoring hospital patients. In such systems, the ECG signal is acquired from the patient by surface electrodes, amplified, filtered (low-pass) and, before processing, digitized (quantized in amplitude). Many signal processing techniques have been studied for reducing noise and for identifying the relevant features of digital ECG signals. The output of the system is usually a rhythm diagnosis that is recorded or displayed on the monitor. In addition, for rhythms that need immediate attention, an alarm is generally generated. Although the diagnosis of ventricular flutter or ventricular fibrillation should sound the alarm, it is important to minimize the false alarms produced by such systems. Experience has shown that automatic arrhythmia detectors with a high false-alarm rate are usually disabled or ignored by hospital staff.

In the first part of this lab we design digital filters for limiting the frequency content of the signal. In the second part, we design, run and test a system for detecting ventricular flutter and ventricular fibrillation against normal sinus rhythms.

### References

- Clifford, G.D. *ECG Statistics, Noise, Artifacts, and Missing Data*, in *Advanced Methods and Tools for ECG Data Analysis*, Artech House, October 2006.
- Dubin, D. *Rapid Interpretation of EKGs*. Cover Publishing Co., Tampa, 1973.
- Klabunde, R.E. *Cardiovascular Physiology Concepts*. http://www.cvphysiology.com/Arrhythmias/A008c.htm
- Nathanson, L.A., McClennen, S., Safran, C., Goldberger, A.L. *ECG Wave-Maven: Self-Assessment Program for Students and Clinicians*. http://ecg.bidmc.harvard.edu/maven/
- Ideker, R.E., and Rogers, J.M. Human ventricular fibrillation: wandering wavelets, mother rotors, or both? *Circulation* 2006;114:530-532.
- Reisner, A., Clifford, G.D., Mark, R.G. *The Physiological Basis of the Electrocardiogram*, in *Advanced Methods and Tools for ECG Data Analysis*, Artech House, October 2006.
- Ripley, K. and Murray, A., eds. *Introduction to Automated Arrhythmia Detection*. IEEE Computer Society Press, Los Alamitos, 1980.

---

## Part 1: Frequency Limiting of the Signal / Noise Reduction

The first data you will process were recorded from a healthy volunteer. The signal was amplified with a gain of 1000, filtered to include the frequencies between 0.1 Hz and 100 Hz, then sampled at 250 Hz and quantized to 16 bits with V = 5 V. During the first four minutes of the recording, the subject was lying down and still. In the last minute, the subject periodically contracts the chest muscles so that noise is added to the recorded signal.

The data are stored in `normal.mat`. The data matrix consists of two columns: a vector of time samples (in seconds) and a vector of the recorded ECG signal (in volts).

a) Consider a typical 5 to 10 second segment of the clean ECG data and examine its frequency content using the `pwelch` function. Also select a 5 to 10 second segment of the noisy data and examine its frequency content as well. Plotting the power spectrum in decibels may help. Note how the frequency content of the noisy signal differs from that of the clean signal.

b) Design a band-pass filter to limit the frequency content of the signal. The filter must remove baseline fluctuations and reduce high-frequency noise. Choose the cutoff frequencies by observing the power spectrum, to determine the lower and upper cutoffs that preserve most of the energy in the signal (do not count the energy of the baseline noise as signal energy). There is no need to design filters with very sharp transition bands. In particular, be flexible in choosing the lower cutoff frequency of your filter.

   Compute the frequency response of your band-pass filter. Plot the impulse response of the filter and its frequency response (in decibels versus hertz).

c) Show the performance of the designed filter by filtering the clean and noisy parts (each 5 to 10 seconds) of the ECG data. How much noise does your filter remove?

**Notes and guidelines:**

- Make sure that all plot axes are labeled appropriately with variables and units, for example time (seconds).
- To display the impulse response of the filter, use `stem` instead of `plot`.
- When looking at the frequency response of a filter, plot the amplitude in decibels as a function of hertz.

---

## Part 2: Detecting Ventricular Arrhythmias

In this part of the experiment, you will design a system for detecting ventricular arrhythmias. The abnormal ECG segments we use are taken from the MIT-BIH Malignant Ventricular Arrhythmia Database. Each file contains a 5-minute data segment from a different patient. The signals were sampled at 250 Hz and quantized to 12 bits.

a) To design your system, you must first determine criteria for distinguishing normal ECG from ventricular flutter/fibrillation. Choose one or more of the data files listed below, read them with the `load` function in MATLAB, and examine the ECG signals (the first two files of the list are probably the simplest to start with). Each abnormal ECG segment contains a part for which the patient is "normal". Choose two or three pairs of data segments, where each pair contains a "normal" rhythm for that patient and a segment in which ventricular arrhythmia occurs. Analyze the frequency content of all the segments using `pwelch` and compare the normal and arrhythmia segments. Use your observations to propose a criterion for detecting ventricular arrhythmias from normal rhythms.

**ECG data list:**

```
n_422.mat - episode of ventricular fibrillation
n_424.mat - episode of ventricular fibrillation
n_426.mat - ventricular fibrillation and low frequency noise
n_429.mat - ventricular flutter (2 episodes) and ventricular tachycardia
n_430.mat - ventricular flutter and ventricular fibrillation
n_421.mat - normal sinus rhythm with noise
n_423.mat - atrial fibrillation and noise
```

*Note: the ECG data of each patient are stored in a `.mat` file, and the description and interpretation of the beats of each record are stored in the `.txt` file with the corresponding number.*

b) How do the ventricular arrhythmia segments differ from the normal segments in both the time and frequency domains? (Include the corresponding plots.)

c) For each of the given signals, we want to determine the label provided by the expert for different time windows and use it as the true label (gold standard) in evaluating the methods. For this purpose, we consider windows of length 10 seconds with 50% overlap (5 seconds) (`new_win`) (for each given signal, the length of the vector of true labels will be 59). To determine the labels, we use the `.txt` file corresponding to each record: the intervals specified in the file are taken with their corresponding labels; the beginning and end of each window (`new_win(1)` and `new_win(end)`) are determined, and if both lie in one interval, the corresponding label is assigned to that window. Do this for the first record (`n_422.mat`) and determine the label of each window. Also save the final sample number of each window. For example, you can assign the labels for the first record as follows:

```
1: Normal
2: VFIB
3: VT
4: Noise
0: None
```

If part of a window belongs to one state or abnormality and part of it belongs to another abnormality or state, assign the label 0 to it.

d) For the signal `n_422`, only the detection of VFIB windows against Normal windows matters to us. We first want to examine the performance of the frequency features in classifying these two types of windows. From among the different frequency features, choose a few and compute them for all windows of the data. You can use the following commands (`bandpower` (considering different frequency ranges / using the results of part (b)), `meanfreq`, `medfreq`, ...).

e) For each of the features computed in part (d), plot the histogram of the feature (the `hist` command) for the two classes VFIB and Normal and compare them. Can the two classes be separated using these features? For each feature, choose a threshold for classifying the two classes.

f) Based on the results of part (e), choose two effective features and, for each one, complete the function `va_detect.m` and obtain the vector `alarm` (the detection output of the feature under examination). The windowing in the function `va_detect.m` is similar to the windowing performed in part (c), so the vector `alarm` has a length similar to the vector of true labels of part (c).

g) For each of the features of part (f), form the two-class confusion matrix (considering VFIB as positive and Normal as negative) and compute the Accuracy, Sensitivity and Specificity measures. For the windows that have a label other than Normal and VFIB, what detection was made?

h) In this part we want to examine the performance of morphological (shape-time) and statistical features in classifying VFIB and normal windows. From among the different morphological and statistical features, choose a few and compute them for all windows of the data. You can use the following features:

   - Maximum amplitude (`max`)
   - Minimum amplitude (`min`)
   - Peak-to-peak
   - Using the `findpeaks` command to determine the local maximum and minimum points and using it to determine the mean amplitude of the R peaks
   - Number of zero crossings
   - Variance of the amplitudes (`var`)

i) For each of the features computed in part (h), plot the histogram of the feature (the `hist` command) for the two classes VFIB and Normal and compare them. Can the two classes be separated using this feature (these features)? For each feature, choose a threshold for classifying the two classes.

j) Based on the results of part (i), choose two features and, for each one, complete the function `va_detect.m` and obtain the vector `alarm` (the detection output of the feature under examination).

k) For each of the features of part (j), form the two-class confusion matrix (considering VFIB as positive and Normal as negative) and compute the Accuracy, Sensitivity and Specificity measures. For the windows that have a label other than Normal and VFIB, what detection was made?

l) Repeat parts (c) to (k) on the second record (`n_424.mat`).

m) Compare the best detector obtained for the first record with the best detector obtained for the second record.

n) Apply the best detector obtained for the first record to the second record and examine the result. Do the same with the best detector obtained for the second record, and apply it to the first record.

o) From among the designed detectors, choose one detector as the best detector, apply it to at least one other of the signals, and examine the results. In particular, the last two files give you the opportunity to see whether your system produces a false alarm when there is a lot of noise but no ventricular arrhythmia. Does your detector produce false alarms, missed detections, or both? Under what conditions is your detector most prone to error?
