#!/usr/bin/env python3
"""
Setup checker for PC to Phone Clipboard Sync
This script checks if all prerequisites are met for the clipboard sync to work.
"""

import subprocess
import sys
import os

def check_python():
    """Check if Python is installed and accessible"""
    try:
        result = subprocess.run([sys.executable, "--version"], 
                              capture_output=True, text=True, timeout=5)
        print(f"✓ Python detected: {result.stdout.strip()}")
        return True
    except:
        print("✗ Python not found. Please install Python from https://www.python.org/downloads/")
        print("  During installation, make sure to check 'Add Python to PATH'")
        return False

def check_pip():
    """Check if pip is available"""
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "--version"], 
                              capture_output=True, text=True, timeout=5)
        print(f"✓ Pip detected: {result.stdout.strip()}")
        return True
    except:
        print("✗ Pip not found. This is usually included with Python installations.")
        return False

def check_python_packages():
    """Check if required Python packages are installed"""
    missing_packages = []
    
    try:
        import pyperclip
        print("✓ pyperclip package is installed")
    except ImportError:
        missing_packages.append("pyperclip")
    
    try:
        import watchdog
        print("✓ watchdog package is installed")
    except ImportError:
        missing_packages.append("watchdog")
    
    if missing_packages:
        print(f"✗ Missing Python packages: {', '.join(missing_packages)}")
        print("  You can install them by running: python -m pip install pyperclip watchdog")
        print("  Or run: install_requirements.bat (on Windows)")
        return False
    else:
        return True

def check_adb():
    """Check if ADB is available in the system"""
    try:
        result = subprocess.run(['adb', 'version'], 
                              capture_output=True, 
                              text=True, 
                              timeout=5)
        if result.returncode == 0:
            print(f"✓ ADB detected: {result.stdout.strip()}")
            return True
        else:
            print("✗ ADB not working properly")
            return False
    except FileNotFoundError:
        print("✗ ADB (Android Debug Bridge) not found.")
        print("  Download from: https://developer.android.com/studio/releases/platform-tools")
        print("  Extract and add the folder containing 'adb.exe' to your system PATH")
        return False
    except Exception as e:
        print(f"✗ Error checking ADB: {e}")
        return False
    
    def check_device_connection():
        """Check if any Android device is connected"""
        try:
            result = subprocess.run(['adb', 'devices'],
                                  capture_output=True,
                                  text=True,
                                  timeout=5)
            if 'device' not in result.stdout or 'List of devices' not in result.stdout:
                print("✗ No Android device found. Please connect your phone via USB and enable USB debugging.")
                return False
            else:
                devices = [line for line in result.stdout.split('\n') if '\tdevice' in line and 'List of devices' not in line]
                if not devices:
                    print("✗ No connected Android devices found. Please check your connection and USB debugging settings.")
                    return False
                else:
                    print(f"✓ Connected devices: {devices}")
                    return True
        except Exception as e:
            print(f"✗ Error checking connected devices: {e}")
            return False
    
    def main():
        print("PC to Phone Clipboard Sync - Setup Checker")
        print("="*50)
        print("This script will check if all prerequisites are met.\n")
        
        all_checks_passed = True
        
        print("1. Checking Python installation:")
        if not check_python():
            all_checks_passed = False
        
        print("\n2. Checking pip availability:")
        if not check_pip():
            all_checks_passed = False
        
        print("\n3. Checking required Python packages:")
        if not check_python_packages():
            all_checks_passed = False
        
        print("\n4. Checking ADB installation:")
        if not check_adb():
            all_checks_passed = False
        
        print("\n5. Checking Android device connection:")
        if not check_device_connection():
            all_checks_passed = False
        
        print("\n" + "="*50)
        if all_checks_passed:
            print("✓ All checks passed! You're ready to use the clipboard sync.")
            print("\nTo start the sync, run: python clipboard_sync_adb.py")
            print("Or double-click: run_clipboard_sync.bat")
        else:
            print("✗ Some checks failed. Please follow the instructions above to fix the issues.")
            print("\nSee README.md for detailed setup instructions.")
        
        print("\nPress Enter to exit...")
        input()
    
    if __name__ == "__main__":
        main()