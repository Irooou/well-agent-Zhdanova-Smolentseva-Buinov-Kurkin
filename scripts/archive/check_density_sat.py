"""Плотность финальной модели в окрестности Psat + сравнение с эталоном."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PSI = 14.503773773

ours = pd.read_csv(ROOT / "data" / "cce_final_model.csv")
ours["P_bar"] = ours["Pressure"] / PSI
psat = ours["Saturation Pressure"].iloc[0] / PSI
print(f"Psat модели: {psat:.3f} бар\n")

# Первые точки выше Psat — там система однофазная
near = ours[(ours["P_bar"] > psat)].head(2)
for _, r in near.iterrows():
    print(f"P = {r['P_bar']:.1f} бар: "
          f"газ {r['Gas Density (EOS)']:.2f}, "
          f"нефть(EOS) {r['Oil Density (EOS) ']:.2f}, "
          f"нефть(Katz) {r['Oil Density (S.Katz)']:.2f} кг/м3")
print("\nЛаборатория при Psat: 317.876 кг/м3")
