"""pvtp_adapter_test.py — финальный тест: CCE целиком из Python, без GUI."""

from pvtp_adapter import PVTpAdapter

adapter = PVTpAdapter()
adapter.open_model(r"C:\Temp\Example1_Oil_Sample.pvi")

info = adapter.get_model_info()
print("Модель:", info["stream_name"], "| EOS:", info["eos_type"])

rows, columns = adapter.run_cce_auto(
    min_temp=103, max_temp=203, num_temps=3,
    min_press=100, max_press=10000, num_press=4,
)

print(f"\nРезультатов: {len(rows)} строк")
filled = [r for r in rows if any(str(v).strip() and str(v) != "0" for v in r.values())]
print(f"Непустых строк: {len(filled)}")

if filled:
    print("\nСтроки с температурой и давлением (первые 4 колонки):")
    for r in filled[:15]:
        vals = [str(r.get(c[0], ""))[:14] for c in columns[:4]]
        print(" | ".join(f"{v:>14}" for v in vals))

print("\nЭталон Petex: при 103 F давление насыщения 3306.61 psig = 3321.31 psia")
