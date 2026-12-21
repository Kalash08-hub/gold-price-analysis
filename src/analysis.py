from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from load_data import load_data


def daily_changes(prices):
    previous = prices[:-1]
    current = prices[1:]
    return (current - previous) / previous * 100


def monthly_means(months, changes):
    means = []
    for month in range(1, 13):
        values = changes[months == month]
        means.append(np.abs(values).mean())
    return means


def year_results(year, days, values):
    lowest = values.argmin()
    highest = values.argmax()
    middle = values[np.abs(values) <= 1]
    return [
        f"{year} год. С {days[0]:%d.%m.%Y} по {days[-1]:%d.%m.%Y}, всего {len(values)} дней.",
        f"Среднее: {values.mean():+.5f} %. Стандартное отклонение: {values.std():.5f} п. п.",
        f"От −1 % до +1 % включительно: {len(middle)} из {len(values)} дней.",
        f"Минимум: {values[lowest]:.5f} % ({days[lowest]:%d.%m.%Y}).",
        f"Максимум: {values[highest]:+.5f} % ({days[highest]:%d.%m.%Y})."
    ]


def draw_bars(names, values, title, xlabel, filename):
    fig, ax = plt.subplots(figsize=(10, 4))
    bars = ax.bar(names, values, width=0.6)
    ax.bar_label(bars, fmt="%.5f", padding=3, fontsize=9)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Средняя величина изменения, %")
    ax.set_ylim(0, max(values) * 1.15)
    fig.tight_layout()
    fig.savefig(charts / filename, dpi=160)
    plt.close(fig)


project = Path(__file__).resolve().parent.parent
charts = project / "charts"
results = project / "results"
charts.mkdir(exist_ok=True)
results.mkdir(exist_ok=True)

rows = load_data(project / "data" / "source.csv")
dates = np.array([row[0] for row in rows])
prices = np.array([row[1] for row in rows])
years = np.array([row[2] for row in rows])

above_average = prices[prices > prices.mean()]
table = np.column_stack((years, prices))
answers = [
    "Анализ динамики цены на золото",
    f"Период: {dates[0]:%d.%m.%Y} – {dates[-1]:%d.%m.%Y}.",
    f"Прочитано строк: {len(rows)}.",
    f"Форма массива цен: {prices.shape}",
    f"Средняя цена закрытия: {prices.mean():.2f} долл. США за тройскую унцию.",
    f"Максимальная цена закрытия: {prices.max():.2f} долл. США за тройскую унцию.",
    f"Дней с ценой выше средней: {len(above_average)}.",
    f"Форма таблицы (год, цена закрытия): {table.shape}",
    "Первые три строки и два столбца:",
    str(table[:3, :2])
]

# Первое изменение относится ко второй дате в файле.
changes = daily_changes(prices)
change_dates = dates[1:]
change_years = years[1:]
answers.append(f"Число дневных изменений: {len(changes)}.")
answers.append(f"Среднее изменение по модулю: {np.abs(changes).mean():.5f} %.")

# Вопрос 1
months = np.array([day.month for day in change_dates])
month_names = ["январь", "февраль", "март", "апрель", "май", "июнь",
               "июль", "август", "сентябрь", "октябрь", "ноябрь", "декабрь"]
names = [name[:3].capitalize() for name in month_names]
means = monthly_means(months, changes)
best = means.index(max(means))
answers.append("\n1. В каком месяце года цена на золото в среднем изменяется сильнее всего за день?")
answers.append("Среднее абсолютное дневное изменение по месяцам:")
for i in range(12):
    answers.append(f"{month_names[i]}: {means[i]:.5f} %")
answers.append(f"Максимум — {month_names[best]}, {means[best]:.5f} %.")

draw_bars(names, means, "Среднее абсолютное дневное изменение цены золота",
          "Месяц", "01_months.png")

# Вопрос 2
mask_2001 = change_years == 2001
mask_2025 = change_years == 2025
changes_2001 = changes[mask_2001]
changes_2025 = changes[mask_2025]
answers.append("\n2. В каком году разброс дневных процентных изменений цены на золото был выше — в 2001 или 2025 году?")
answers.extend(year_results(2001, change_dates[mask_2001], changes_2001))
answers.extend(year_results(2025, change_dates[mask_2025], changes_2025))
if changes_2025.std() > changes_2001.std():
    answers.append("В 2025 году разброс был выше.")
elif changes_2025.std() < changes_2001.std():
    answers.append("В 2001 году разброс был выше.")
else:
    answers.append("Разброс в обоих годах одинаковый.")

fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
for year in [2001, 2025]:
    mask = change_years == year
    values = changes[mask]
    year_prices = prices[years == year]
    days = np.arange(1, len(year_prices) + 1)
    axes[0].scatter(days, values, s=14, alpha=0.65, label=str(year))
    axes[1].plot(days, year_prices / year_prices[0] * 100, label=str(year))

axes[0].set_title("Разброс дневных изменений цены золота")
axes[0].set_ylabel("Дневное изменение, %")
axes[0].axhline(0, color="gray", linewidth=0.8)
axes[1].set_title("Цена закрытия в начале каждого года принята за 100")
axes[1].set_ylabel("Цена, % от начальной")
axes[1].set_xlabel("Номер торгового дня в году")
for ax in axes:
    ax.legend()
    ax.set_axisbelow(True)
    ax.grid(axis="y", alpha=0.4)
fig.tight_layout()
fig.savefig(charts / "02_years.png", dpi=160)
plt.close(fig)

# Вопрос 3
growth = changes[changes > 0]
fall = np.abs(changes[changes < 0])
zero = changes[changes == 0]
mean_growth = growth.mean()
mean_fall = fall.mean()
answers.append("\n3. Что в среднем сильнее — дневной рост или дневное падение цены на золото?")
answers.append(f"Дней роста: {len(growth)}. Средний рост: {mean_growth:.5f} %.")
answers.append(f"Дней падения: {len(fall)}. Среднее падение по модулю: {mean_fall:.5f} %.")
answers.append(f"Дней без изменения цены: {len(zero)}. Они исключены из сравнения.")
difference = mean_growth - mean_fall
if difference > 0:
    answers.append(f"Рост в среднем сильнее на {difference:.5f} п. п.")
elif difference < 0:
    answers.append(f"Падение в среднем сильнее на {abs(difference):.5f} п. п.")
else:
    answers.append("Средние величины роста и падения равны.")
answers.append("Разница рассчитана до округления средних значений.")

draw_bars(["Рост", "Падение"], [mean_growth, mean_fall],
          "Средняя величина дневного роста и падения цены золота",
          "Направление изменения", "03_growth_fall.png")

fig, ax = plt.subplots(figsize=(9, 4))
ax.hist(changes, bins=60, edgecolor="black", linewidth=0.5)
ax.set_title("Распределение дневных изменений цены золота")
ax.set_xlabel("Дневное изменение, %")
ax.set_ylabel("Число торговых дней")
ax.set_axisbelow(True)
ax.grid(axis="y", alpha=0.4)
fig.tight_layout()
fig.savefig(charts / "04_distribution.png", dpi=160)
plt.close(fig)

text = "\n".join(answers)
print(text)
with open(results / "answers.txt", "w", encoding="utf-8") as file:
    file.write(text + "\n")
