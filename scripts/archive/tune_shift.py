"""Подбор равномерного volume shift под плотность при Psat."""
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pvtp_adapter import PVTpAdapter

PVI = r"C:\Temp\adapted_model.pvi"   # поправьте, если переносили
TEMP_F = 228.2                        # 109 C
PSI = 14.503773773
RHO_TARGET = 317.876                  # кг/м3, лаборатория
PSAT_TARGET = 484.549

def run_cce(adapter):
    rows, _ = adapter.run_cce_auto(
        min_temp=TEMP_F, max_temp=TEMP_F, num_temps=1,
        min_press=100*PSI, max_press=700*PSI, num_press=25,
    )
    return pd.DataFrame(rows)

def rho_at_psat(df):
    """Плотность однофазной системы при Psat: экстраполяция двух ближайших точек выше Psat."""
    psat = df["Saturation Pressure"].iloc[0] / PSI
    df = df.copy()
    df["P_bar"] = df["Pressure"] / PSI
    a = df[df["P_bar"] > psat].sort_values("P_bar").head(2)
    p, r = a["P_bar"].tolist(), a["Gas Density (EOS)"].tolist()
    slope = (r[1] - r[0]) / (p[1] - p[0])
    return r[0] + slope * (psat - p[0]), psat

adapter = PVTpAdapter()
adapter.open_model(PVI)
n = 20

# Сдвиги из исходной модели (iskhodnaya_model (2).xlsx), наша модель их не меняла
shifts0 = [0.03435, 0.10305, 0.046668, 0.058382, 0.080639, 0.090451,
           0.097501, 0.111527, 0.121482, 0.156929, 0.143439, 0.14233,
           0.189844, 0.25283395, 0.19342095, 0.1850695, 0.11141315,
           0.0477318, -0.01735327, -0.0991306]
print("Сдвиги взяты из исходной модели")
rho0, psat0 = rho_at_psat(run_cce(adapter))
print(f"База:   rho(Psat) = {rho0:.2f}, Psat = {psat0:.3f} бар")


# Шаг 1: пробный сдвиг и чувствительность
DELTA = 0.002
for i in range(n):
    adapter.cmd(f"PVT.VOLSHIFTS[{i}]={shifts0[i] + DELTA}")
rho1, psat1 = rho_at_psat(run_cce(adapter))
print(f"Проба:  rho(Psat) = {rho1:.2f}, Psat = {psat1:.3f} бар  (+{DELTA})")

slope = (rho1 - rho0) / DELTA
delta_star = (RHO_TARGET - rho0) / slope
print(f"Наклон: {slope:.1f} (кг/м3)/(L/kgmol)  ->  оптимальный сдвиг: +{delta_star:.4f}")

# Шаг 2: финальный сдвиг и контрольный прогон
for i in range(n):
    adapter.cmd(f"PVT.VOLSHIFTS[{i}]={shifts0[i] + delta_star}")
df = run_cce(adapter)
rho_f, psat_f = rho_at_psat(df)
print(f"\nФинал:  rho(Psat) = {rho_f:.2f} кг/м3  (цель {RHO_TARGET}, "
      f"ошибка {(rho_f/RHO_TARGET-1)*100:+.2f}%)")
print(f"        Psat = {psat_f:.3f} бар  (цель {PSAT_TARGET}, ошибка {psat_f-PSAT_TARGET:+.3f} бар)")
df.to_csv(ROOT / "data" / "cce_shift_tuned.csv", index=False)
print("Кривая сохранена: data/cce_shift_tuned.csv")
