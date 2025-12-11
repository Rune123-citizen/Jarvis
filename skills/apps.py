import os
import subprocess
import webbrowser
from pathlib import Path
from tkinter import Tk, filedialog

from core.audio import speak
from core.memory import get_app_path, set_app_path

BASE_DIR = Path(__file__).resolve().parent.parent


def _ask_app_path(app_name: str) -> str | None:
    """Ask the user to select an .exe for the given app, and save it."""
    speak(f"I do not know where {app_name} is located. Please select the application executable.")

    root = Tk()
    root.withdraw()
    root.wm_attributes("-topmost", 1)
    filepath = filedialog.askopenfilename(
        title=f"Select executable for {app_name}",
        filetypes=[("Executable", "*.exe"), ("All files", "*.*")]
    )
    root.destroy()

    if not filepath:
        speak("No file selected. I cannot open that.")
        return None

    set_app_path(app_name, filepath)
    return filepath


def open_app(name: str):
    """Open an application by remembered or newly provided path."""
    name = name.lower().strip()
    if not name:
        speak("Which application should I open?")
        return

    path = get_app_path(name)

    if not path or not Path(path).exists():
        path = _ask_app_path(name)
        if not path:
            return

    try:
        subprocess.Popen(path)
        speak(f"Opening {name}.")
    except Exception as e:
        print("Open app error:", e)
        speak(f"Failed to open {name}.")


def open_folder(name: str):
    """Open some common folders by name."""
    name = name.lower().strip()
    user = os.path.expanduser("~")

    if "downloads" in name:
        folder = os.path.join(user, "Downloads")
    elif "documents" in name:
        folder = os.path.join(user, "Documents")
    elif "desktop" in name:
        folder = os.path.join(user, "Desktop")
    else:
        speak("I only know Desktop, Downloads, and Documents for now.")
        return

    try:
        os.startfile(folder)
        speak(f"Opening {name}.")
    except Exception as e:
        print("Open folder error:", e)
        speak("I could not open that folder.")
