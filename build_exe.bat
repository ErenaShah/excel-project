@echo off
echo ============================================================
echo Building CSV File Processor EXE
echo ============================================================
echo.

REM Check if PyInstaller is installed
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo PyInstaller not found. Installing...
    pip install pyinstaller
    echo.
)

REM Clean previous builds
echo Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist CSV_File_Processor.spec del CSV_File_Processor.spec
echo.

REM Build the EXE
echo Building EXE file...
echo This may take a few minutes...
echo.

pyinstaller ^
    --name="CSV_File_Processor" ^
    --onefile ^
    --windowed ^
    --add-data "web;web" ^
    --hidden-import=pandas ^
    --hidden-import=numpy ^
    --hidden-import=eel ^
    --hidden-import=bottle ^
    --hidden-import=bottle_websocket ^
    --icon=NONE ^
    --clean ^
    main_webview.py

echo.
if exist dist\CSV_File_Processor.exe (
    echo ============================================================
    echo SUCCESS! EXE file created successfully!
    echo ============================================================
    echo.
    echo Location: dist\CSV_File_Processor.exe
    echo.
    echo You can now:
    echo  1. Run dist\CSV_File_Processor.exe to test it
    echo  2. Copy the EXE to any Windows computer (no Python needed!)
    echo.
) else (
    echo ============================================================
    echo BUILD FAILED!
    echo ============================================================
    echo.
    echo Please check the error messages above.
    echo.
)

pause