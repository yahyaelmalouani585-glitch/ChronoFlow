import datetime
import json
import os
import platform
import shutil
import subprocess

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")
SOUNDS_DIR = os.path.join(BASE_DIR, "sounds")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

AUDIO_EXTS = (".wav", ".ogg", ".oga", ".mp3", ".m4a", ".flac")
IMAGE_EXTS = (".png", ".jpg", ".jpeg")


def find_asset_file(base_name: str):
    """يبحث عن ملف صورة سواء كان png أو jpg أو jpeg داخل مجلد assets."""
    os.makedirs(ASSETS_DIR, exist_ok=True)
    for ext in IMAGE_EXTS:
        candidate = os.path.join(ASSETS_DIR, f"{base_name}{ext}")
        if os.path.exists(candidate):
            return candidate
    return None


def get_available_ringtones():
    os.makedirs(SOUNDS_DIR, exist_ok=True)
    return sorted(
        f for f in os.listdir(SOUNDS_DIR)
        if os.path.isfile(os.path.join(SOUNDS_DIR, f)) and f.lower().endswith(AUDIO_EXTS)
    )


def load_config():
    default_cfg = {
        "language": "en",
        "selected_sound": "",
        "focus_minutes": 25,
        "tasks": [],
    }
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                default_cfg.update(json.load(f))
        except Exception:
            pass
    return default_cfg


def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def parse_hhmm(time_str: str):
    parsed = datetime.datetime.strptime(time_str.strip(), "%H:%M").time()
    return parsed.strftime("%H:%M")


def current_hhmm() -> str:
    return datetime.datetime.now().strftime("%H:%M")


def play_alarm_sound(selected_sound=""):
    """يشغّل النغمة على Linux أو macOS، وإلا يصدر نغمة بديلة."""
    candidates = []
    if selected_sound:
        chosen = os.path.join(SOUNDS_DIR, selected_sound)
        if os.path.exists(chosen):
            candidates.append(chosen)

    system = platform.system()
    if system == "Darwin":
        candidates.append("/System/Library/Sounds/Glass.aiff")
    elif system == "Linux":
        candidates.extend([
            "/usr/share/sounds/freedesktop/stereo/alarm-clock-elapsed.oga",
            "/usr/share/sounds/freedesktop/stereo/complete.oga",
            "/usr/share/sounds/ubuntu/stereo/message.ogg",
        ])

    found = next((s for s in candidates if os.path.exists(s)), None)

    if system == "Darwin" and found and shutil.which("afplay"):
        subprocess.Popen(["afplay", found], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return

    for player in ("paplay", "ffplay", "aplay"):
        if found and shutil.which(player):
            args = [player, "-nodisp", "-autoexit", found] if player == "ffplay" else [player, found]
            subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return

    print("\a", end="", flush=True)
