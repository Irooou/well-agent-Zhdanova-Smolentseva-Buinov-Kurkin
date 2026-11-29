"""Выгрузка демо-модели в наш Excel: все 20 компонент."""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from pvtp_adapter import PVTpAdapter

PVI = r"C:\Temp\Example1_Oil_Sample.pvi"

PROPS = {
    "mole_fraction": None,                 # возьмём из get_model_info
    "MW":              "MOLEWT",
    "Tcrit_F":         "CRITTEMP",
    "Pcrit_psia":      "CRITPRESS",
    "Vcrit_ft3_lb":    "CRITVOL",
    "parachor":        "PARACHOR",
    "spec_gravity":    "SPECGRAV",
    "volume_shift":    "VOLSHIFTS",
}

# недостающие свойства — перебираем кандидатов
ACENTRIC = ["ACENTFAC", "ACENTRICITY", "ACENTFACT", "AF",
            "ACENTRIC_F", "OMEGA", "OMG", "W", "ACFCTR"]
TBOIL = ["BPT", "BOILTEMP", "NORMBOILTEMP", "TBP", "NBPTEMP",
         "TB", "BOIL", "BPOINT"]


def find_tag(adapter, candidates, idx):
    for name in candidates:
        tag = f"PVT.STREAMBASE[0].{name}[{idx}]"
        try:
            value = adapter.get(tag)
            if value not in ("", None):
                return tag, value
        except Exception:
            pass
    return None, None


adapter = PVTpAdapter()
adapter.open_model(PVI)
info = adapter.get_model_info()

rows = []
for i, comp in enumerate(info["components"]):
    row = {"i": i, "name": comp["name"]}
    for col, prop in PROPS.items():
        if prop is None:
            row[col] = comp["mole_fraction"]
            continue
        row[col] = adapter.get(f"PVT.STREAMBASE[0].{prop}[{i}]")
    row["acentric"], row["acentric_tag"] = find_tag(adapter, ACENTRIC, i)
    row["Tboil_F"], row["tboil_tag"] = find_tag(adapter, TBOIL, i)
    rows.append(row)

df = pd.DataFrame(rows)
print(df.to_string(index=False))

# единственные теги-победители — чтобы зафиксировать имена
for col in ("acentric_tag", "tboil_tag"):
    found = [t for t in df[col] if t]
    print(f"{col}: {found[0] if found else 'НЕ НАЙДЕН'}")

out = ROOT / "data" / "our_model.xlsx"
out.parent.mkdir(exist_ok=True)
df.to_excel(out, index=False, sheet_name="Состав EOS")
print("Сохранено:", out)
