import datetime
import os
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import Date, create_engine, inspect, text

load_dotenv()

host = os.getenv("DB_HOST")
port = os.getenv("DB_PORT")
name = os.getenv("DB_NAME")
user = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")

missing = [
    var_name for var_name, value in {
        "DB_HOST": host,
        "DB_PORT": port,
        "DB_NAME": name,
        "DB_USER": user,
    }.items() if not value
]
if missing:
    raise RuntimeError(f"Проверьте файл .env, нет  {', '.join(missing)} ")
connection_string = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{name}"


TABLE = os.getenv("DB_TABLE", "restaurants_daria")
CSV_PATH = Path("data/clean/swiggy_vs_zomato_enriched_clean.csv")

log = []
start_time = datetime.datetime.now()
load_date = start_time.date().isoformat()
print("Старт:", start_time.strftime("%H:%M:%S"))

if not CSV_PATH.exists():
    raise RuntimeError(f"Файл не найден ({CSV_PATH}). Сначала запустите clean.py")

print("Читаем очищенный CSV файл")
df = pd.read_csv(CSV_PATH)
df["load_date"] = load_date
log.append(f"Прочитан файл {CSV_PATH} ({df.shape[0]} строк, {df.shape[1]} столбцов)")
print(f"строк: {df.shape[0]}, столбцов: {df.shape[1]}")

print("Загружаем в базу")
engine = create_engine(connection_string, connect_args={"sslmode": "require"})
table_exists = inspect(engine).has_table(TABLE)
log.append(f"Дата загрузки: {load_date}")

if table_exists:
    with engine.begin() as conn:
        deleted = conn.execute(
            text(f"DELETE FROM {TABLE} WHERE load_date = :d"), {"d": load_date}
        ).rowcount
    log.append(f"Удалены старые строки за {load_date}: {deleted}")
    print(f"Удалены старые строки за {load_date}: {deleted}")
else:
    log.append("Данных за сегодня в таблице не было")
    print("Данных за сегодня в таблице не было")

df.to_sql(TABLE, engine, if_exists="append", index=False, dtype={"load_date": Date()})
log.append(f"Данные за {load_date} загружены в таблицу {TABLE} ({len(df)} строк)")


with engine.connect() as conn:
    rows = conn.execute(
        text(f"SELECT COUNT(*) FROM {TABLE} WHERE load_date = :d"), {"d": load_date}
    ).scalar_one()
    total = conn.execute(text(f"SELECT COUNT(*) FROM {TABLE}")).scalar_one()
if rows != len(df):
    raise RuntimeError(f"Число строк не совпало! В CSV {len(df)}, в базе {rows}")
log.append(f"Проверка за {load_date} в CSV {len(df)} строк, в базе {rows} строк")
print(f"За {load_date} в таблице {rows} строк (всего в таблице: {total})")

end_time = datetime.datetime.now()
diff = end_time - start_time

report = []
report.append("Итог по выполнению кода")
report.append("Начало:" + start_time.strftime("%d.%m.%Y %H:%M:%S"))
report.append("Конец:" + end_time.strftime("%d.%m.%Y %H:%M:%S"))
report.append("Длился:" + str(diff).split(".")[0] + " (ч:м:с)")
report.append(" ")
for i, item in enumerate(log, 1):
    report.append(f"  {i}. {item}")

Path("reports").mkdir(exist_ok=True)
report_text = "\n".join(report)

print(report_text)
Path("reports/load_to_db_report.txt").write_text(report_text, encoding="utf-8")
print("Отчет сохранен в reports/load_to_db_report.txt")
