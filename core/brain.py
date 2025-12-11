import os
import json
from dotenv import load_dotenv
from google import generativeai as genai
from core.audio import speak

genai_loaded = False


def ensure_genai():
    """Lazy-init Gemini config."""
    global genai_loaded
    if genai_loaded:
        return
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("⚠ No GEMINI_API_KEY, using rule-based only.")
        genai_loaded = True
        return
    genai.configure(api_key=api_key)
    genai_loaded = True


SYSTEM_PROMPT = """
You are a command parser for a desktop AI assistant named Jarvis.
Split the user's sentence into a JSON with a list of intents.

Example:
{
 "intents":[
   {"intent":"open_app","params":{"app":"chrome"}},
   {"intent":"volume_down","params":{}}
 ]
}

Split using words: "and", "then", "also", "after that".

Allowed intents + params:
- open_app(app)
- open_folder(name)
- open_file(name)
- search_web(query)
- play_youtube(query)
- shutdown()
- restart()
- volume_up()
- volume_down()
- volume_mute()
- system_info()
- wifi_on()
- wifi_off()
- bt_on()
- bt_off()
- brightness_up()
- brightness_down()
- battery_status()
- lock_pc()
- sleep_pc()
- open_display_settings()
- open_bluetooth_settings()
- open_network_settings()

If you can't understand => 
{"intents":[{"intent":"unknown","params":{}}]}

Return ONLY valid JSON.
"""


def parse_intent(text: str) -> dict:
    """
    Try Gemini; on any failure, fallback to rule-based multi parser.
    Returns: {"intents":[...]}
    """
    text = text.lower().strip()
    if not text:
        return {"intents": [{"intent": "unknown", "params": {}}]}

    try:
        ensure_genai()
        # if no API key, genai_loaded True but no model used
        if "GEMINI_API_KEY" not in os.environ:
            raise RuntimeError("No Gemini API key")

        model = genai.GenerativeModel("gemini-2.0-flash")
        response = model.generate_content(
            [
                {"role": "system", "parts": [{"text": SYSTEM_PROMPT}]},
                {"role": "user", "parts": [{"text": text}]},
            ]
        )

        raw = response.text.strip()
        print("🤖 Gemini:", raw)

        if not raw.startswith("{"):
            raise ValueError("Not JSON")

        data = json.loads(raw)
        if "intents" not in data:
            raise ValueError("Missing intents key")

        return data

    except Exception as e:
        print("Gemini fail:", e)
        return {"intents": multi_rule_based(text)}


# ---------- RULE-BASED FALLBACK ----------


def multi_rule_based(cmd: str) -> list[dict]:
    original = cmd.lower().strip()
    print(f"🔧 Rule-based raw: {original}")

    parts = original.replace(" then ", " and ").split(" and ")
    intents: list[dict] = []

    for p in parts:
        p = p.strip()
        if not p:
            continue
        intents.append(rule_based_single(p))

    print("🎯 Rule-based Multi:", intents)
    return intents


def rule_based_single(original: str) -> dict:
    # Volume
    if any(x in original for x in ["increase volume", "volume up", "turn up", "sound up"]):
        return {"intent": "volume_up", "params": {}}

    if any(x in original for x in ["decrease volume", "volume down", "turn down", "lower volume"]):
        return {"intent": "volume_down", "params": {}}

    if any(x in original for x in ["mute", "silent", "no sound"]):
        return {"intent": "volume_mute", "params": {}}

    # System info / battery
    if any(x in original for x in ["system status", "system info", "cpu", "ram"]):
        return {"intent": "system_info", "params": {}}

    if "battery" in original:
        return {"intent": "battery_status", "params": {}}

    # Shutdown / restart
    if "shutdown" in original or "shut down" in original:
        return {"intent": "shutdown", "params": {}}
    if "restart" in original or "reboot" in original:
        return {"intent": "restart", "params": {}}

    # WiFi
    if "wifi on" in original or "wi-fi on" in original or "enable wifi" in original:
        return {"intent": "wifi_on", "params": {}}
    if "wifi off" in original or "wi-fi off" in original or "disable wifi" in original:
        return {"intent": "wifi_off", "params": {}}

    # Bluetooth
    if "bluetooth on" in original or "enable bluetooth" in original:
        return {"intent": "bt_on", "params": {}}
    if "bluetooth off" in original or "disable bluetooth" in original:
        return {"intent": "bt_off", "params": {}}

    # Brightness
    if "increase brightness" in original or "brightness up" in original:
        return {"intent": "brightness_up", "params": {}}
    if "decrease brightness" in original or "brightness down" in original:
        return {"intent": "brightness_down", "params": {}}

    # Lock / sleep
    if "lock" in original:
        return {"intent": "lock_pc", "params": {}}
    if "sleep" in original:
        return {"intent": "sleep_pc", "params": {}}

    # Settings
    if "display settings" in original:
        return {"intent": "open_display_settings", "params": {}}
    if "bluetooth settings" in original:
        return {"intent": "open_bluetooth_settings", "params": {}}
    if "network settings" in original:
        return {"intent": "open_network_settings", "params": {}}

    # Apps
    if "chrome" in original or "browser" in original:
        return {"intent": "open_app", "params": {"app": "chrome"}}
    if "notepad" in original:
        return {"intent": "open_app", "params": {"app": "notepad"}}

    # generic "open X"
    if original.startswith("open "):
        app = original.replace("open", "", 1).strip()
        return {"intent": "open_app", "params": {"app": app}}

    # Common folders
    if "downloads" in original:
        return {"intent": "open_folder", "params": {"name": "downloads"}}
    if "documents" in original:
        return {"intent": "open_folder", "params": {"name": "documents"}}
    if "desktop" in original:
        return {"intent": "open_folder", "params": {"name": "desktop"}}

    return {"intent": "unknown", "params": {}}
