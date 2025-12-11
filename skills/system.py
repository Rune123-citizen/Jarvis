import os
import subprocess
import psutil
import screen_brightness_control as sbc
from core.audio import speak

# ---------- CONFIRMATION ----------


def ask_confirmation(action: str) -> bool:
    speak(f"Are you sure you want to {action}? Please say yes or no.")
    from core.audio import listen  # avoid circular import at top

    reply = listen(timeout=5, phrase_time_limit=4)
    if not reply:
        speak("I did not hear anything. Cancelled.")
        return False

    if any(x in reply for x in ["yes", "sure", "do it"]):
        return True

    speak("Cancelled.")
    return False


# ---------- POWER ----------


def shutdown():
    if ask_confirmation("shut down the system"):
        speak("Shutting down your PC. Goodbye boss.")
        os.system("shutdown /s /t 0")


def restart():
    if ask_confirmation("restart the system"):
        speak("Restarting now.")
        os.system("shutdown /r /t 0")


# ---------- WIFI / BLUETOOTH ----------


def wifi_on():
    try:
        subprocess.run(
            ["powershell", "-Command", "netsh interface set interface \"Wi-Fi\" admin=ENABLED"],
            capture_output=True,
        )
        speak("Wi-Fi enabled.")
    except Exception as e:
        print("WiFi error:", e)
        speak("I could not enable Wi-Fi.")


def wifi_off():
    try:
        subprocess.run(
            ["powershell", "-Command", "netsh interface set interface \"Wi-Fi\" admin=DISABLED"],
            capture_output=True,
        )
        speak("Wi-Fi disabled.")
    except Exception as e:
        print("WiFi error:", e)
        speak("I could not disable Wi-Fi.")


def bluetooth_on():
    try:
        subprocess.run(
            ["powershell", "-Command", "Start-Service bthserv -ErrorAction SilentlyContinue"],
            capture_output=True,
        )
        speak("Bluetooth turned on.")
    except Exception as e:
        print("Bluetooth on error:", e)
        speak("Bluetooth control failed.")


def bluetooth_off():
    try:
        subprocess.run(
            ["powershell", "-Command", "Stop-Service bthserv -Force -ErrorAction SilentlyContinue"],
            capture_output=True,
        )
        speak("Bluetooth turned off.")
    except Exception as e:
        print("Bluetooth off error:", e)
        speak("Bluetooth control failed.")


# ---------- BRIGHTNESS ----------


def brightness_up():
    try:
        current = sbc.get_brightness(display=0)[0]  # first monitor
        new_level = min(current + 10, 100)
        sbc.set_brightness(new_level)
        speak(f"Brightness increased to {new_level} percent.")
    except Exception as e:
        print("Brightness error:", e)
        speak("Brightness control failed.")


def brightness_down():
    try:
        current = sbc.get_brightness(display=0)[0]
        new_level = max(current - 10, 0)
        sbc.set_brightness(new_level)
        speak(f"Brightness decreased to {new_level} percent.")
    except Exception as e:
        print("Brightness error:", e)
        speak("Brightness control failed.")


# ---------- VOLUME  ----------
# Requires nircmd.exe in PATH or same folder


def _run_nircmd(args: str):
    try:
        os.system(f"nircmd.exe {args}")
    except Exception as e:
        print("Volume error:", e)
        speak("Volume control failed.")


def volume_up():
    _run_nircmd("changesysvolume 5000")
    speak("Volume increased.")


def volume_down():
    _run_nircmd("changesysvolume -5000")
    speak("Volume decreased.")


def volume_mute():
    _run_nircmd("mutesysvolume 2")
    speak("Mute toggled.")


# ---------- INFO / LOCK / SLEEP ----------


def system_info():
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent
    message = f"CPU usage is {cpu} percent. RAM usage is {ram} percent."
    speak(message)


def lock_pc():
    try:
        subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])
        speak("PC locked.")
    except Exception as e:
        print("Lock error:", e)
        speak("I could not lock the PC.")


def sleep_pc():
    try:
        subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"])
        speak("Going to sleep.")
    except Exception as e:
        print("Sleep error:", e)
        speak("I could not put the PC to sleep.")


# ---------- SETTINGS ----------


def open_display_settings():
    subprocess.Popen(["start", "ms-settings:display"], shell=True)
    speak("Opening display settings.")


def open_bluetooth_settings():
    subprocess.Popen(["start", "ms-settings:bluetooth"], shell=True)
    speak("Opening bluetooth settings.")


def open_network_settings():
    subprocess.Popen(["start", "ms-settings:network"], shell=True)
    speak("Opening network settings.")
