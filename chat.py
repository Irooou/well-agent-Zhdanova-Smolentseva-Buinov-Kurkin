"""Простой консольный чат с PVT-агентом.

Пишите запросы свободным текстом, например:
    Рассчитай CCE для исходной модели, поток Oil: температура 39.4 degC,
    давления 100, 3400, 6700 и 10000 psia
Команды:
    exit  или  exit  - выход
    --json  - показать полный ответ (полезно для отладки)
"""

import json
import os
from uuid import uuid4

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

from agent import run


def show(answer: dict, verbose: bool) -> None:
    if verbose:
        print(json.dumps(answer, ensure_ascii=False, indent=2))
        return

    print()
    print("Статус:", answer.get("status"))

    if answer.get("message"):
        print(answer["message"])

    if answer.get("pending_confirmation"):
        pc = answer["pending_confirmation"]
        print()
        print("Ожидает подтверждения:")
        print(json.dumps(pc, ensure_ascii=False, indent=2))

    if answer.get("values"):
        print()
        print("Результаты:")
        for row in answer["values"]:
            metric = row.get("metric")
            value = row.get("calc")
            unit = row.get("unit") or ""
            case = row.get("case_id") or ""
            print(f"  {case}\t{metric}\t{value}\t{unit}")

    if answer.get("errors"):
        print()
        print("Замечания:")
        for err in answer["errors"]:
            print(f"  [{err.get('code')}] {err.get('field')}: {err.get('message')}")

    print()


def main() -> None:
    session = str(uuid4())
    print("PVT-агент. Пишите запрос свободным текстом.")
    print("Команды: exit — выход, --json — подробный ответ.")
    print()

    while True:
        try:
            text = input("вы> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not text:
            continue

        if text.lower() in ("exit", "quit", "q"):
            print("До связи 🙂")
            break

        verbose = "--json" in text
        text = text.replace("--json", "").strip()

        try:
            answer = run({
                "request_id": str(uuid4()),
                "session_id": session,
                "user_text": text,
            })
        except Exception as error:
            print(f"\nОшибка вызова run(): {error}\n")
            continue

        show(answer, verbose)


if __name__ == "__main__":
    main()
