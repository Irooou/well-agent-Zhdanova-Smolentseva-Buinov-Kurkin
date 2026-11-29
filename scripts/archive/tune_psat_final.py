"""Финальный подбор: состав C1 или Tcrit(C1) -> лабораторный Psat."""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pvtp_adapter import PVTpAdapter

PVI = r"C:\Temp\Example1_Oil_Sample.pvi"
TEMP_F = 109 * 9 / 5 + 32
P_MIN = 100 * 14.503773773
P_MAX = 700 * 14.503773773
TARGET = 484.549 * 14.503773773
TOL = 5.0
TAG_X1 = "PVT.STREAMBASE[0].COMPOSITION[2]"
TAG_T = "PVT.STREAMBASE[0].CRITTEMP[2]"
TCRIT_C1_ORIG = -116.52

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


def set_comp(adapter, x1):
    """C1 = x1, остальные пересчитываем пропорционально, чтобы сумма = 100."""
    rest_old = sum(LAB) - LAB[2]
    rest_new = 100.0 - x1
    s = rest_new / rest_old
    for i, v in enumerate(LAB):
        x = x1 if i == 2 else v * s
        adapter.set(f"PVT.STREAMBASE[0].COMPOSITION[{i}]", x)


adapter = PVTpAdapter()
adapter.open_model(PVI)

# Гарантируем лабораторный состав и исходный Tcrit
set_comp(adapter, LAB[2])
adapter.set(TAG_T, TCRIT_C1_ORIG)

p0 = psat(adapter)
print(f"Старт: Psat = {p0:.2f} psia, цель = {TARGET:.2f}\n")

# --- Измеряем чувствительность ручки состава: +0.5 мол.% к C1 ---
x0 = LAB[2]
set_comp(adapter, x0 + 0.5)
p_half = psat(adapter)
k_comp = (p_half - p0) / 0.5          # psia на 1 мол.%
dx_needed = (TARGET - p0) / k_comp
print(f"Чувствительность C1: {k_comp:.1f} psia на 1 мол.%")
print(f"Нужный сдвиг состава: {dx_needed:+.3f} мол.%\n")

log = []
if abs(dx_needed) <= 1.5:
    # --- Ручка состава: метод секущих ---
    print("РЕЖИМ: правим состав C1")
    x, p = x0, p0
    k = k_comp
    for it in range(1, 15):
        x_new = x + (TARGET - p) / k
        set_comp(adapter, x_new)
        p_new = psat(adapter)
        k = (p_new - p) / (x_new - x)
        print(f"итер {it}: C1 = {x_new:.4f} мол.% -> Psat = {p_new:.2f} "
              f"(наклон {k:.1f})")
        x, p = x_new, p_new
        log.append({"итерация": it, "ручка": "C1 состав",
                    "значение": x, "Psat, psia": p})
        if abs(p - TARGET) <= TOL:
            break
    final_knob = ("C1 состав, мол.%", x)
else:
    # --- Ручка Tcrit(C1): метод секущих ---
    print("РЕЖИМ: правим Tcrit(C1)")
    t = TCRIT_C1_ORIG
    p = p0
    k = -35.0
    for it in range(1, 15):
        t_new = t + (TARGET - p) / k
        adapter.set(TAG_T, t_new)
        p_new = psat(adapter)
        k = (p_new - p) / (t_new - t)
        print(f"итер {it}: Tcrit = {t_new:.2f} F -> Psat = {p_new:.2f} "
              f"(наклон {k:.1f})")
        t, p = t_new, p_new
        log.append({"итерация": it, "ручка": "Tcrit C1, F",
                    "значение": t, "Psat, psia": p})
        if abs(p - TARGET) <= TOL:
            break
    final_knob = ("Tcrit C1, F", t)

print(f"\nИтог: {final_knob[0]} = {final_knob[1]:.4f}, "
      f"Psat = {p:.2f} psia, ошибка = {p - TARGET:+.2f} psia")

# --- Сохраняем результаты этапа 2 ---
hist = pd.DataFrame(log)
hist.to_excel("data/adapt_step2_iterations.xlsx", index=False)
summary = pd.DataFrame([
    {"Параметр": "Psat расчёт, psia", "Исходная модель": 3411.03,
     "Лаб. состав": 7878.78, "После подбора": p},
    {"Параметр": "Psat лаборатория, psia", "Исходная модель": TARGET,
     "Лаб. состав": TARGET, "После подбора": TARGET},
    {"Параметр": final_knob[0], "Исходная модель":
        (-116.52 if "Tcrit" in final_knob[0] else 85.3469),
     "Лаб. состав": (-116.52 if "Tcrit" in final_knob[0] else 85.3469),
     "После подбора": final_knob[1]},
    {"Параметр": "Ошибка Psat, psia", "Исходная модель": 3411.03 - TARGET,
     "Лаб. состав": 7878.78 - TARGET, "После подбора": p - TARGET},
])
summary.to_excel("data/adapt_step2_results.xlsx", index=False)
print("\nСохранено: data/adapt_step2_iterations.xlsx, data/adapt_step2_results.xlsx")
print(summary.to_string(index=False))
