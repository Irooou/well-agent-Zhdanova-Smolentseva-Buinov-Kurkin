"""Диагностика: доезжает ли запись Volume shift до расчёта Psat."""
import inspect
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pvtp_adapter import PVTpAdapter

PVI = r"C:\Temp\Example1_Oil_Sample.pvi"
TEMP_F = 109 * 9 / 5 + 32
P_MIN = 100 * 14.503773773
P_MAX = 700 * 14.503773773

adapter = PVTpAdapter()
adapter.open_model(PVI)

# 1) Сигнатура: принимает ли run_cce_auto volume_shifts вообще
print("Сигнатура run_cce_auto:")
print(" ", inspect.signature(adapter.run_cce_auto), "\n")


def psat():
    rows, cols = adapter.run_cce_auto(
        min_temp=TEMP_F, max_temp=TEMP_F, num_temps=1,
        min_press=P_MIN, max_press=P_MAX, num_press=25,
    )
    return rows[0]["Saturation Pressure"]


TAG_RUN = "PVT.STREAMRUN[0].VOLSHIFTS[2]"    # C1
TAG_BASE = "PVT.STREAMBASE[0].VOLSHIFTS[2]"

orig = adapter.get(TAG_RUN)
print(f"2) C1 shift исходный = {orig}")

# пишем в оба потока, читаем обратно
adapter.set(TAG_RUN, -0.9)
adapter.set(TAG_BASE, -0.9)
print(f"   после set: STREAMRUN = {adapter.get(TAG_RUN)}, "
      f"STREAMBASE = {adapter.get(TAG_BASE)}")

# Psat без параметра volume_shifts — только на прямых записях
p_changed = psat()
print(f"   Psat при shift = -0.9 : {p_changed:.2f} psia")

adapter.set(TAG_RUN, orig)
adapter.set(TAG_BASE, orig)
p_orig = psat()
print(f"   Psat при shift = {orig}: {p_orig:.2f} psia")

print()
if abs(p_changed - p_orig) > 1:
    print("ВЫВОД: запись до расчёта ДОХОДИТ. Проблема была в способе передачи.")
else:
    print("ВЫВОД: запись НЕ доходит до расчёта. Смотрим, откуда читает расчёт.")
