"""
automation/system.py — System information and control.
"""
import os
import subprocess
import platform
from datetime import datetime

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False

try:
    from ctypes import cast, POINTER
    from comtypes import CLSCTX_ALL
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    HAS_PYCAW = True
except Exception:
    HAS_PYCAW = False


class SystemController:
    """Query and control Windows system resources."""

    # ── time / date ───────────────────────────────────────────────────────────
    def get_time(self) -> str:
        now = datetime.now()
        return f"The current time is {now.strftime('%I:%M %p')}."

    def get_date(self) -> str:
        now = datetime.now()
        return f"Today is {now.strftime('%A, %B %d, %Y')}."

    # ── hardware stats ────────────────────────────────────────────────────────
    def get_cpu(self) -> str:
        if HAS_PSUTIL:
            usage = psutil.cpu_percent(interval=0.5)
            return f"CPU usage is currently {usage:.1f} percent."
        return "psutil is not installed — cannot read CPU usage."

    def get_ram(self) -> str:
        if HAS_PSUTIL:
            mem = psutil.virtual_memory()
            used_gb = mem.used / (1024 ** 3)
            total_gb = mem.total / (1024 ** 3)
            return (
                f"RAM usage is {mem.percent:.0f} percent. "
                f"Using {used_gb:.1f} GB of {total_gb:.1f} GB."
            )
        return "psutil is not installed — cannot read RAM usage."

    def get_battery(self) -> str:
        if HAS_PSUTIL:
            bat = psutil.sensors_battery()
            if bat is None:
                return "No battery detected — this appears to be a desktop."
            status = "charging" if bat.power_plugged else "discharging"
            return f"Battery is at {bat.percent:.0f} percent and {status}."
        return "psutil is not installed — cannot read battery status."

    def get_network(self) -> str:
        try:
            import socket
            socket.create_connection(("8.8.8.8", 53), timeout=2)
            return "You are connected to the internet."
        except OSError:
            return "No internet connection detected."

    # ── volume ────────────────────────────────────────────────────────────────
    def volume_up(self, step: float = 0.1):
        self._change_volume(step)

    def volume_down(self, step: float = 0.1):
        self._change_volume(-step)

    def mute(self):
        if platform.system() == "Windows":
            try:
                subprocess.run(
                    ["nircmd", "mutesysvolume", "2"], shell=True, check=False
                )
            except Exception:
                pass

    def _change_volume(self, delta: float):
        if HAS_PYCAW:
            try:
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(
                    IAudioEndpointVolume._iid_, CLSCTX_ALL, None
                )
                vol_ctrl = cast(interface, POINTER(IAudioEndpointVolume))
                current = vol_ctrl.GetMasterVolumeLevelScalar()
                new_val = max(0.0, min(1.0, current + delta))
                vol_ctrl.SetMasterVolumeLevelScalar(new_val, None)
            except Exception as exc:
                print(f"[Volume] {exc}")
        else:
            # Fallback: use nircmd if available
            cmd = "nircmd changesysvolume 3000" if delta > 0 else "nircmd changesysvolume -3000"
            subprocess.run(cmd, shell=True, check=False)

    # ── power ─────────────────────────────────────────────────────────────────
    def shutdown(self, delay: int = 10):
        if platform.system() == "Windows":
            subprocess.run(f"shutdown /s /t {delay}", shell=True)
        else:
            subprocess.run(f"shutdown -h +{delay // 60}", shell=True)

    def restart(self, delay: int = 10):
        if platform.system() == "Windows":
            subprocess.run(f"shutdown /r /t {delay}", shell=True)
        else:
            subprocess.run(f"shutdown -r +{delay // 60}", shell=True)

    def lock(self):
        if platform.system() == "Windows":
            subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)
        else:
            subprocess.run("gnome-screensaver-command --lock", shell=True)


# ── helper used by the UI stats refresh ──────────────────────────────────────
def get_system_stats_raw() -> dict:
    """Return a dict with cpu, ram, battery, network values."""
    stats: dict = {}
    if HAS_PSUTIL:
        stats["cpu"] = psutil.cpu_percent(interval=None)
        stats["ram"] = psutil.virtual_memory().percent
        bat = psutil.sensors_battery()
        stats["battery"] = bat.percent if bat else None
    else:
        stats["cpu"]     = 0
        stats["ram"]     = 0
        stats["battery"] = None

    try:
        import socket
        socket.create_connection(("8.8.8.8", 53), timeout=1)
        stats["network"] = True
    except OSError:
        stats["network"] = False

    return stats
