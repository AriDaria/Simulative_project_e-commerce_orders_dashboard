import datetime
from pathlib import Path
import pandas as pd

start_time = datetime.datetime.now()

BASE_DIR = Path(__file__).resolve().parent.parent
A_FILE = BASE_DIR / "data" / "clean" / "swiggy_vs_zomato_3000_clean.csv"
B_FILE = BASE_DIR / "data" / "clean" / "swiggy_vs_zomato_enriched_clean.csv"
REPORTS_DIR = BASE_DIR / "reports"
REPORTS_DIR.mkdir(exist_ok=True)

a = pd.read_csv(A_FILE)
b = pd.read_csv(B_FILE)

print("Размер: a - ", a.shape, "и b - ", b.shape)
only_a = [c for c in a.columns if c not in b.columns]
only_b = [c for c in b.columns if c not in a.columns]
print("Столбцы только в 3000:", only_a)
print("Столбцы только в enriched:", only_b)

common_cols = [c for c in a.columns if c in b.columns]
print("Общих столбцов:", len(common_cols))

a2 = a.set_index("restaurant_id")
b2 = b.set_index("restaurant_id")

dup = b2.index.duplicated().sum()
print("Дубликатов id в enriched:", dup)
b2 = b2[~b2.index.duplicated(keep="first")]  # берем первый вариант при наличии дублей

mis = set(a2.index) - set(b2.index)
print("id из 3000, которых нет в enriched:", len(mis))

b3 = b2.reindex(a2.index)
print("Строк без пары:", int(b3.isna().any(axis=1).sum()))

diffs = {}
for col in common_cols:
    if col == "restaurant_id":
        continue
    left = a2[col].reset_index(drop=True)
    right = b3[col].reset_index(drop=True)
    not_equal = ~(left.astype(str) == right.astype(str))
    n = int(not_equal.sum())
    if n != 0:
        diffs[col] = n

print("Столбцов с различиями:", len(diffs))
for col, n in diffs.items():
    print(f"  {col}: {n} строк различаются")

if not diffs:
    print("Файлы полностью совпадают, основной файл - enriched")

report = []
report.append("Итог по сравнению файлов")
report.append("Время: " + start_time.strftime("%d.%m.%Y %H:%M:%S"))
report.append(" ")
report.append(f"Файл A: {A_FILE.name} ({a.shape[0]} строк, {a.shape[1]} столбцов)")
report.append(f"Файл B: {B_FILE.name} ({b.shape[0]} строк, {b.shape[1]} столбцов)")
report.append(f"Общих столбцов: {len(common_cols)}")
if only_a:
    report.append(f"Столбцы только в A: {', '.join(only_a)}")
if only_b:
    report.append(f"Столбцы только в B: {', '.join(only_b)}")
report.append(f"Дубликатов id в enriched: {int(dup)}")
report.append(f"id из 3000 без пары в enriched: {len(mis)}")
report.append(f"Строк без пары после выравнивания: {int(b3.isna().any(axis=1).sum())}")

if diffs:
    report.append(f"Столбцов с различиями: {len(diffs)}")
    for col, n in diffs.items():
        report.append(f"  {col}: {n} строк различаются")
else:
    report.append("Различий в общих столбцах нет файлы совпадают, основной файл - enriched")

report_text = "\n".join(report)
print("\n" + report_text)

report_path = REPORTS_DIR / "compare_report.txt"
report_path.write_text(report_text, encoding="utf-8")
print(f"\nОтчет сохранен в {report_path}")