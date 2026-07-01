# Pressure Estimation Algorithm

## Algorithm 1. Pressure estimation using inverse distance weighted (IDW) interpolation

**Input:** Measured pyroxene composition (pyroxene type, temperature, X,
Y) and a thermodynamically modelled reference dataset containing
pressure, temperature, and transformed coordinates (X, Y).

1.  Select reference compositions corresponding to the same pyroxene
    type (orthopyroxene, pigeonite, or augite).

2.  Normalize the temperature, X, and Y coordinates.

3.  Calculate the Euclidean distance between the measured composition
    and every reference composition in normalized three-dimensional
    (T--X--Y) space.

4.  Identify the eight nearest reference compositions.

5.  Compute inverse-distance weights:

    `w_i = 1 / (d_i + ε)`

6.  Estimate pressure using IDW interpolation:

    `P_est = Σ(w_i P_i) / Σ(w_i)`

7.  Estimate uncertainty as the weighted standard deviation of the
    neighbouring pressure values.

8.  Calculate a relative confidence level from the proximity of the
    nearest reference compositions.

**Output:** Estimated pressure, associated uncertainty, and relative
confidence level.
