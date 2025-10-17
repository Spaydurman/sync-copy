@echo off
echo Starting Clipboard Server...
echo.
echo Access the clipboard at: http://localhost:5000
echo To access from other devices, use your computer's IP address
echo.
python clipboard_server.py
echo.
echo Server stopped. Press any key to exit.
pause > nul