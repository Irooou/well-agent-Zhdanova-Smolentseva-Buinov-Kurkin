"""Зонд чувствительности: сдвиг Tcrit у каждой компоненты -> Psat."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pvtp_adapter import PVTpAdapter

PVI = r"C:\Temp\Example1_Oil_Sample.pvi"
TEMP_F = 109 * 9 / 5 + 32
P_MIN = 100 * 14.503773773
P_MAX = 700 * 14.503773773
DELTA_T = 10.0          # +10 F к Tcrit

TAGS = [
    ("CRITTEMP", "PVT.STREAMBASE[{0}].CRITTEMP[{1}]"),
    ("CRITPRESS", "PVT.STREAMBASE[{0}].CRITPRESS[{1}]"),
]


def psat(adapter):
    rows, _ = adapter.run_cce_auto(
        min_temp=TEMP_F, max_temp=TEMP_F, num_temps=1,
        min_press=P_MIN, max_press=P_MAX, num_press=25,
    )
    return rows[0]["Saturation Pressure"]


adapter = PVTpAdapter()
adapter.open_model(PVI)
info = adapter.get_model_info()

# пробуем читать исходные Tcrit — заодно узнаем, читается ли тег
print("Проверка читаемости CRITTEMP:")
for i in (0, 2, 19):
    for stream in (0,):
        tag = f"PVT.STREAMBASE[0].CRITTEMP[{i}]"
        try:
            print(f"  {tag} = {adapter.get(tag)}")
        except Exception as e:
            print(f"  {tag}: {type(e).__name__} — {e}")
try:
    tag = "PVT.STREAMRUN[0].CRITTEMP[19]"
    print(f"  {tag} = {adapter.get(tag)}")
except Exception as e:
    print(f"  {tag}: {type(e).__name__} — {e}")

base = psat(adapter)
print(f"\nБаза: Psat = {base:.3f} psia\n")

results = []
for i, comp in enumerate(info["components"]):
    tag = f"PVT.STREAMBASE[0].CRITTEMP[{i}]"
    try:
        orig = float(adapter.get(tag))
    except Exception as e:
        print(f"  пропускаю {comp['name']}: {type(e).__name__}")
        continue
    adapter.set(tag, orig + DELTA_T)
    try:
        p = psat(adapter)
        d = p - base
    except Exception as e:
        print(f"  ошибка расчёта у {comp['name']}: {type(e).__name__}")
        d = float("nan")
    adapter.set(tag, orig)          # вернуть исходное
    results.append((comp["name"], orig, d))

results.sort(key=lambda r: abs(r[2]) if r[2] == r[2] else -1, reverse=True)
print(f"{'Компонента':<10} {'Tcrit orig':>12} {'dPsat (psia)':>14}")
for name, orig, d in results:
    print(f"{name:<10} {orig:>12.2f} {d:>14.3f}")
