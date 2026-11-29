"""Диагностика #4: пересчитывается ли вообще результат. Тест температурой."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pvtp_adapter import PVTpAdapter

PVI = r"C:\Temp\Example1_Oil_Sample.pvi"


def run(adapter, temp_f):
    return adapter.run_cce_auto(
        min_temp=temp_f, max_temp=temp_f, num_temps=1,
        min_press=100 * 14.503773773, max_press=700 * 14.503773773,
        num_press=25,
    )


adapter = PVTpAdapter()
adapter.open_model(PVI)

# Тест 1: три очень разные температуры — результат обязан сильно меняться
for label, t in (("холод  60F (16C)", 60), ("наша  228F (109C)", 228),
                 ("жар   250F (121C)", 250)):
    rows, _ = run(adapter, float(t))
    print(f"{label}: Psat = {rows[0]['Saturation Pressure']:.2f} psia")

# Тест 2: прямые теги результата Psat (кандидаты)
print("\nПрямые теги Psat:")
for tag in ("PVT.CALCUL[0].CALC_PSAT_RESULT",
            "PVT.CALCUL[0].PSAT",
            "PVT.CALCUL[0].CALC_PSATVALUE",
            "PVT.RANGED_PSAT[0].RESULT",
            "PVT.STREAMRUN[0].PSAT"):
    try:
        value = adapter.get(tag)
        print(f"  OK  {tag} = {value}")
    except Exception as e:
        print(f"  --  {tag}: {type(e).__name__}")

# Тест 3: сколько строк в таблице CALC — вдруг она вообще пустая/старая
print(f"\nCALC_NUM_RESULTS = {adapter.get('PVT.CALCUL[0].CALC_NUM_RESULTS')}")
print(f"CALC_COLUMN_TOTAL = {adapter.get('PVT.CALC_COLUMN_TOTAL')}")
