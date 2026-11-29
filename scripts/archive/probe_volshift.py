"""Зонд: Volume shift C2 +10% -> куда сдвигается Psat."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pvtp_adapter import PVTpAdapter

PVI = r"C:\Temp\Example1_Oil_Sample.pvi"
TEMP_F = 109 * 9 / 5 + 32                      # 109 C -> 228.2 F
PRESS_PSIA = [p * 14.503773773 for p in range(100, 701, 25)]


def psat_from(columns, rows):
    names = [name for name, unit in columns]
    # у PVTP имя может быть чуть другим — ищем по подстроке
    sat_cols = [n for n in names if "saturation" in n.lower()]
    if sat_cols:
        print("Колонки с насыщением:", sat_cols)
        return rows[0][sat_cols[0]]
    # если прямой колонки нет — выведем все имена, решим по факту
    print("Колонка с насыщением не найдена. Все колонки:")
    for n in names:
        print("  -", n)
    return None



adapter = PVTpAdapter()
adapter.open_model(PVI)

# 1) Базовый расчёт — без изменений
rows, cols = adapter.run_cce_auto(
    min_temp=TEMP_F, max_temp=TEMP_F, num_temps=1,
    min_press=min(PRESS_PSIA), max_press=max(PRESS_PSIA),
    num_press=len(PRESS_PSIA),
)
baseline = psat_from(cols, rows)
print("База: Psat =", baseline, "psia")

# 2) Индекс C2 берём из самой модели, а не наизусть
info = adapter.get_model_info()
names = [c["name"] for c in info["components"]]
idx_c2 = names.index("C2")
orig = adapter.get(f"PVT.STREAMRUN[0].VOLSHIFTS[{idx_c2}]")
print("C2: индекс", idx_c2, "исходный shift", orig)

# 3) Расчёт с C2 * 1.1
rows2, cols2 = adapter.run_cce_auto(
    min_temp=TEMP_F, max_temp=TEMP_F, num_temps=1,
    min_press=min(PRESS_PSIA), max_press=max(PRESS_PSIA),
    num_press=len(PRESS_PSIA),
    volume_shifts={idx_c2: float(orig) * 1.1},
)
probe = psat_from(cols2, rows2)
print("C2 +10%: Psat =", probe, "psia")
if baseline and probe:
    print("Сдвиг Psat:", round(probe - baseline, 3), "psia")

probe = psat_from(cols2, rows2)
print("C2 +10%: Psat =", probe, "psia")
if baseline and probe:
    print("Сдвиг Psat:", round(probe - baseline, 3), "psia")
else:
    print("Первая строка таблицы:", rows2[0] if rows2 else "пусто")
