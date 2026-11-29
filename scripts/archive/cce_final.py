"""CCE финальной адаптированной модели + сохранение кривой."""
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pvtp_adapter import PVTpAdapter

PVI = r"C:\Temp\adapted_model.pvi"   # <-- поправьте на свой путь
TEMP_F = 109 * 9 / 5 + 32
P_MIN = 100 * 14.503773773
P_MAX = 700 * 14.503773773
PSAT_TARGET_BAR = 484.549
RHO_SAT_TARGET = 317.876  # кг/м3 — плотность при Psat (лаборатория)

adapter = PVTpAdapter()
adapter.open_model(PVI)

rows, _ = adapter.run_cce_auto(
    min_temp=TEMP_F, max_temp=TEMP_F, num_temps=1,
    min_press=P_MIN, max_press=P_MAX, num_press=25,
)
df = pd.DataFrame(rows)
out = ROOT / "data" / "cce_final_model.csv"
df.to_csv(out, index=False)
print(f"Сохранено: {out}")
print("Колонки:", list(df.columns))

p = rows[0]["Saturation Pressure"] / 14.503773773
print(f"\nPsat модели: {p:.3f} бар  (лаборатория {PSAT_TARGET_BAR})")
print(f"Ошибка:      {p - PSAT_TARGET_BAR:+.3f} бар")

for c in df.columns:
    if "Density" in c:
        print(f"  {c}: строка 1 = {rows[0][c]}")
