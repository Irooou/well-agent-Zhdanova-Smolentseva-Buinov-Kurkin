"""Быстрая проверка расчёта через server.py, без MCP."""

from mcp_server.server import _run_cce

rows, columns = _run_cce(
    r"C:\Temp\Example1_Oil_Sample.pvi",
    min_temp=103, max_temp=203, num_temps=3,
    min_press=100, max_press=10000, num_press=4,
)

print(f"Строк: {len(rows)}")
for r in rows:
    print(r)
