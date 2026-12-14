# Shell-and-Tube Heat Exchanger Calculator

I built this Excel calculator to practice shell-and-tube heat exchanger design with the Kern method. Everything is a live formula linked to the yellow input cells, so if I change a flow, a temperature, or the geometry, the whole design updates.

## Files

- `heat_exchanger_calculator.xlsx`: the calculator (Inputs, Calculations, Results, Worked example)
- `validate_hx.py`: a Python script I use to recompute the results and compare them with the workbook

## Method

I used the Kern method (1950):

- Energy balance on both sides, Q = m_dot x cp x dT. The two duties have to agree.
- LMTD for counter-current flow, with the F correction factor for 1 shell pass and 2 tube passes.
- Tube side: Dittus-Boelter with the Seider-Tate viscosity correction.
- Shell side: Kern correlation, with the equivalent diameter for triangular pitch. Valid for 2,000 < Re_s < 1,000,000.
- Wall temperature from the heat-flux-weighted mean of the two bulk temperatures, and wall viscosity from the Andrade equation for water.
- Overall coefficient U_o on the outside area, with fouling and wall resistance in series.
- Pressure drops on both sides, Kern form on the tube side and Kern friction factor on the shell side.

My checks: energy balance within 1%, F at least 0.8, tube velocity 1 to 2 m/s, shell velocity 0.3 to 1.0 m/s, area margin 0 to 10%, tube-side pressure drop under 70 kPa, shell-side under 35 kPa. The limits are inputs, so I can change them.

## Worked example

I cool 4.0 kg/s of hot water from 90 C to 50 C on the shell side with 10.67 kg/s of cooling water from 25 C to 40 C on the tube side. One shell pass, two tube passes, 96 tubes (19.05 mm OD, 16.56 mm ID, 3.66 m long, 25.4 mm triangular pitch), shell ID 0.350 m, 23 segmental baffles at 150 mm spacing, 25% cut.

| Quantity | Value |
|---|---|
| Heat duty Q | 668.6 kW (hot 668.5, cold 668.7) |
| LMTD | 36.07 K |
| F factor | 0.915 |
| Corrected dT_m | 33.02 K |
| h_i (tube) | 5,237 W/m2.K |
| h_o (shell) | 3,221 W/m2.K |
| U_o | 1,010 W/m2.K |
| Required area | 20.04 m2 |
| Available area | 21.03 m2 |
| Area margin | +4.9% |
| Tube velocity | 1.04 m/s |
| Shell velocity | 0.31 m/s |
| Tube pressure drop | 10.3 kPa |
| Shell pressure drop | 6.6 kPa |

All 7 checks pass, so the design is accepted.

Water properties come from Incropera Table A.6 at the bulk mean temperatures (70 C hot side, 32.5 C cold side, interpolated). Fouling resistance is 0.0002 m2.K/W on each side, a TEMA typical value for water. Tube wall conductivity is 45 W/m.K for carbon steel.

Getting the geometry right took a few tries. My first trial was under-surfaced at -1.3% margin, the second was way over at +32.5%, and the final one landed at +4.9%.

## How I use it

1. Change the yellow cells on Inputs.
2. Read the answer on Results, and follow the steps on Calculations.
3. Negative margin means I need more tubes or longer tubes. Margin over 10% means I can take some out.
4. If a velocity or pressure drop check fails, I change the tube count, baffle spacing, or shell diameter.
5. I keep F above 0.8. Below that I would add a second shell pass.

## Limits

- Single-phase only. No condensation or boiling.
- Constant properties at the bulk mean temperature.
- Kern method with 25% segmental baffles and no leakage or bypass correction. Bell-Delaware would be more accurate on the shell side.
- Turbulent flow on both sides (Re_t about 22,500, Re_s about 13,800).
- No mechanical design: no TEMA class, nozzle sizing, or vibration check.
- This is a textbook-style design case. I did not validate it against lab data.

## Cross-check

`validate_hx.py` reads the inputs, recomputes everything in Python, recalculates the workbook with LibreOffice, and compares. All 23 quantities match within 2%, and all 7 design checks pass. Run it with `python3 validate_hx.py`. It needs LibreOffice on PATH.
