"""
automation/apps.py — Application launcher for Windows.
"""
import os
import subprocess
import webbrowser
from config import Config


class AppLauncher:
    """Opens desktop applications by name."""

    def open_app(self, name: str) -> str:
        """Try to launch *name* and return a status string."""
        name = name.strip().lower()

        # Resolve known app paths
        path = Config.APP_PATHS.get(name)
        if path:
            user = os.environ.get("USERNAME", "User")
            path = path.replace("{user}", user)
            return self._launch(name.title(), path)

        # Try as a direct executable
        common_exes = [
            f"{name}.exe",
            f"C:\\Program Files\\{name.title()}\\{name.title()}.exe",
            f"C:\\Program Files (x86)\\{name.title()}\\{name.title()}.exe",
        ]
        for exe in common_exes:
            try:
                subprocess.Popen([exe])
                return f"Opening {name.title()}."
            except FileNotFoundError:
                continue

        return f"I couldn't find {name.title()} on this computer."

    def open_browser(self, browser: str = "chrome") -> str:
        mapping = {
            "chrome":  Config.APP_PATHS.get("chrome", "chrome"),
            "firefox": "firefox",
            "edge":    "msedge",
            "brave":   "brave",
        }
        exe = mapping.get(browser, browser)
        try:
            subprocess.Popen([exe])
            return f"Opening {browser.title()}."
        except Exception:
            webbrowser.open("https://google.com")
            return "Opening your default browser."

    def _launch(self, display_name: str, path: str) -> str:
        try:

            subprocess.Popen([path])
            return f"Opening {display_name}."
        except FileNotFoundError:
            return f"{display_name} isn't installed at the expected path."
        except Exception as exc:
            return f"Failed to open {display_name}: {exc}"
