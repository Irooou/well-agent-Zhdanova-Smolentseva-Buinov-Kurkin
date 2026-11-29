"""Зонд чувствительности: сдвиг Volume shift у каждой компоненты -> Psat."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pvtp_adapter import PVTpAdapter

PVI = r"C:\Temp\Example1_Oil_Sample.pvi"
TEMP_F = 109 * 9 / 5 + 32
PRESS_PSIA = [p * 14.503773773 for p in range(100, 701, 25)]


def psat_from(columns, rows):
    names = [name for name, unit in columns]
    return rows[0]["Saturation Pressure"]


adapter = PVTpAdapter()
adapter.open_model(PVI)
info = adapter.get_model_info()

# база
rows, cols = adapter.run_cce_auto(
    min_temp=TEMP_F, max_temp=TEMP_F, num_temps=1,
    min_press=min(PRESS_PSIA), max_press=max(PRESS_PSIA),
    num_press=len(PRESS_PSIA),
)
base = psat_from(cols, rows)
print(f"База: Psat = {base:.2f} psia\n")

results = []
for i, comp in enumerate(info["components"]):
    orig = adapter.get(f"PVT.STREAMRUN[0].VOLSHIFTS[{i}]")
    new = float(orig) + 0.10          # абсолютный сдвиг +0.1
    rows2, cols2 = adapter.run_cce_auto(
        min_temp=TEMP_F, max_temp=TEMP_F, num_temps=1,
        min_press=min(PRESS_PSIA), max_press=max(PRESS_PSIA),
        num_press=len(PRESS_PSIA),
        volume_shifts={i: new},
    )
    ps = psat_from(cols2, rows2)
    results.append((comp["name"], orig, ps - base))
    # возвращаем исходное значение
    adapter.set(f"PVT.STREAMRUN[0].VOLSHIFTS[{i}]", float(orig))

results.sort(key=lambda r: abs(r[2]), reverse=True)
print(f"{'Компонента':<10} {'shift orig':>12} {'dPsat (psia)':>14}")
for name, orig, d in results:
    print(f"{name:<10} {orig:>12.6f} {d:>14.2f}")
