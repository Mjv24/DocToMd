@echo off
setlocal EnableDelayedExpansion

echo ================================================
echo   DocToMD  --  Build Script
echo ================================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH.
    pause
    exit /b 1
)
echo [OK] Python found.

pandoc --version >nul 2>&1
if errorlevel 1 (
    echo [WARNING] Pandoc not found. DOCX conversion needs Pandoc on target machine.
) else (
    echo [OK] Pandoc found.
)

echo.
echo [1/4] Upgrading pip...
python -m pip install --upgrade pip --quiet

echo [2/4] Installing dependencies (PyQt5 + pdfminer.six)...
pip install PyQt5 "pdfminer.six>=20221105" --quiet
if errorlevel 1 (
    echo [ERROR] Dependency install failed.
    pause
    exit /b 1
)
echo [OK] Dependencies installed.

echo.
echo [3/4] Installing PyInstaller...
pip install pyinstaller --quiet
if errorlevel 1 (
    echo [ERROR] PyInstaller install failed.
    pause
    exit /b 1
)
echo [OK] PyInstaller ready.

echo.
echo [4/4] Building exe...
if exist dist  rmdir /s /q dist
if exist build rmdir /s /q build
if exist DocToMD.spec del /q DocToMD.spec

pyinstaller --onefile --windowed --name "DocToMD" --hidden-import=pdfminer --hidden-import=pdfminer.high_level --hidden-import=pdfminer.layout --hidden-import=pdfminer.pdfpage --hidden-import=pdfminer.pdfinterp --hidden-import=pdfminer.converter --hidden-import=pdfminer.pdfdocument --hidden-import=pdfminer.pdfparser --hidden-import=pdfminer.pdftypes --hidden-import=pdfminer.utils --hidden-import=pdfminer.cmapdb --hidden-import=pdfminer.encodingdb --hidden-import=charset_normalizer --collect-all pdfminer main.py

if errorlevel 1 (
    echo [ERROR] Build failed.
    pause
    exit /b 1
)

echo.
echo ================================================
if exist "dist\DocToMD.exe" (
    echo   BUILD SUCCESSFUL  --  dist\DocToMD.exe
    echo.
    echo   PDF  conversion: works standalone
    echo   DOCX conversion: needs Pandoc on target machine
    echo   https://pandoc.org/installing.html
) else (
    echo   [ERROR] dist\DocToMD.exe not created.
)
echo ================================================
echo.
pause
