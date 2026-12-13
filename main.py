"""Runner utama pipeline proyek geospasial (src/01..06) dan opsional dashboard."""

import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DASHBOARD_APP = ROOT / "app.py"

PIPELINE_SCRIPTS = [
    "01_generate_data.py",
    "02_preprocessing.py",
    "03_analysis.py",
    "04_visualisasi.py",
    "05_static_figs.py",
    "06_laporan.py",
]


def run_script(script_name: str) -> None:
  script_path = SRC / script_name
  if not script_path.exists():
    raise FileNotFoundError(f"Skrip tidak ditemukan: {script_path}")
  print(f"\n=== Menjalankan {script_name} ===")
  subprocess.run([sys.executable, str(script_path)], cwd=ROOT, check=True)


def main() -> None:
  parser = argparse.ArgumentParser(
      description="Jalankan pipeline data & laporan geospasial."
  )
  parser.add_argument(
      "--skip-generate",
      action="store_true",
      help="Lewati 01_generate_data.py (pakai data yang sudah ada di data/raw).",
  )
  parser.add_argument(
      "--dash",
      action="store_true",
      help="Jalankan app.py setelah pipeline selesai.",
  )
  args = parser.parse_args()

  for script in PIPELINE_SCRIPTS:
    if args.skip_generate and script == "01_generate_data.py":
      continue
    run_script(script)

  if args.dash:
    if not DASHBOARD_APP.exists():
      raise FileNotFoundError(f"Dashboard tidak ditemukan: {DASHBOARD_APP}")
    print("\n=== Menjalankan app.py ===")
    subprocess.run([sys.executable, str(DASHBOARD_APP)], cwd=ROOT, check=True)


if __name__ == "__main__":
  main()