"""Проверка трёх примеров ошибок: ответ без вызова ПО."""
import json
from pathlib import Path

from agent import run

for path in sorted(Path("examples/errors").glob("*.json")):
    request = json.loads(path.read_text(encoding="utf-8"))
    result = run(request)
    errors = [e["code"] for e in result.get("errors", [])]
    tool_called = any("mcp" in s["step"] for s in result["trace"])
    print(f"{path.name}: status={result['status']}, "
          f"errors={errors}, values={len(result['values'])}, "
          f"tool_called={tool_called}")
