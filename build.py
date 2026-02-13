"""
Build script for Staff Allotment System desktop application.

Usage:
    python build.py

Prerequisites:
    pip install pyinstaller

Output:
    dist/StaffAllotment/StaffAllotment.exe   ← launch this
    dist/StaffAllotment/                     ← entire folder to distribute

Notes:
- The 'data/' folder is NOT bundled (it is created at runtime for JSON storage).
- The 'assets/' folder IS bundled (logos and icons needed at startup).
- After building, copy the executable folder anywhere and run StaffAllotment.exe.
- The app creates its 'data/' folder next to the .exe on first run.
"""

import subprocess
import sys
import os


def main():
    print("=" * 60)
    print("  Staff Allotment System — Desktop Build")
    print("=" * 60)

    # Ensure pyinstaller is available
    try:
        import PyInstaller
        print(f"  PyInstaller version: {PyInstaller.__version__}")
    except ImportError:
        print("\n  ERROR: PyInstaller not found.")
        print("  Install it with:  pip install pyinstaller")
        sys.exit(1)

    # Optional: auto-generate .ico from PNG for a proper Windows icon
    ico_path = os.path.join("assets", "allotment_icon.ico")
    png_path = os.path.join("assets", "allotment_icon.png")
    if not os.path.exists(ico_path) and os.path.exists(png_path):
        try:
            from PIL import Image
            img = Image.open(png_path)
            img.save(ico_path, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
            print(f"  Created icon: {ico_path}")
            # Patch the spec file to use the generated icon
            with open("staff_allotment.spec", "r") as f:
                spec = f.read()
            patched = spec.replace(
                "# icon='assets/allotment_icon.ico',  # Uncomment after converting PNG to ICO",
                f"icon='{ico_path}',"
            )
            with open("staff_allotment.spec", "w") as f:
                f.write(patched)
        except Exception as e:
            print(f"  Warning: could not create .ico file: {e}")

    print("\n  Running PyInstaller...")
    result = subprocess.run(
        [sys.executable, "-m", "PyInstaller", "staff_allotment.spec", "--clean", "--noconfirm"],
        check=False
    )

    if result.returncode == 0:
        dist_dir = os.path.join("dist", "StaffAllotment")
        print("\n" + "=" * 60)
        print("  BUILD SUCCESSFUL")
        print(f"  Output folder:  {os.path.abspath(dist_dir)}")
        print(f"  Executable:     {os.path.join(os.path.abspath(dist_dir), 'StaffAllotment.exe')}")
        print("\n  To distribute, zip the entire 'dist/StaffAllotment/' folder.")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("  BUILD FAILED — check the output above for errors.")
        print("=" * 60)
        sys.exit(result.returncode)


if __name__ == "__main__":
    main()
