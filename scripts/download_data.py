import datetime
import shutil
from pathlib import Path
import kagglehub

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
REPORTS_DIR = BASE_DIR / "reports"
DATASET = "shambhurajejagadale/swiggy-vs-zomato-platform-comparison-dataset"
FILES = {"swiggy_vs_zomato_3000.csv", "swiggy_vs_zomato_enriched.csv"}

log = []
start_time = datetime.datetime.now()
print("Старт:", start_time.strftime("%H:%M:%S"))

RAW_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(exist_ok=True)

existing = {f.name for f in RAW_DIR.glob("*.csv")}
if FILES.issubset(existing):
    for name in sorted(FILES):
        print("-", name)
    log.append("Файлы уже есть в data/raw")
else:
    dataset_dir = kagglehub.dataset_download(DATASET)

    copied = []
    for f in Path(dataset_dir).rglob("*.csv"):
        if f.name in FILES:
            shutil.copy(f, RAW_DIR / f.name)
            copied.append(f.name)
            print("Скопирован", f.name)

    log.append(f"{DATASET} скачан: {', '.join(copied)}")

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

report_path = REPORTS_DIR / "download_report.txt"
report_path.write_text(report_text, encoding="utf-8")
print(f"\nОтчет сохранен в {report_path}")