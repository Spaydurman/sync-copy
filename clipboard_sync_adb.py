# clipboard_sync.py
import subprocess
import time
import sys
import os

def check_python():
    """Check if Python is available"""
    try:
        import sys
        print(f"Python {sys.version} detected")
        return True
    except:
        print("Python is not installed or not accessible.")
        print("Please install Python from https://www.python.org/downloads/")
        print("During installation, make sure to check 'Add Python to PATH'")
        return False

def check_dependencies():
    """Check if required modules are available"""
    missing_deps = []
    
    try:
        import pyperclip
    except ImportError:
        missing_deps.append("pyperclip")
    
    try:
        import watchdog
    except ImportError:
        missing_deps.append("watchdog")
    
    if missing_deps:
        print(f"Missing dependencies: {', '.join(missing_deps)}")
        print("Please install them using: pip install pyperclip watchdog")
        print("Or run: python -m pip install pyperclip watchdog")
        return False
    
    return True

def check_adb():
    """Check if ADB is available in the system"""
    try:
        result = subprocess.run(['adb', 'version'],
                              capture_output=True,
                              text=True,
                              timeout=5)
        return result.returncode == 0
    except FileNotFoundError:
        print("ADB (Android Debug Bridge) not found. Please install ADB and add it to your PATH.")
        print("You can download ADB from: https://developer.android.com/studio/releases/platform-tools")
        return False
    except Exception as e:
        print(f"Error checking ADB: {e}")
        return False

def check_device_connection():
    """Check if any Android device is connected"""
    try:
        result = subprocess.run(['adb', 'devices'],
                              capture_output=True,
                              text=True,
                              timeout=5)
        if 'device' not in result.stdout or 'List of devices' not in result.stdout:
            print("No Android device found. Please connect your phone via USB and enable USB debugging.")
            return False
        else:
            devices = [line for line in result.stdout.split('\n') if '\tdevice' in line and 'List of devices' not in line]
            if not devices:
                print("No connected Android devices found. Please check your connection and USB debugging settings.")
                return False
            else:
                print(f"Connected devices: {devices}")
                return True
    except Exception as e:
        print(f"Error checking connected devices: {e}")
        return False

def get_clipboard_content():
    """Get current clipboard content"""
    try:
        import pyperclip
        content = pyperclip.paste()
        return content
    except Exception as e:
        print(f"Error reading clipboard: {e}")
        return ""

def set_phone_clipboard(text):
    """Set clipboard content on connected Android device"""
    try:
        # Encode the text to handle special characters
        encoded_text = text.replace("'", "\\'")  # Escape single quotes
        
        # Use ADB to set the clipboard on the connected Android device
        cmd = f"adb shell am broadcast -a clipper.set -e text '{encoded_text}'"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
        
        # Alternative method using input text if clipboard setting doesn't work
        if result.returncode != 0:
            # Clear clipboard first by setting it to empty
            subprocess.run("adb shell am broadcast -a clipper.set -e text ''",
                         shell=True, capture_output=True, text=True, timeout=5)
            
            # For setting clipboard, we might need to use input text method
            # This requires the device to have a text input field focused
            encoded_text_for_input = encoded_text.replace(' ', '%s').replace('\n', '%n')
            subprocess.run(f"adb shell input text '{encoded_text_for_input}'",
                         shell=True, capture_output=True, text=True, timeout=5)
        
        print(f"Synced to phone: {text[:50]}..." if len(text) > 50 else f"Synced to phone: {text}")
        return True
    except subprocess.TimeoutExpired:
        print("ADB command timed out. Make sure your phone is connected and ADB is working.")
        return False
    except Exception as e:
        print(f"Error syncing to phone: {e}")
        return False

def monitor_clipboard(interval=1):
    """Monitor clipboard changes and sync to phone"""
    print("Starting clipboard sync to phone...")
    print("Press Ctrl+C to stop.")
    
    # Get initial clipboard content
    last_clipboard_content = get_clipboard_content()
    
    try:
        while True:
            current_content = get_clipboard_content()
            
            # Check if clipboard content has changed
            if current_content != last_clipboard_content:
                print(f"Clipboard changed: {current_content[:50]}..." if len(current_content) > 50 else f"Clipboard changed: {current_content}")
                
                # Sync to phone
                if set_phone_clipboard(current_content):
                    last_clipboard_content = current_content
            
            time.sleep(interval)
            
    except KeyboardInterrupt:
        print("\nClipboard sync stopped.")

def main():
    print("PC to Phone Clipboard Sync")
    print("="*30)
    
    # Check Python installation
    if not check_python():
        return
    
    # Check dependencies
    if not check_dependencies():
        return
    
    # Check ADB availability
    if not check_adb():
        return
    
    # Check device connection
    if not check_device_connection():
        return
    
    # All checks passed, start monitoring
    monitor_clipboard()

if __name__ == "__main__":
    main()
