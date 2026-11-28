"""Проверка настоящей петли агента: валидный запрос по схеме."""

import json

from uuid import uuid4

from agent import run

request_task = {
    "request_id": str(uuid4()),
    "user_text": (
        "Рассчитай CCE для исходной модели "
        "при температуре 39.4 C "
        "и давлениях 100, 3400, 6700 и 10000 psia"
    ),
    "task": {
        "task_type": "run_baseline",
        "model": {"path": "PVT/исходная_модель.xlsx"},
        "stream": "Oil",
        "experiments": [
            {
                "experiment": "CCE",
                "temperature": {"value": 39.4, "unit": "C"},
                "pressures": [
                    {"value": 100, "unit": "psia"},
                    {"value": 3400, "unit": "psia"},
                    {"value": 6700, "unit": "psia"},
                    {"value": 10000, "unit": "psia"},
                ],
            }
        ],
    },
}

result = run(request_task)

print(json.dumps(result, ensure_ascii=False, indent=2))
