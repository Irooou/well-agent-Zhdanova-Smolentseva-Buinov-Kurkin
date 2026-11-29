"""Диагностика #3: асинхронны ли команды и ждать ли расчёт."""
import inspect
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pvtp_adapter import PVTpAdapter

PVI = r"C:\Temp\Example1_Oil_Sample.pvi"
TEMP_F = 109 * 9 / 5 + 32
P_MIN = 100 * 14.503773773
P_MAX = 700 * 14.503773773

print("=" * 70)
print("cmd:")
print(inspect.getsource(PVTpAdapter.cmd))
print("set_raw:")
print(inspect.getsource(PVTpAdapter.set_raw))
print("read_results:")
print(inspect.getsource(PVTpAdapter.read_results))

adapter = PVTpAdapter()
adapter.open_model(PVI)

rows, cols = adapter.run_cce_auto(
    min_temp=TEMP_F, max_temp=TEMP_F, num_temps=1,
    min_press=P_MIN, max_press=P_MAX, num_press=25,
    volume_shifts={2: -0.9},          # C1 = -0.9, база -0.220
)
print(f"\nPsat сразу после run_cce_auto: {rows[0]['Saturation Pressure']:.2f} psia")

for delay in (2, 5, 10):
    time.sleep(delay)
    rows2, _ = adapter.read_results(0)
    p = rows2[0]["Saturation Pressure"]
    print(f"Psat через {delay} с ожидания:        {p:.2f} psia")
