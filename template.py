import os
from pathlib import Path

list_of_files = [
    "data/raw",
    "data/processed",
    "data/eval_database.json",
    "reports/",
    "benchmark_results.csv",
    "benchmark_results.md",
    "src/__init__.py",
    "src/config.py",
    "src/generate_data.py"
    "src/ingestion.py",
    "src/generator.py",
    "src/evaluate.py",
    "src/retriever.py",
    "app.py",
    ".env",
    ".gitignore",
    "requirements.txt",
    "README.md"
]

for filepath in list_of_files:
    filepath = Path(filepath)
    filedir, filename = os.path.split(filepath)

    if filedir != "":
        os.makedirs(filedir, exist_ok = True)

    if (not os.path.exists(filepath)) or os.path.getsize(filepath == 0):
        with open(filepath, "w") as f:
            pass
    else:
        print(f"File already exists: {filepath}")

print("All project files and folders created succesfully")