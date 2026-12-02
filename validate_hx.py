"""Independent Python cross-check of heat_exchanger_calculator.xlsx (Kern method).

Reads the inputs straight from the workbook's Inputs sheet, recomputes every
key result from first principles in Python, recalculates the workbook with
LibreOffice, and compares each Excel value against the Python reference.
Prints PASS/FAIL per check (tolerance 2% relative, except where noted).

Usage:  python3 validate_hx.py [path/to/heat_exchanger_calculator.xlsx]
"""
import math
import os
import subprocess
import sys
import tempfile

import openpyxl

XLSX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "heat_exchanger_calculator.xlsx")

# ------------------------------------------------------------------ inputs
wb_in = openpyxl.load_workbook(XLSX, data_only=True)
inp = wb_in["Inputs"]

def iv(cell):
    return inp[cell].value

m_h, Th_in, Th_out = iv("B5"), iv("B6"), iv("B7")
cp_h, rho_h, mu_h, k_h, Pr_h = iv("B9"), iv("B10"), iv("B11"), iv("B12"), iv("B13")
m_c, Tc_in, Tc_out = iv("B16"), iv("B17"), iv("B18")
cp_c, rho_c, mu_c, k_c, Pr_c = iv("B20"), iv("B21"), iv("B22"), iv("B23"), iv("B24")
Rf_i, Rf_o = iv("B27"), iv("B28")
d_o, d_i, L = iv("B31"), iv("B32"), iv("B33")
pitch, Np, Nt = iv("B34"), iv("B36"), iv("B37")
Ds, B, k_w = iv("B38"), iv("B39"), iv("B41")

# ------------------------------------------------------- Python reference
def mu_water_andrade(T_C):
    T = T_C + 273.15
    return 2.414e-5 * 10 ** (247.8 / (T - 140.0))

def F_1_2(R, P):
    s = math.sqrt(R * R + 1.0)
    num = s * math.log((1 - P) / (1 - R * P))
    den = (R - 1) * math.log((2 - P * (R + 1 - s)) / (2 - P * (R + 1 + s)))
    return num / den

Qh = m_h * cp_h * (Th_in - Th_out)
Qc = m_c * cp_c * (Tc_out - Tc_in)
Q = (Qh + Qc) / 2
Qbal = abs(Qh - Qc) / Q
dT1 = Th_in - Tc_out
dT2 = Th_out - Tc_in
LMTD = (dT1 - dT2) / math.log(dT1 / dT2)
R = (Th_in - Th_out) / (Tc_out - Tc_in)
P = (Tc_out - Tc_in) / (Th_in - Tc_in)
F = F_1_2(R, P)
dTm = F * LMTD

# tube side (cold water, heated)
At = (Nt / Np) * math.pi * d_i ** 2 / 4
vt = (m_c / rho_c) / At
Gt = rho_c * vt
Ret = Gt * d_i / mu_c
Nu_t0 = 0.023 * Ret ** 0.8 * Pr_c ** 0.4
hi0 = Nu_t0 * k_c / d_i

# shell side (hot water)
As = Ds * B * (pitch - d_o) / pitch
Gs = m_h / As
vs = Gs / rho_h
De = 4 * (0.433 * pitch ** 2 - math.pi * d_o ** 2 / 8) / (math.pi * d_o / 2)
Res = Gs * De / mu_h
Nu_s0 = 0.36 * Res ** 0.55 * Pr_h ** (1 / 3)
ho0 = Nu_s0 * k_h / De

# wall temperature (flux-weighted, uncorrected coefficients), then corrections
Tc_bulk = (Tc_in + Tc_out) / 2
Th_bulk = (Th_in + Th_out) / 2
Tw = (hi0 * (d_i / d_o) * Tc_bulk + ho0 * Th_bulk) / (hi0 * (d_i / d_o) + ho0)
mu_w = mu_water_andrade(Tw)
phi_t = (mu_c / mu_w) ** 0.14
phi_s = (mu_h / mu_w) ** 0.14
hi = hi0 * phi_t
ho = ho0 * phi_s

invU = (1 / ho + Rf_o + d_o * math.log(d_o / d_i) / (2 * k_w)
        + Rf_i * (d_o / d_i) + (1 / hi) * (d_o / d_i))
Uo = 1 / invU
Areq = Q / (Uo * dTm)
Aavail = Nt * math.pi * d_o * L
margin = (Aavail - Areq) / Areq

ft = (1.58 * math.log(Ret) - 3.28) ** -2
dpt = (4 * ft * (L / d_i) + 4) * Np * rho_c * vt ** 2 / 2
fs = math.exp(0.576 - 0.19 * math.log(Res))
Nb = round(L / B) - 1
dps = fs * Gs ** 2 * (Nb + 1) * Ds / (2 * rho_h * De * phi_s)

ref = {
    "Heat duty, hot side": Qh,
    "Heat duty, cold side": Qc,
    "Energy-balance difference": Qbal,
    "Design heat duty (mean)": Q,
    "Log mean temperature difference": LMTD,
    "LMTD correction factor, 1 shell / 2 tube passes": F,
    "Corrected mean temperature difference": dTm,
    "Tube-side velocity": vt,
    "Tube-side Reynolds number": Ret,
    "Tube-side coefficient (corrected)": hi,
    "Shell-side velocity": vs,
    "Shell-side Reynolds number": Res,
    "Shell-side coefficient (corrected)": ho,
    "Tube wall temperature": Tw,
    "Viscosity at wall temperature": mu_w,
    "Shell-side equivalent diameter (triangular pitch)": De,
    "Overall coefficient, outside-area basis": Uo,
    "Required heat-transfer area": Areq,
    "Available heat-transfer area": Aavail,
    "Area margin": margin,
    "Number of baffles": Nb,
    "Tube-side pressure drop": dpt,
    "Shell-side pressure drop": dps,
}

# ------------------------------------------- recalculate workbook (LibreOffice)
tmpdir = tempfile.mkdtemp(prefix="hx_recalc_")
profile = os.path.join(tmpdir, "lo_profile")
cmd = ["soffice", "--headless", "--norestore",
       "-env:UserInstallation=file://" + profile,
       "--convert-to", "xlsx", "--outdir", tmpdir, XLSX]
r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
recalc = os.path.join(tmpdir, os.path.basename(XLSX))
if r.returncode != 0 or not os.path.exists(recalc):
    print("ERROR: LibreOffice recalculation failed")
    print(r.stdout)
    print(r.stderr)
    sys.exit(1)

wb_xl = openpyxl.load_workbook(recalc, data_only=True)
calc = wb_xl["Calculations"]
xl = {}
for row in calc.iter_rows(min_row=1, max_row=calc.max_row):
    label = row[1].value
    if isinstance(label, str) and label in ref:
        xl[label] = row[3].value

# ------------------------------------------------------------------- compare
REL_TOL = 0.02
ABS_TOL = {  # for small ratios where a relative tolerance is meaningless
    "Energy-balance difference": 0.001,
    "Area margin": 0.003,
}
print(f"{'Quantity':55s} {'Excel':>14s} {'Python':>14s} {'diff':>8s}  result")
print("-" * 100)
npass = nfail = 0
for label, py in ref.items():
    xv = xl.get(label)
    if xv is None:
        print(f"{label:55s} {'MISSING':>14s} {py:14.4g} {'':>8s}  FAIL (not found)")
        nfail += 1
        continue
    if label in ABS_TOL:
        diff = abs(xv - py)
        ok = diff <= ABS_TOL[label]
        diff_s = f"{diff:.4f}"
    else:
        diff = (xv - py) / py if py else (xv - py)
        ok = abs(diff) <= REL_TOL
        diff_s = f"{diff * 100:+.2f}%"
    print(f"{label:55s} {xv:14.4g} {py:14.4g} {diff_s:>8s}  {'PASS' if ok else 'FAIL'}")
    if ok:
        npass += 1
    else:
        nfail += 1

# check flags and verdict straight from the recalculated sheet
print("-" * 100)
for row in calc.iter_rows(min_row=1, max_row=calc.max_row):
    label = row[1].value
    if isinstance(label, str) and label.startswith("Check:"):
        print(f"{label:55s} {'':>14s} {'':>14s} {'':>8s}  {row[6].value}")
verdict = None
for row in calc.iter_rows(min_row=1, max_row=calc.max_row):
    if row[1].value == "VERDICT":
        verdict = row[6].value
print(f"{'Verdict':55s} {'':>14s} {'':>14s} {'':>8s}  {verdict}")

print("-" * 100)
print(f"{npass} passed, {nfail} failed (tolerance 2% relative; "
      "energy balance 0.1 pp, area margin 0.3 pp absolute)")
if nfail == 0 and verdict == "DESIGN ACCEPTED":
    print("ALL CHECKS PASSED — Excel and Python agree, design accepted.")
    sys.exit(0)
sys.exit(1)
