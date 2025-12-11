import time

from core.audio import speak, listen
from core.brain import parse_intent
from skills.apps import open_app, open_folder
from skills.system import (
    shutdown, restart, wifi_on, wifi_off,
    bluetooth_on, bluetooth_off,
    brightness_up, brightness_down,
    volume_up, volume_down, volume_mute,
    system_info, lock_pc, sleep_pc,
    open_display_settings, open_bluetooth_settings, open_network_settings,
)
from skills.web_actions import search_web, play_youtube
from ui.hud import initialize_hud, show_status

WAKE_WORDS = ["jarvis", "hey jarvis", "jarbis", "service", "chargers"]


def handle_intent(name: str, params: dict):
    # Apps & folders
    if name == "open_app":
        open_app(params.get("app", ""))
    elif name == "open_folder":
        open_folder(params.get("name", ""))

    # Web
    elif name == "search_web":
        search_web(params.get("query", ""))
    elif name == "play_youtube":
        play_youtube(params.get("query", ""))

    # System / OS
    elif name == "shutdown":
        shutdown()
    elif name == "restart":
        restart()
    elif name == "wifi_on":
        wifi_on()
    elif name == "wifi_off":
        wifi_off()
    elif name == "bluetooth_on":
        bluetooth_on()
    elif name == "bluetooth_off":
        bluetooth_off()
    elif name == "brightness_up":
        brightness_up()
    elif name == "brightness_down":
        brightness_down()
    elif name == "volume_up":
        volume_up()
    elif name == "volume_down":
        volume_down()
    elif name == "volume_mute":
        volume_mute()
    elif name == "system_info":
        system_info()
    elif name == "lock_pc":
        lock_pc()
    elif name == "sleep_pc":
        sleep_pc()
    elif name == "open_display_settings":
        open_display_settings()
    elif name == "open_bluetooth_settings":
        open_bluetooth_settings()
    elif name == "open_network_settings":
        open_network_settings()
    elif name == "battery_status":
        # alias handled in system_info for now
        system_info()
    else:
        speak("I don't understand yet.")


def main_loop():
    awake = False
    last_awake_time = 0
    show_status("Idle – say 'Jarvis' to wake me.")

    while True:
        text = listen(timeout=5, phrase_time_limit=7)
        if not text:
            continue

        print("→ Heard:", text)

        # Wake word
        if not awake:
            if any(word in text for word in WAKE_WORDS):
                awake = True
                last_awake_time = time.time()
                speak("Yes boss?")
                show_status("Listening for command...")
            continue

        # Allow "jarvis, open chrome"
        for w in WAKE_WORDS:
            if text.startswith(w):
                text=text[len(w):].strip()

        if not text:
            continue

        intents_obj = parse_intent(text)
        intents = intents_obj.get("intents", [])

        for intent in intents:
            handle_intent(intent.get("intent"), intent.get("params", {}))

        show_status("Command executed. Say 'Jarvis' again.")
        # stay awake for chaining for 15 seconds
        if time.time() - last_awake_time > 15:
            awake = False
            speak("Going idle.")
            show_status("Idle – say 'Jarvis' to wake me.")


if __name__ == "__main__":
    # Start HUD and greet once
    initialize_hud()
    time.sleep(2)  # allow HUD + audio to initialize
    speak("Hi boss, call me when you need me.")
    show_status("Running in background. Waiting for wake word.")
    time.sleep(1)

    try:
        main_loop()
    except KeyboardInterrupt:
        print("Jarvis manually stopped.")
    except Exception as e:
        with open("jarvis_error_log.txt", "a", encoding="utf-8") as log:
            log.write(f"[ERROR] {time.strftime('%Y-%m-%d %H:%M:%S')} - {str(e)}\n")
        # On crash under pythonw, it will just exit; you can inspect log later.
