# PC to Phone Clipboard Sync

This project provides two methods to access your PC's clipboard content from your phone:

1. **ADB Method**: Sync clipboard content directly to your Android phone using ADB
2. **Web Server Method**: Access clipboard content via a web interface (Recommended)

## Web Server Method (Recommended)

The web server method is easier to set up and works with any device that can access your local network.

### Prerequisites

1. **Python 3.x**: Download from [Python.org](https://www.python.org/downloads/)
2. **Python packages**: `pyperclip`, `flask`

### Setup

1. Install Python 3.x from [Python.org](https://www.python.org/downloads/)
   - During installation, make sure to check "Add Python to PATH"

2. Install Python Requirements
   You can install the required Python packages in one of two ways:
   
   **Option A: Using pip directly**
   ```bash
   pip install pyperclip flask
   ```
   
   **Option B: Using the included batch file (Windows)**
   - Double-click `install_requirements.bat` to install the required packages

### Usage

1. Run the clipboard server:
   - **Option A**: Run from command line:
     ```bash
     python clipboard_server.py
     ```
   - **Option B**: Double-click `run_server.bat` (Windows)

2. Access the clipboard from any device on the same network:
   - From your PC: http://localhost:5000 or http://127.0.0.1:5000
   - From your phone: http://YOUR_PC_IP_ADDRESS:5000
     (Replace YOUR_PC_IP_ADDRESS with your computer's IP address)

3. The web interface will automatically update when you copy new content to your clipboard

## ADB Method (Alternative)

If you prefer the original ADB method, follow these steps:

### Prerequisites

1. **ADB (Android Debug Bridge)**: Download from [Android Platform Tools](https://developer.android.com/studio/releases/platform-tools)
2. **Python 3.x**: Download from [Python.org](https://www.python.org/downloads/)
3. **Python packages**: `pyperclip`, `watchdog`
4. **Android phone** with USB debugging enabled

### Setup

1. Install Python 3.x from [Python.org](https://www.python.org/downloads/)
   - During installation, make sure to check "Add Python to PATH"

2. Install ADB
   - Download Android Platform Tools from the link above
   - Extract and add the folder containing `adb.exe` to your system PATH

3. Enable USB Debugging on your Android phone
   - Go to Settings > About Phone
   - Tap "Build Number" 7 times to enable Developer Options
   - Go to Settings > Developer Options
   - Enable "USB Debugging"

4. Install Python Requirements
   You can install the required Python packages in one of two ways:
   
   **Option A: Using pip directly**
   ```bash
   pip install pyperclip watchdog
   ```
   
   **Option B: Using the included batch file (Windows)**
   - Double-click `install_requirements.bat` to install the required packages

### Usage

1. Connect your Android phone to your PC via USB
2. Run the Python script:
   - **Option A**: Run from command line:
     ```bash
     python copy.py
     ```
   - **Option B**: Double-click `run_clipboard_sync.bat` (Windows)

3. The script will monitor your clipboard and automatically sync any copied text to your phone

## How it Works

### Web Server Method
- The server continuously monitors your PC's clipboard
- When content changes, it's made available via a web interface
- Any device on the same network can access the content

### ADB Method
- The script monitors your PC's clipboard for changes
- When the clipboard content changes, it sends the new content to your connected Android device
- The content is set to the phone's clipboard, making it available for pasting

## Limitations

- Both methods currently only support text content (not images or other clipboard formats)
- The ADB method requires your phone to be connected via USB with debugging enabled
- The web server method requires both devices to be on the same network

## Troubleshooting

### Web Server Method
- If you can't access the server from your phone, check your firewall settings
- Make sure both devices are on the same network
- Find your PC's IP address by running `ipconfig` in command prompt

### ADB Method
- If you get "ADB not found" error, make sure ADB is installed and added to your PATH
- If your phone isn't detected, verify USB debugging is enabled and the cable is properly connected
- Some Android versions may require additional permissions for clipboard access
- If Python is not found, make sure it was installed with the "Add Python to PATH" option checked