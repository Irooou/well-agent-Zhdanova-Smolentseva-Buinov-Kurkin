"""Таблица ошибок CCE: расчёт агента против лаборатории. Запуск: python compare_cce_lab.py"""
import csv
import statistics
import openpyxl
from openpyxl import Workbook

PSIA_PER_BAR = 14.503773773

calc = {}
with open("results/cce_compact.csv", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        calc.setdefault(row["case_id"], {})[row["metric"]] = row["calc"]

METRICS = [
    "gas_density_eos", "oil_density_eos", "oil_density_katz",
    "liquid_dropout", "gas_viscosity", "oil_viscosity",
    "gas_fvf", "oil_fvf", "gas_oil_ratio", "relative_volume",
]

points = []
for cid in sorted(calc):
    m = calc[cid]
    line = [
        float(m["pressure"]) / PSIA_PER_BAR,
        float(m["saturation_pressure"]) / PSIA_PER_BAR,
    ]
    for name in METRICS:
        raw = m.get(name)
        line.append(None if raw in (None, "") else float(raw))
    points.append(line)

wb = openpyxl.load_workbook("data/iskhodnaya_model (2).xlsx", data_only=True)
lab = [list(r) for r in wb["Лаб CCE"].iter_rows(min_row=3, max_row=27, values_only=True)]

pairs = [
    (2, 3, "Gas Density (EOS)"),
    (3, 4, "Oil Density (EOS)"),
    (4, 5, "Oil Density (Katz)"),
    (6, 9, "Gas Viscosity"),
    (7, 10, "Oil Viscosity"),
    (8, 11, "Gas FVF"),
    (9, 12, "Oil FVF"),
    (10, 13, "Oil GOR"),
    (11, 15, "Relative Volume"),
]

out = Workbook()
sheet = out.active
sheet.title = "Ошибки CCE"
sheet.append(["Давление, BARa", "Метрика", "Лаборатория", "Расчёт (исх. модель)", "Отн. ошибка, %"])
summary = {}

for ci_calc, col_lab, name in pairs:
    errs = []
    for rc, rl in zip(points, lab):
        c, l = rc[ci_calc], rl[col_lab]
        if c is None or l is None or l == "":
            continue
        e = abs(c - float(l)) / abs(float(l)) * 100
        errs.append(e)
        sheet.append([round(float(rl[1]), 1), name, float(l), c, round(e, 2)])
    if errs:
        summary[name] = (statistics.median(errs), max(errs), len(errs))

psat_err = abs(points[0][1] - lab[0][2]) / lab[0][2] * 100
sheet.append([lab[0][2], "Psat", lab[0][2], round(points[0][1], 2), round(psat_err, 2)])
summary["Psat"] = (psat_err, psat_err, 1)

derrs = []
for rc, rl in zip(points, lab):
    l = rl[6]
    if l is None or l == "" or float(l) == 0:
        continue
    derrs.append(abs(rc[5] - float(l)))
    sheet.append([round(float(rl[1]), 1), "Liquid Dropout (п.п.)", float(l), rc[5], round(abs(rc[5] - float(l)), 2)])
if derrs:
    summary["Liquid Dropout (п.п.)"] = (statistics.median(derrs), max(derrs), len(derrs))

sheet.append([])
sheet.append(["Метрика", "Медиана", "Максимум", "Точек"])
for name, (med, mx, n) in sorted(summary.items(), key=lambda kv: -kv[1][0]):
    sheet.append([name, round(med, 2), round(mx, 2), n])

out.save("results/cce_errors_vs_lab.xlsx")
print("Таблица ошибок сохранена: cce_errors_vs_lab.xlsx")
