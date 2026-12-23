import pandas as pd

A_FILE = "data/clean/swiggy_vs_zomato_3000_clean.csv"
B_FILE = "data/clean/swiggy_vs_zomato_enriched_clean.csv"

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
b2 = b2[~b2.index.duplicated(keep="first")] #Берем первый вариант при наличии дублей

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