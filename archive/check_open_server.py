"""Диагностика 7: чистый эксперимент.
Сбрасываем таблицу в ноль, вы запускаете CCE из GUI,
и мы видим: какая таблица наполняется и с какими колонками.
"""

from pvtp_adapter import PVTpAdapter

adapter = PVTpAdapter()

model = r"C:\Temp\Example1_Oil_Sample.pvi"
print("START:", adapter.server.DoCommand("PVT.START()"))
print("OPENFILE:", adapter.server.DoCommand(f'PVT.OPENFILE("{model}")'))
print("SETACTIVEFILE:", adapter.server.DoCommand(f'PVT.SETACTIVEFILE("{model}")'))
print("COPY:", adapter.server.DoCommand("PVT.COPYSTREAMBASE_TO_STREAMRUN"))
print("RESET:", adapter.server.DoCommand("PVT.RESET_STREAM_IN_CALC_FLAGS"))

prefix = "PVT.CALCUL[0]"
adapter.set(f"{prefix}.CALC_CCE_MODE", "AUTO")
adapter.set(f"{prefix}.CALC_CCE_MIN_TEMP", 103)
adapter.set(f"{prefix}.CALC_CCE_MAX_TEMP", 203)
adapter.set(f"{prefix}.CALC_CCE_NO_TEMP_VALUES", 3)
adapter.set(f"{prefix}.CALC_CCE_MIN_PRESS", 100)
adapter.set(f"{prefix}.CALC_CCE_MAX_PRESS", 10000)
adapter.set(f"{prefix}.CALC_CCE_NO_PRESS_VALUES", 4)

def raw(tag):
    try:
        return adapter.server.GetValue(tag)
    except Exception as e:
        return f"<{e!r}>"

print("\nCALC_NUM_RESULTS после RESET:", raw(f"{prefix}.CALC_NUM_RESULTS"))
print("RUNTEMP:", raw("PVT.STREAMRUN[0].RUNTEMP"))

input(
    "\nТеперь в PVTP запустите расчёт CCE кнопкой (Calculations -> CCE -> Calculate).\n"
    "Дождитесь, пока расчёт отработает или выдаст ошибку, и нажмите Enter здесь..."
)

print("\n=== ПОСЛЕ GUI-расчёта ===")
print("CALC_NUM_RESULTS:", raw(f"{prefix}.CALC_NUM_RESULTS"))
print("RUNPRESS:", raw("PVT.STREAMRUN[0].RUNPRESS"))

n_rows = int(float(raw(f"{prefix}.CALC_NUM_RESULTS") or 0))
n_cols = int(float(raw("PVT.CALC_COLUMN_TOTAL") or 0))
if n_rows and n_cols:
    names = [raw(f"PVT.CALC_COLUMN_NAME[{i}]") for i in range(n_cols)]
    units = [raw(f"PVT.CALC_COLUMN_UNIT[{i}]") for i in range(n_cols)]
    print("\nКолонки:", [f"{n} [{u}]" for n, u in zip(names, units)])
    print("\nПервые строки:")
    for r in range(min(15, n_rows)):
        vals = [raw(f"{prefix}.CALC_COLUMN_VALUE[{r}][{c}]") for c in range(n_cols)]
        print(" | ".join(f"{v:>20}" for v in vals))
    # Ищем эталонное давление насыщения ~3306 psia
    print("\nПоиск эталона (Sat Pressure ~3306):")
    for r in range(n_rows):
        for c in range(n_cols):
            v = raw(f"{prefix}.CALC_COLUMN_VALUE[{r}][{c}]")
            try:
                if 3250 < float(v) < 3360:
                    print(f"  Найдено в строке {r}, колонке {c} ({names[c]}): {v}")
            except (TypeError, ValueError):
                pass
