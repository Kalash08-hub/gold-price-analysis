import csv
from datetime import date
from math import isfinite


def load_data(path):
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            day = date.fromisoformat(row["date"])
            price = float(row["gold_close"])
            year = int(row["year"])
            if year != day.year:
                raise ValueError(f"Год не совпадает с датой {day}")
            if not isfinite(price) or price <= 0:
                raise ValueError(f"Ошибка в цене за {day}")
            rows.append((day, price, year))

    rows.sort()
    for i in range(1, len(rows)):
        if rows[i][0] == rows[i - 1][0]:
            raise ValueError(f"Повторяется дата {rows[i][0]}")

    return rows
