import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pvtp_adapter import PVTpAdapter

PVI = r"C:\Temp\Example1_Oil_Sample.pvi"
TEMP_F = 109 * 9 / 5 + 32
P_MIN = 100 * 14.503773773
P_MAX = 700 * 14.503773773

# Лабораторный состав, мол.% -> в порядок компонент модели.
# Группы лаборатории раскладаны по псевдо-фракциям модели пропорционально числу атомов C.
LAB = [
    0.235691,    # N2
    0.954461,    # CO2
    85.346887,   # C1
    6.4945391,   # C2
    2.4443197,   # C3
    0.556385,    # iC4
    0.696086,    # nC4
    0.265505,    # iC5
    0.244010,    # nC5
    0.262816,    # C6
    1.058377,    # C7::C8  = C7 + C8
    0.301378,    # C9::C9  = C9
    0.247225,    # C10::C11 (2/5 от C10_14)
    0.247225,    # C12::C13 (2/5 от C10_14)
    0.177944,    # C14::C15 (C14 из C10_14 + C15 из C15_19)
    0.108664,    # C16::C17 (2/5 от C15_19)
    0.108664,    # C18::C19 (2/5 от C15_19)
    0.050846,    # C20::C21 (2/5 от C20_24)
    0.076269,    # C22::C24 (3/5 от C20_24)
    0.122708,    # C25::C30 (C25_C29 + C30_C34 + C35_39 + C40_50)
]


def psat(adapter):
    rows, _ = adapter.run_cce_auto(
        min_temp=TEMP_F, max_temp=TEMP_F, num_temps=1,
        min_press=P_MIN, max_press=P_MAX, num_press=25,
    )
    return rows[0]["Saturation Pressure"]


adapter = PVTpAdapter()
adapter.open_model(PVI)
info = adapter.get_model_info()

# 0. Чистим следы прошлых экспериментов
adapter.set("PVT.STREAMBASE[0].CRITTEMP[2]", -116.52)          # Tcrit C1
adapter.set("PVT.STREAMRUN[0].CRITTEMP[2]", -116.52)
adapter.set("PVT.STREAMBASE[0].VOLSHIFTS[2]", -0.220285162)    # shift C1
adapter.set("PVT.STREAMRUN[0].VOLSHIFTS[2]", -0.220285162)

# 1. Читаем исходный состав, проверяем сумму и бэкапим
orig = []
print("Исходный состав (мол.%):")
for i, comp in enumerate(info["components"]):
    tag = f"PVT.STREAMBASE[0].COMPOSITION[{i}]"
    v = float(adapter.get(tag))
    orig.append(v)
    print(f"  {i:2d} {comp['name']:<8} {v:10.4f}")
print(f"  сумма = {sum(orig):.3f}")

backup = {"components": [c["name"] for c in info["components"]],
          "composition": orig}
Path("data/composition_backup.json").write_text(
    json.dumps(backup, indent=2, ensure_ascii=False), encoding="utf-8")
print("Бэкап: data/composition_backup.json\n")

# 2. База до правки
p_base = psat(adapter)
print(f"База (до правки): Psat = {p_base:.2f} psia\n")

# 3. Пишем лабораторный состав
print("Запись лабораторного состава:")
for i, comp in enumerate(info["components"]):
    tag = f"PVT.STREAMBASE[0].COMPOSITION[{i}]"
    adapter.set(tag, LAB[i])
    back = float(adapter.get(tag))
    print(f"  {comp['name']:<8} записали {LAB[i]:9.4f}  прочитали {back:9.4f}")

# 4. Пересчёт
p_new = psat(adapter)
target = 484.549 * 14.503773773
print(f"\nЛабораторный состав: Psat = {p_new:.2f} psia")
print(f"Цель:                {target:.2f} psia")
print(f"Ошибка:              {p_new - target:+.2f} psia  ({(p_new/target-1)*100:+.2f}%)")
