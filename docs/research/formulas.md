# Key Mathematical Formulas in PsyNexus

Here are three of the most important mathematical formulas utilized in this project, based on the framework's architecture and digital signal processing methods.

### 1. The Multimodal Weighted Fusion Formula
This is the core decision-engine formula that calculates the final mental wellness risk score (S_final) by aggregating the individual risk scores from text, facial micro-emotions, and acoustic features based on their clinical significance.

```text
S_final = (S_text * W_text) + (S_emotion * W_emotion) + (S_voice * W_voice)
```

**Where:**
*   **S** represents the risk score (0-100) for each modality.
*   **W_text** = 0.40 (40% weight for semantic cognitive context)
*   **W_emotion** = 0.30 (30% weight for facial micro-expressions)
*   **W_voice** = 0.30 (30% weight for acoustic tone and pitch)

### 2. Root Mean Square (RMS) Energy Formula
Used in the **Acoustic Voice Analysis** module to measure the loudness and energy of the user's voice, which acts as a biomarker for physiological arousal or lethargy. 

For an audio signal consisting of N samples, where x_n represents the amplitude of the signal at sample n, the RMS energy is calculated as:

```text
RMS = √ [ (1/N) * Σ |x_n|^2 ]   (for n=1 to N)
```

### 3. Zero-Crossing Rate (ZCR) Formula
Another critical acoustic feature extracted by the system to measure the noisiness or stress in the user's speech. It calculates the rate at which the audio signal changes its sign (crosses the zero axis from positive to negative or vice versa).

For a discrete-time audio signal x[n] of length T, the Zero-Crossing Rate is defined as:

```text
ZCR = (1 / 2T) * Σ | sgn(x[n]) - sgn(x[n-1]) |   (for n=1 to T)
```

**Where the sign function (sgn) is defined as:**
*   sgn(x) = 1 if x ≥ 0
*   sgn(x) = -1 if x < 0
