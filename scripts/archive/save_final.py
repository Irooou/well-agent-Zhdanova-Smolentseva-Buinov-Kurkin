"""Финальная сводка адаптации: точные значения после фикса."""
from pathlib import Path
import pandas as pd

PSI_PER_BAR = 14.503773773
TARGET = 484.549 * PSI_PER_BAR

rows = [
    {"Этап": "Исходная модель",
     "C1, мол.%": 43.4500, "Tcrit C1, F": -116.5200,
     "Psat, psia": 3411.03, "Ошибка Psat, psia": 3411.03 - TARGET},
    {"Этап": "Лабораторный состав",
     "C1, мол.%": 85.3469, "Tcrit C1, F": -116.5200,
     "Psat, psia": 7878.78, "Ошибка Psat, psia": 7878.78 - TARGET},
    {"Этап": "Финал (состав + Tcrit)",
     "C1, мол.%": 85.3469, "Tcrit C1, F": -97.9753,
     "Psat, psia": 7027.68, "Ошибка Psat, psia": -0.11},
    {"Этап": "Лаборатория (цель)",
     "C1, мол.%": 85.3469, "Tcrit C1, F": float("nan"),
     "Psat, psia": TARGET, "Ошибка Psat, psia": 0.0},
]
df = pd.DataFrame(rows)
out = Path("data/adaptation_summary_final.xlsx")
df.to_excel(out, index=False)
print(f"Сохранено: {out.resolve()}")
print(df.to_string(index=False))
