import subprocess
import os
import psutil
from core.audio import speak
from pathlib import Path

# ---- WiFi ----
def wifi_on():
    try:
        subprocess.run("netsh interface set interface Wi-Fi enabled", shell=True)
        speak("Wi-Fi enabled.")
    except:
        speak("I could not enable Wi-Fi.")

def wifi_off():
    try:
        subprocess.run("netsh interface set interface Wi-Fi disabled", shell=True)
        speak("Wi-Fi disabled.")
    except:
        speak("I could not disable Wi-Fi.")

# ---- Bluetooth ----
def bt_on():
    try:
        subprocess.run("powershell -command \"Start-Service bthserv\"", shell=True)
        speak("Bluetooth turned on.")
    except:
        speak("Failed to turn on Bluetooth.")

def bt_off():
    try:
        subprocess.run("powershell -command \"Stop-Service bthserv\"", shell=True)
        speak("Bluetooth turned off.")
    except:
        speak("Failed to turn off Bluetooth.")

# ---- Brightness ----
def brightness_up():
    subprocess.run("powershell (Get-CimInstance -Namespace root/WMI -ClassName WmiMonitorBrightnessMethods).WmiSetBrightness(1,(Get-CimInstance -Namespace root/WMI -ClassName WmiMonitorBrightness).CurrentBrightness+20)", shell=True)
    speak("Brightness increased.")

def brightness_down():
    subprocess.run("powershell (Get-CimInstance -Namespace root/WMI -ClassName WmiMonitorBrightnessMethods).WmiSetBrightness(1,(Get-CimInstance -Namespace root/WMI -ClassName WmiMonitorBrightness).CurrentBrightness-20)", shell=True)
    speak("Brightness decreased.")

# ---- Battery ----
def battery_status():
    bat = psutil.sensors_battery()
    if bat:
        speak(f"Battery is at {bat.percent} percent.")
    else:
        speak("Battery status not available.")

# ---- Lock / Sleep ----
def lock_pc():
    speak("Locking the PC.")
    subprocess.run("rundll32.exe user32.dll,LockWorkStation")

def sleep_pc():
    speak("Putting PC to sleep.")
    subprocess.run("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")

# ---- Settings Shortcuts ----
def open_display_settings():
    speak("Opening display settings.")
    subprocess.Popen("start ms-settings:display", shell=True)

def open_bluetooth_settings():
    speak("Opening Bluetooth settings.")
    subprocess.Popen("start ms-settings:bluetooth", shell=True)

def open_network_settings():
    speak("Opening network and internet settings.")
    subprocess.Popen("start ms-settings:network", shell=True)
