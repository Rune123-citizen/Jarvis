"""
import speech_recognition as sr # type: ignore
import pyttsx3 # pyright: ignore[reportMissingImports]
import threading
import time
import queue

speech_queue = queue.Queue()

WAKE_WORDS = ["jarvis", "hey jarvis", "jarbis", "service", "chargers"]

_engine = None

UI_USER_CB = None
UI_JARVIS_CB = None
UI_STATUS_CB = None

def register_ui_callbacks(on_user_text=None, on_jarvis_text=None, on_status=None):
    global UI_USER_CB, UI_JARVIS_CB, UI_STATUS_CB
    UI_USER_CB = on_user_text
    UI_JARVIS_CB = on_jarvis_text
    UI_STATUS_CB = on_status

def _engine_init():
    global _engine
    if _engine is None:
        _engine = pyttsx3.init()
        _engine.setProperty('rate', 180)
        _engine.setProperty('volume', 1.0)
    return _engine

def _speak_worker():
    engine=_engine_init()
    while True:
        text= speech_queue.get()
        if UI_JARVIS_CB:
            UI_JARVIS_CB(text)
        print(f"JARVIS: {text}")
        engine.say(text)
        engine.runAndWait()
        speech_queue.task_done()
threading.Thread(target=_speak_worker, daemon=True).start()

def speak(text: str):
    speech_queue.put(text)

def listen(prompt=None, timeout=7, phrase_time_limit=10):
    if prompt:
        speak(prompt)
    if UI_STATUS_CB:
        UI_STATUS_CB("Listening...")
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎤 Listening...")
        r.adjust_for_ambient_noise(source, duration=0.2)
        try:
            audio = r.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
        except Exception as e:
            print("Mic error:", e)
            if UI_STATUS_CB:
                UI_STATUS_CB("Idle")
            return None
    if UI_STATUS_CB:
        UI_STATUS_CB("Processing...")
    try:
        print("🧠 Recognizing...")
        text = r.recognize_google(audio, language="en-IN")
        print(f"👉 Heard: {text}")
        low=text.lower()
        if UI_USER_CB:
            UI_USER_CB(low)
        return low
    except:
        print("❌ Not understood")
        return None
    finally:
        if UI_STATUS_CB:
            UI_STATUS_CB("Idle")

def has_wake_word(text):
    return any(w in text for w in WAKE_WORDS)

def start_listening(callback):
    #speak("Jarvis online. Say 'Jarvis' to wake me.")
    time.sleep(1)
    speak("Jarvis online.")

# Warm-up for audio drivers first (0.5–1s is enough)
    time.sleep(1)

    speak("Say 'Jarvis' to wake me.")

    state = "idle"
    last_command_time = time.time()

    while True:
        if state == "idle":
            if UI_STATUS_CB:
                UI_STATUS_CB("Idle")
            heard = listen(timeout=6, phrase_time_limit=4)
            if not heard:
                continue
            if has_wake_word(heard):
                state = "active"
                speak("I'm listening, sir.")
                last_command_time = time.time()
                continue

        if state == "active":
            if UI_STATUS_CB:
                UI_STATUS_CB("Listening")

            command = listen(timeout=4, phrase_time_limit=6)

            # Silence → check timeout
            if not command:
                if time.time() - last_command_time > 10:
                    speak("Going idle.")
                    state = "idle"
                continue

            # Remove wake word if repeated
            for w in WAKE_WORDS:
                command = command.replace(w, "").strip()

            # Execute command
            callback(command)
            last_command_time = time.time()
"""

import speech_recognition as sr
import pyttsx3
import threading

# ---------- TTS ENGINE ----------

_engine = pyttsx3.init()
_engine.setProperty("rate", 175)

# choose Indian English voice if available
for v in _engine.getProperty("voices"):
    if "en-in" in v.id.lower():
        _engine.setProperty("voice", v.id)
        break

_tts_lock = threading.Lock()


def speak(text: str):
    """Speak text synchronously (thread-safe)."""
    if not text:
        return
    print(f"JARVIS: {text}")
    with _tts_lock:
        _engine.say(text)
        _engine.runAndWait()


# ---------- SPEECH RECO ----------

_recognizer = sr.Recognizer()
_microphone = sr.Microphone()


def listen(timeout: float = 5, phrase_time_limit: float = 7) -> str | None:
    """
    Listen from default microphone.
    Returns recognized text (lowercased) or None.
    """
    try:
        with _microphone as source:
            _recognizer.adjust_for_ambient_noise(source, duration=0.4)
            print("🎤 Listening...")
            audio = _recognizer.listen(
                source, timeout=timeout, phrase_time_limit=phrase_time_limit
            )

        print("🧠 Recognizing...")
        text = _recognizer.recognize_google(audio, language="en-IN")
        text = text.lower().strip()
        print(f"👉 Heard: {text}")
        return text
    except sr.WaitTimeoutError:
        print("❌ Listening timeout")
        return None
    except sr.UnknownValueError:
        print("❌ Not understood")
        return None
    except sr.RequestError as e:
        print("❌ Speech API error:", e)
        return None
    except Exception as e:
        print("❌ Mic error:", e)
        return None
