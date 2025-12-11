import webbrowser
from urllib.parse import quote_plus
from core.audio import speak


def search_web(query: str):
    if not query:
        speak("What should I search for?")
        return
    url = f"https://www.google.com/search?q={quote_plus(query)}"
    webbrowser.open(url)
    speak(f"Searching the web for {query}.")


def play_youtube(query: str):
    if not query:
        speak("What should I play on YouTube?")
        return
    url = f"https://www.youtube.com/results?search_query={quote_plus(query)}"
    webbrowser.open(url)
    speak(f"Opening YouTube results for {query}.")
