# -*- mode: python ; coding: utf-8 -*-
# Staff Allotment System - PyInstaller spec file
# Build command: python build.py  (or: pyinstaller staff_allotment.spec --clean)
# Output: dist/StaffAllotment/StaffAllotment.exe

import os

block_cipher = None

# Collect all customtkinter theme/image files automatically
try:
    import customtkinter
    ctk_path = os.path.dirname(customtkinter.__file__)
    ctk_datas = [(ctk_path, 'customtkinter')]
except ImportError:
    ctk_datas = []

a = Analysis(
    ['app.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        # Bundle the assets folder (logos, icons, images)
        ('assets', 'assets'),
    ] + ctk_datas,
    hiddenimports=[
        # GUI framework
        'customtkinter',
        # Image handling
        'PIL',
        'PIL._imagingtk',
        'PIL.ImageTk',
        'PIL.Image',
        # Data processing
        'pandas',
        'pandas._libs.tslibs.np_datetime',
        'pandas._libs.tslibs.nattype',
        'pandas._libs.tslibs.timedeltas',
        'openpyxl',
        'openpyxl.styles',
        'openpyxl.utils',
        # PDF generation
        'reportlab',
        'reportlab.pdfbase._fontdata',
        'reportlab.pdfbase._fontdata_enc_winansi',
        'reportlab.pdfbase._fontdata_widths_courier',
        'reportlab.pdfbase._fontdata_widths_helvetica',
        'reportlab.pdfbase._fontdata_widths_timesroman',
        'reportlab.graphics.barcode',
        # Calendar widget
        'tkcalendar',
        'babel',
        'babel.numbers',
        'babel.dates',
        # Tkinter extras
        'tkinter',
        'tkinter.ttk',
        'tkinter.messagebox',
        'tkinter.filedialog',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Exclude large unused packages to keep bundle smaller
        'matplotlib',
        'scipy',
        'sklearn',
        'notebook',
        'IPython',
        'pytest',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='StaffAllotment',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,          # No console window — GUI-only app
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon='assets/allotment_icon.ico',  # Uncomment after converting PNG to ICO
    #   To convert: pip install pillow && python -c "
    #   from PIL import Image; img = Image.open('assets/allotment_icon.png');
    #   img.save('assets/allotment_icon.ico')"
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='StaffAllotment',   # Output folder: dist/StaffAllotment/
)
