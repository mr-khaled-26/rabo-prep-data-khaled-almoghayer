import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

for script in [
    "01_bronze.py",
    "02_silver.py",
    "03_gold.py"
]:
    print(f"Running {script}", flush=True)

    subprocess.run(
        [sys.executable, str(BASE_DIR / script)],
        check=True
    )

print("Data pipeline completed successfully")