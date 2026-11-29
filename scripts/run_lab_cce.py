"""Прогон лабораторного CCE с сохранением полного ответа в файл."""
import json
from uuid import uuid4
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent import run

USER_TEXT = (
    "выполни CCE для потока Oil при температуре 109 °C, "
    "давления 100, 125, 150, 175, 200, 225, 250, 275, 300, "
    "325, 350, 375, 400, 425, 450, 475, 500, 525, 550, 575, "
    "600, 625, 650, 675, 700 BARa"
)

request = {
    "request_id": str(uuid4()),
    "user_text": USER_TEXT,
}

result = run(request)

if result["status"] != "SUCCESS":
    print("Ошибки:", json.dumps(result["errors"], ensure_ascii=False, indent=2))

with open("results/cce_lab.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print("Статус:", result["status"])
print("Значений:", len(result["values"]))
print("Полный ответ сохранён в cce_lab.json")
