"""Диагностика #2: смотрим, что внутри run_cce_auto и set."""
import inspect
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pvtp_adapter import PVTpAdapter

print("=" * 70)
print("run_cce_auto:")
print("=" * 70)
print(inspect.getsource(PVTpAdapter.run_cce_auto))

print("=" * 70)
print("set:")
print("=" * 70)
print(inspect.getsource(PVTpAdapter.set))

# вдруг внутри есть вспомогательные методы — покажем все имена класса
print("=" * 70)
print("Все методы адаптера:")
print("=" * 70)
for name, member in inspect.getmembers(PVTpAdapter, inspect.isfunction):
    if not name.startswith("_"):
        print(" -", name)
