"""Проверка LLM-пути: свободный текст -> parse_request -> полный run()."""

import json
import os
import traceback
from pathlib import Path
from uuid import uuid4

# Подстраховка: грузим .env, если проект сам этого не делает.
try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

from agent import run

# Диагностика окружения (показываем только факты, ключ не печатаем).
print("LLM_BASE_URL:", os.getenv("LLM_BASE_URL"))
print("LLM_MODEL:", os.getenv("LLM_MODEL"))
print("LLM_API_KEY задан:", bool(os.getenv("LLM_API_KEY")))
print()

TEXT = (
    "Рассчитай CCE для исходной модели, поток Oil: "
    "температура 39.4 degC, давления 100, 3400, 6700 и 10000 psia"
)

# --- Этап 1: только парсер, чтобы увидеть структуру до всей петли ---

try:
    from src.agent.parser import parse_request

    structured = parse_request(TEXT, request_id=str(uuid4()))

    print("--- parse_request вернул ---")
    print(json.dumps(structured, ensure_ascii=False, indent=2))

except Exception:
    print("--- parse_request упал ---")
    traceback.print_exc()
    print()

# --- Этап 2: полный прогон через run() только с user_text ---

request = {
    "request_id": str(uuid4()),
    "user_text": TEXT,
}

print("--- run() с одним user_text ---")
print(json.dumps(run(request), ensure_ascii=False, indent=2))
