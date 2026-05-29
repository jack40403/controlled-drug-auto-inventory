# -*- coding: utf-8 -*-
import argparse
import importlib
import subprocess
import sys


MIN_PYTHON = (3, 10)

REQUIRED_PACKAGES = [
    ("customtkinter", ["customtkinter"]),
    ("pyautogui", ["pyautogui"]),
    ("pygetwindow", ["pygetwindow"]),
    ("pyperclip", ["pyperclip"]),
    ("pywin32", ["win32api", "win32con"]),
    ("Pillow", ["PIL"]),
    ("opencv-python", ["cv2"]),
]


def check_python():
    version = sys.version_info
    if version < MIN_PYTHON:
        current = f"{version.major}.{version.minor}.{version.micro}"
        required = ".".join(str(part) for part in MIN_PYTHON)
        print(f"[ERROR] Python {required}+ is required. Current version: {current}")
        return False

    print(f"[OK] Python {version.major}.{version.minor}.{version.micro}")
    return True


def check_pip():
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "--version"],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        print("[OK] pip is available")
        return True
    except subprocess.CalledProcessError:
        print("[WARN] pip is not available. Trying ensurepip...")

    try:
        subprocess.run([sys.executable, "-m", "ensurepip", "--upgrade"], check=True)
        print("[OK] pip installed by ensurepip")
        return True
    except subprocess.CalledProcessError:
        print("[ERROR] pip is unavailable and ensurepip failed")
        return False


def missing_packages():
    missing = []
    for package_name, import_names in REQUIRED_PACKAGES:
        package_missing = False
        for import_name in import_names:
            try:
                importlib.import_module(import_name)
            except Exception as exc:
                print(f"[MISSING] {package_name} ({import_name}: {exc})")
                package_missing = True
                break

        if package_missing:
            missing.append(package_name)
        else:
            print(f"[OK] {package_name}")

    return missing


def install_packages(packages):
    if not packages:
        print("[OK] All required packages are installed")
        return True

    print("[INFO] Installing missing packages:")
    for package in packages:
        print(f"       - {package}")

    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--upgrade", *packages],
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        print(f"[ERROR] pip install failed with exit code {exc.returncode}")
        return False

    print("[INFO] Rechecking installed packages...")
    still_missing = missing_packages()
    if still_missing:
        print("[ERROR] Some packages are still missing:")
        for package in still_missing:
            print(f"        - {package}")
        return False

    print("[OK] Environment is ready")
    return True


def main():
    parser = argparse.ArgumentParser(description="Check and install runtime dependencies.")
    parser.add_argument(
        "--ensure",
        action="store_true",
        help="Install missing packages automatically.",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("Controlled Drug Auto Inventory - Environment Check")
    print("=" * 60)

    if not check_python():
        return 1

    if not check_pip():
        return 1

    missing = missing_packages()
    if missing and not args.ensure:
        print("[INFO] Missing packages found. Run with --ensure to install them.")
        return 1

    if not install_packages(missing):
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
