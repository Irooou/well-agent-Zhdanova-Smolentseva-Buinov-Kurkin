"""График сходимости адаптации Psat для отчёта."""
import matplotlib.pyplot as plt

TARGET = 484.549 * 14.503773773

labels = ["Исходная\nмодель", "После ввода\nлаб. состава",
          "После подбора\nTcrit(C1)", "Лаборатория\n(цель)"]
values = [3411.03, 7878.78, 7027.93, TARGET]
colors = ["#c0504d", "#4f81bd", "#9bbb59", "#333333"]

fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(labels, values, color=colors)
ax.axhline(TARGET, color="#333333", linestyle="--", linewidth=1)
for bar, v in zip(bars, values):
    ax.text(bar.get_x() + bar.get_width() / 2, v + 80, f"{v:,.0f}",
            ha="center", fontsize=11)
ax.set_ylabel("Psat, psia")
ax.set_title("Адаптация модели: давление насыщения при 109 °C")
ax.set_ylim(0, 8800)
plt.tight_layout()
plt.savefig("data/psat_adaptation_chart.png", dpi=200)
print("Сохранено: data/psat_adaptation_chart.png")
