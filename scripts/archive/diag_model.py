"""Диагностика: что реально лежит в .pvi и где живут Volume shift."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pvtp_adapter import PVTpAdapter

PVI = r"C:\Temp\Example1_Oil_Sample.pvi"

adapter = PVTpAdapter()
adapter.open_model(PVI)

info = adapter.get_model_info()
print("Поток:", info["stream_name"], "| компонент:", info["num_components"])
print()
print(f"{'i':>2}  {'имя':<10} {'мольная доля':>12}  {'RUN shift':>12}  {'BASE shift':>12}")
for i, comp in enumerate(info["components"]):
    run_shift = adapter.get(f"PVT.STREAMRUN[0].VOLSHIFTS[{i}]")
    try:
        base_shift = adapter.get(f"PVT.STREAMBASE[0].VOLSHIFTS[{i}]")
    except Exception as e:
        base_shift = f"ERR: {e}"
    print(f"{i:>2}  {comp['name']:<10} {comp['mole_fraction']:>12.6f}  "
          f"{run_shift!s:>12}  {base_shift!s:>12}")
