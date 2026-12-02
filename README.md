# Shell-and-Tube Heat Exchanger Design Calculator — Kern Method

An Excel design calculator for a single-phase shell-and-tube heat exchanger,
built with the Kern method. Every result is a live Excel formula linked to the
yellow input cells: change a flow, a temperature, a property or the geometry
and the whole design updates.

## Files

| File | What it is |
|---|---|
| `heat_exchanger_calculator.xlsx` | The calculator (Inputs, Calculations, Results, Worked example) |
| `validate_hx.py` | Independent Python recomputation of every key result, compared against the recalculated workbook |
| `README.md` | This file |

## Method (Kern, 1950)

- **Energy balance:** Q = m_dot × cp × ΔT on each side; the two duties must agree
  (worked example: 0.03% difference).
- **LMTD** for counter-current flow, with the Bowman–Mueller–Nagle **F correction
  factor** for 1 shell pass / 2 tube passes.
- **Tube side:** Dittus–Boelter, Nu = 0.023 Re^0.8 Pr^0.4 (heating), with the
  Seider–Tate viscosity correction (mu / mu_w)^0.14.
- **Shell side:** Kern correlation, Nu = 0.36 Re^0.55 Pr^(1/3), with the same
  viscosity correction. Equivalent diameter for triangular pitch from the unit
  cell: De = 4 × (0.433 p_t² − π d_o²/8) / (π d_o/2). Crossflow area
  A_s = D_s × B × (p_t − d_o) / p_t. Valid for 2×10³ < Re_s < 10⁶.
- **Wall temperature** is the heat-flux-weighted mean of the two bulk
  temperatures (from the uncorrected coefficients); mu_w comes from the Andrade
  equation for water, mu_w = 2.414×10⁻⁵ · 10^(247.8/(T−140)) Pa·s, T in K.
- **Overall coefficient** on outside area, resistance in series:
  1/U_o = 1/h_o + R_f,o + d_o ln(d_o/d_i)/(2 k_w) + R_f,i (d_o/d_i) + (1/h_i)(d_o/d_i).
- **Pressure drops:** tube side, Kern form Δp_t = [4 f_t (L/d_i) + 4] N_p (rho v²/2)
  with the Petukhov friction factor f_t = (1.58 ln Re_t − 3.28)^−2; shell side,
  Δp_s = f_s G_s² (N_b+1) D_s / (2 rho_s D_e phi_s) with Kern's
  f_s = exp(0.576 − 0.19 ln Re_s), valid 400 < Re_s < 10⁶.
- **Checks:** energy balance ≤ 1%, F ≥ 0.8, tube-side velocity 1–2 m/s,
  shell-side velocity 0.3–1.0 m/s, area margin 0–10%, tube-side Δp ≤ 70 kPa,
  shell-side Δp ≤ 35 kPa. All limits are inputs on the Inputs sheet.

## Worked example

Cooling 4.0 kg/s of hot water from 90 °C to 50 °C (shell side) with 10.67 kg/s
of cooling water from 25 °C to 40 °C (tube side). One shell pass, two tube
passes, 96 tubes (19.05 mm OD × 16.56 mm ID × 3.66 m, 25.4 mm triangular
pitch), shell ID 0.350 m, 23 segmental baffles at 150 mm spacing, 25% cut.

| Quantity | Value |
|---|---|
| Heat duty Q | 668.6 kW (hot 668.5, cold 668.7; 0.03% apart) |
| LMTD | 36.07 K |
| F (1 shell / 2 tube passes) | 0.915 |
| Corrected ΔT_m | 33.02 K |
| Tube-side coefficient h_i | 5,237 W/m²·K |
| Shell-side coefficient h_o | 3,221 W/m²·K |
| Overall coefficient U_o | 1,010 W/m²·K |
| Required area | 20.04 m² |
| Available area | 21.03 m² |
| Area margin | +4.9% |
| Tube-side velocity | 1.04 m/s |
| Shell-side velocity | 0.31 m/s |
| Tube-side pressure drop | 10.3 kPa |
| Shell-side pressure drop | 6.6 kPa |
| Verdict | DESIGN ACCEPTED (all 7 checks pass) |

### Where every property value comes from

Hot-water properties at the 70 °C bulk mean and cold-water properties at the
32.5 °C bulk mean are from Incropera, *Fundamentals of Heat and Mass
Transfer*, Table A.6 (water, 1 atm). Cold-water values are linearly
interpolated between the 30 °C and 35 °C rows. Fouling resistances
(0.0002 m²·K/W each side) are TEMA typical values for water. Tube wall
conductivity 45 W/m·K is the standard carbon-steel value. The cooling-water
flow (10.67 kg/s) is set from the energy balance so the two duties agree.

### How the geometry was reached

- Trial 1: 3.00 m tubes, 124 tubes, baffle spacing 0.20 m → margin −1.3%
  (under-surfaced, rejected).
- Trial 2: 4.88 m tubes, 96 tubes, baffle spacing 0.20 m → margin +32.5%
  (grossly over-surfaced, rejected).
- Trial 3: 3.66 m tubes, 100 tubes, baffle spacing 0.15 m → margin +8.3%.
- Final: 3.66 m tubes, 96 tubes, shell ID 0.350 m, baffle spacing 0.15 m →
  margin +4.9%, all checks pass.

## How to use

1. Change any yellow cell on **Inputs** (flows, temperatures, properties,
   geometry, design limits).
2. Read the design on **Results**; follow the step-by-step numbers on
   **Calculations**.
3. If the area margin is negative, add tubes or length; if it is above 10%,
   remove tubes or shorten the tubes.
4. If a velocity or pressure-drop check fails, change the tube count
   (tube side) or the baffle spacing / shell diameter (shell side).
5. Keep F above 0.8; below that, add a second shell pass or change the
   temperatures.

## Assumptions and limits

- Single-phase flow on both sides; no condensation, boiling or phase change.
- Constant properties evaluated at the bulk mean temperature of each stream.
- Kern method: 25% segmental baffles, uniform baffle spacing, no leakage or
  bypass correction. Bell–Delaware would refine the shell-side coefficient and
  pressure drop.
- Fully developed turbulent flow in the tubes (Re_t ≈ 22,500) and on the shell
  side (Re_s ≈ 13,800); the correlations apply in these ranges.
- Fouling resistances are TEMA typical values, not measured values.
- No mechanical design: no TEMA class, no nozzle sizing, no vibration check,
  no materials selection beyond the carbon-steel tube wall conductivity.
- This is a design calculation with a textbook-style case, not a laboratory
  validation. No experimental data was used.

## Cross-check

`validate_hx.py` reads the inputs from the workbook, recomputes every key
result independently in Python, recalculates the workbook with LibreOffice,
and compares. Result, 2026-12-01:

- **23 of 23 quantities PASS** at 2% relative tolerance (energy-balance
  difference and area margin checked on absolute tolerances of 0.1 and
  0.3 percentage points). Every difference is 0.00% — the Excel formulas and
  the Python recomputation agree exactly.
- All 7 design checks PASS; workbook verdict: **DESIGN ACCEPTED**.

Run it with `python3 validate_hx.py` (optional path argument for the .xlsx).
It needs LibreOffice (`soffice`) on PATH for the recalculation step.
