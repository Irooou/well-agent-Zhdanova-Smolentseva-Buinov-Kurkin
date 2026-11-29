"""Фикс: точный лабораторный состав + пересчёт Tcrit под него."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pvtp_adapter import PVTpAdapter

PVI = r"C:\Temp\adapted_model.pvi"
TEMP_F = 109 * 9 / 5 + 32
P_MIN = 100 * 14.503773773
P_MAX = 700 * 14.503773773
TARGET = 484.549 * 14.503773773
TOL = 5.0
TAG_T = "PVT.STREAMBASE[0].CRITTEMP[2]"

LAB = [0.235691, 0.954461, 85.346887, 6.4945391, 2.4443197,
       0.556385, 0.696086, 0.265505, 0.244010, 0.262816,
       1.058377, 0.301378, 0.247225, 0.247225, 0.177944,
       0.108664, 0.108664, 0.050846, 0.076269, 0.122708]


def psat(adapter):
    rows, _ = adapter.run_cce_auto(
        min_temp=TEMP_F, max_temp=TEMP_F, num_temps=1,
        min_press=P_MIN, max_press=P_MAX, num_press=25,
    )
    return rows[0]["Saturation Pressure"]


adapter = PVTpAdapter()
adapter.open_model(PVI)

# 1. Точный лабораторный состав
for i, x in enumerate(LAB):
    adapter.set(f"PVT.STREAMBASE[0].COMPOSITION[{i}]", x)
print("Состав записан точным лабораторным (C1 = 85.3469)")

# 2. Стартовая точка: текущий Tcrit
t = float(adapter.get(TAG_T))
p = psat(adapter)
print(f"Старт: Tcrit = {t:.4f} F, Psat = {p:.2f} psia\n")

# 3. Секущие — стартуем с известного наклона
k = -43.0
for it in range(1, 10):
    t_new = t + (TARGET - p) / k
    adapter.set(TAG_T, t_new)
    p_new = psat(adapter)
    k = (p_new - p) / (t_new - t)
    print(f"итер {it}: Tcrit = {t_new:.4f} F -> Psat = {p_new:.2f} (наклон {k:.1f})")
    t, p = t_new, p_new
    if abs(p - TARGET) <= TOL:
        break

print(f"\nИтог: C1 = 85.3469, Tcrit = {t:.4f} F, "
      f"Psat = {p:.2f} psia, ошибка = {p - TARGET:+.2f} psia")
