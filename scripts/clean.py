import datetime
from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
CLEAN_DIR = BASE_DIR / "data" / "clean"
REPORTS_DIR = BASE_DIR / "reports"
FILES = [
    "swiggy_vs_zomato_3000.csv",
    "swiggy_vs_zomato_enriched.csv",
]

log = []

start_time = datetime.datetime.now()
print("Начало:", start_time.strftime("%H:%M:%S"))

CLEAN_DIR.mkdir(exist_ok=True)
log.append("Создана папка data/clean")
REPORTS_DIR.mkdir(exist_ok=True)

for name in FILES:
    df = pd.read_csv(RAW_DIR / name)
    print("Строк:", len(df))
    log.append(f"{name}: прочитано {len(df)} строк")

    text_cols = df.select_dtypes(include="object").columns
    for col in text_cols:
        df[col] = df[col].str.strip()
    log.append(f"{name}: удалены лишние пробелы")

    dup = df.duplicated().sum()
    df = df.drop_duplicates()
    log.append(f"{name}: удалено {dup} дублей")

    mis = df.isna().sum().sum()
    log.append(f"{name}: найдено {mis} пропусков")

    result = CLEAN_DIR / name.replace(".csv", "_clean.csv")
    df.to_csv(result, index=False)
    log.append(f"{name}: файл сохранен, {result.name} ({len(df)} строк)")

end_time = datetime.datetime.now()
diff = end_time - start_time

report = []
report.append("Итог по выполнению кода")
report.append("Начало: " + start_time.strftime("%d.%m.%Y %H:%M:%S"))
report.append("Конец: " + end_time.strftime("%d.%m.%Y %H:%M:%S"))
report.append("Длился: " + str(diff).split(".")[0] + " (ч:м:с)")
report.append(" ")
for i, item in enumerate(log, 1):
    report.append(f"  {i}. {item}")

report_text = "\n".join(report)
print("\n" + report_text)

report_path = REPORTS_DIR / "clean_report.txt"
report_path.write_text(report_text, encoding="utf-8")
print(f"\nОтчет сохранен в {report_path}")