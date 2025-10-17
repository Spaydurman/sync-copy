@echo off
echo Installing required Python packages...
python -m pip install pyperclip watchdog flask
if %ERRORLEVEL% == 0 (
    echo.
    echo Required packages installed successfully!
    echo.
    echo For ADB sync: Make sure you have ADB installed and your Android phone connected.
    echo For web sync: You can now run the clipboard server.
    echo See README.md for instructions.
) else (
    echo.
    echo Error installing packages. Make sure Python is installed and in your PATH.
    echo You can download Python from https://www.python.org/downloads/
)
echo.
pause