"""Сохранение полного журнала выполнения запроса."""

import json
import subprocess

from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


ROOT = Path(__file__).resolve().parents[2]
REPORT_DIR = ROOT / "logs" / "reports"
LLM_LOG = ROOT / "logs" / "llm_log.jsonl"


def get_git_info() -> dict:
    """Получение SHA и состояния рабочей директории."""

    try:
        sha = subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            text=True,
        ).strip()

        changes = subprocess.check_output(
            ["git", "status", "--porcelain"],
            cwd=ROOT,
            text=True,
        ).strip()

        return {
            "commit_sha": sha,
            "working_tree_clean": not bool(changes),
        }

    except (OSError, subprocess.SubprocessError):
        return {
            "commit_sha": None,
            "working_tree_clean": None,
        }


def get_llm_offset() -> int:
    """Позиция в журнале до обработки запроса."""

    return LLM_LOG.stat().st_size if LLM_LOG.exists() else 0


def load_llm_records(request_id: str, offset: int) -> list:
    """Получение новых записей LLM для текущего запроса."""

    if not LLM_LOG.exists():
        return []

    records = []

    with LLM_LOG.open("rb") as file:
        file.seek(offset)

        for line in file:
            try:
                record = json.loads(line)
            except (ValueError, UnicodeError):
                continue

            if record.get("request_id") == request_id:
                records.append(record)

    return records


def save_report(
    request,
    response: dict,
    test_mode: bool,
    started_at: str,
    git_info: dict,
    llm_offset: int,
) -> Path:
    """Сохранение единого JSON для проверки работы агента."""

    request_id = response["request_id"]
    trace_id = response["trace_id"]

    trace = response.get("trace", [])

    tool_calls = [
        step for step in trace
        if step.get("tool")
    ]

    report = {
        "commit_sha": git_info["commit_sha"],
        "working_tree_clean": git_info["working_tree_clean"],
        "started_at": started_at,
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "request_id": request_id,
        "trace_id": trace_id,
        "test_mode": test_mode,
        "request": request,
        "llm": load_llm_records(request_id, llm_offset),
        "tool_calls": tool_calls,
        "trace": trace,
        "final_response": response,
    }

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    path = REPORT_DIR / f"report_{uuid4().hex}.json"

    path.write_text(
        json.dumps(
            report,
            ensure_ascii=False,
            indent=2,
            default=str,
        ),
        encoding="utf-8",
    )

    return path