@echo off
echo Starting PC to Phone Clipboard Sync...
echo.
echo Make sure your Android phone is connected via USB with USB debugging enabled.
echo.
python clipboard_sync_adb.py
echo.
echo Script finished. Press any key to exit.
pause > nul