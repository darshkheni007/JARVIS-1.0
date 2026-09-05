from pathlib import Path

PYTHON_EXE = r"C:\Users\DARSH\AppData\Local\Python\pythoncore-3.14-64\python.exe"
PROJECT_ROOT = Path(__file__).resolve().parent
BAT_FILE = PROJECT_ROOT / "start_jarvis.bat"


def main():
    content = f'@echo off\ncd /d "{PROJECT_ROOT}"\n"{PYTHON_EXE}" "{PROJECT_ROOT / "main.py"}"\n'
    BAT_FILE.write_text(content, encoding="utf-8")

    print("Created:", BAT_FILE)
    print()
    print("To start Jarvis manually, double-click start_jarvis.bat.")
    print("To start Jarvis with Windows:")
    print("1. Press Win + R")
    print("2. Type: shell:startup")
    print("3. Copy start_jarvis.bat into that folder")


if __name__ == "__main__":
    main()
