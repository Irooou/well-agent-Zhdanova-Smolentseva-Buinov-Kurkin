"""Верификация сохранённой адаптированной модели."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pvtp_adapter import PVTpAdapter

PVI = r"C:\Temp\adapted_model.pvi"   # <-- поправьте на свой путь
TEMP_F = 109 * 9 / 5 + 32
P_MIN = 100 * 14.503773773
P_MAX = 700 * 14.503773773
TARGET = 484.549 * 14.503773773

adapter = PVTpAdapter()
adapter.open_model(PVI)

x1 = float(adapter.get("PVT.STREAMBASE[0].COMPOSITION[2]"))
t1 = float(adapter.get("PVT.STREAMBASE[0].CRITTEMP[2]"))
print(f"C1 состав:  {x1:.4f} мол.%   (ожидалось 85.3469)")
print(f"Tcrit C1:   {t1:.4f} F       (ожидалось -97.3707)")

rows, _ = adapter.run_cce_auto(
    min_temp=TEMP_F, max_temp=TEMP_F, num_temps=1,
    min_press=P_MIN, max_press=P_MAX, num_press=25,
)
p = rows[0]["Saturation Pressure"]
print(f"Psat:       {p:.2f} psia   (ожидалось ~7027.8)")
print(f"Ошибка:     {p - TARGET:+.2f} psia")
