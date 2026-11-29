"""Извлекает компактную сводку из cce_lab.json (без trace и дубликатов)."""
import csv
import json

with open("results/cce_lab.json", encoding="utf-8") as f:
    data = json.load(f)

print("Статус:", data["status"])
print("Значений в values:", len(data["values"]))

with open("results/cce_compact.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["case_id", "metric", "calc", "unit"])
    for value in data.get("values", []):
        writer.writerow([
            value["case_id"],
            value["metric"],
            value["calc"],
            value["unit"],
        ])

print("Компактный файл: cce_compact.csv")
