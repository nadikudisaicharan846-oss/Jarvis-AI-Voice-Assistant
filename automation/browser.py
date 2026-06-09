"""
automation/browser.py — Browser and web search automation.
"""
import webbrowser
import urllib.parse


class BrowserController:
    """Open URLs and perform web searches."""

    def open_url(self, url: str, label: str = "") -> str:
        try:
            webbrowser.open(url)
            return f"Opening {label or url}."
        except Exception as exc:
            return f"Failed to open browser: {exc}"

    def google_search(self, query: str) -> str:
        if not query:
            return "What would you like me to search for?"
        encoded = urllib.parse.quote_plus(query)
        url = f"https://www.google.com/search?q={encoded}"
        webbrowser.open(url)
        return f"Searching Google for: {query}"

    def youtube_search(self, query: str) -> str:
        encoded = urllib.parse.quote_plus(query)
        url = f"https://www.youtube.com/results?search_query={encoded}"
        webbrowser.open(url)
        return f"Searching YouTube for: {query}"

    def open_wikipedia(self, topic: str) -> str:
        encoded = urllib.parse.quote_plus(topic)
        url = f"https://en.wikipedia.org/wiki/{encoded}"
        webbrowser.open(url)
        return f"Opening Wikipedia page for: {topic}"
