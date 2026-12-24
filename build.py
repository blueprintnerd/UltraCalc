"""Build dist/UltraCalc.exe (the app) and dist/ultracalc-cli.exe (the terminal version).

Setup, once:  python -m pip install -r requirements.txt pyinstaller
Build:        python build.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def build(script, name, *options):
    subprocess.run([
        sys.executable, "-m", "PyInstaller", str(ROOT / script),
        "--name", name, "--onefile", "--clean", "--noconfirm", "--log-level", "WARN",
        "--distpath", str(ROOT / "dist"),
        "--workpath", str(ROOT / "build" / name),
        "--specpath", str(ROOT / "build"),
        *options,
    ], check=True)


if __name__ == "__main__":
    subprocess.run([sys.executable, "-m", "unittest", "test_ultracalc"], cwd=ROOT, check=True)
    build("guiqt.py", "UltraCalc", "--windowed")
    build("cli.py", "ultracalc-cli", "--console")
    print(f"Done, the exe files are in {ROOT / 'dist'}")
