"""Щуп: ищем теги свойств компонент в .pvi."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pvtp_adapter import PVTpAdapter

PVI = r"C:\Temp\Example1_Oil_Sample.pvi"

# Кандидаты имён тегов для свойств (для STREAMBASE и STREAMRUN).
CANDIDATES = [
    # критическое давление
    "CRITPRESS", "PCRIT", "CRITICALPRESSURE", "PRESSCRIT",
    # ацентрический фактор
    "ACENTRICFACTOR", "ACF", "ACENTFCTR", "ACENT",
    # температура кипения
    "BOILPOINT", "BOILINGPOINT", "NBP", "TBOILPOINT", "NORMBOIL",
    # плотность
    "STDDENS", "RELDENS", "SPECGRAV", "SG", "STDGRAV", "LIQDENS",
]


adapter = PVTpAdapter()
adapter.open_model(PVI)

info = adapter.get_model_info()
n = info["num_components"]
print(f"Компонент: {n}. Первые три: "
      f"{[c['name'] for c in info['components'][:3]]}")

# Проверяем на компоненте 0 (N2) и 3 (C2) — как существующее свойство откликается.
for stream_kind in ("STREAMBASE", "STREAMRUN"):
    print(f"\n=== {stream_kind}[0] ===")
    for prop in CANDIDATES:
        for idx in (0, 3):
            tag = f"PVT.{stream_kind}[0].{prop}[{idx}]"
            try:
                value = adapter.get(tag)
                print(f"  OK   {tag} = {value}")
            except Exception:
                pass  # тег не существует — молча пропускаем
