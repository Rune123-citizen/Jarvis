import threading
import tkinter as tk

_root: tk.Tk | None = None
_label: tk.Label | None = None


def _hud_thread():
    global _root, _label
    _root = tk.Tk()
    _root.title("Jarvis HUD")
    _root.attributes("-topmost", True)
    _root.resizable(False, False)

    # small dark window top-right
    _root.configure(bg="#111111")
    _label = tk.Label(
        _root,
        text="Starting Jarvis...",
        fg="#00FFAA",
        bg="#111111",
        font=("Segoe UI", 10),
        padx=10,
        pady=5,
    )
    _label.pack()

    # position top-right
    _root.update_idletasks()
    w = _root.winfo_width()
    h = _root.winfo_height()
    sw = _root.winfo_screenwidth()
    _root.geometry(f"{w}x{h}+{sw - w - 20}+40")

    _root.mainloop()


def initialize_hud():
    """Start HUD in a separate thread."""
    t = threading.Thread(target=_hud_thread, daemon=True)
    t.start()


def show_status(text: str):
    """Update HUD text."""
    global _label, _root
    if _label is None or _root is None:
        return
    try:
        _label.config(text=text)
        _root.update_idletasks()
    except Exception:
        pass
