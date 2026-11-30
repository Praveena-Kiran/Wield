"""
What's new in each version, and whether this version's tour has been seen.

The tour (frontend/components/tour.py) runs once after installing, and
again after every update, starting with these notes. Settings > About >
Take the tour runs it any time.
"""

from backend.app_info import VERSION
from backend.settings.settings_manager import SettingsManager

SEEN_KEY = "tour_seen_version"

NOTES = {
    "1.6.0": [
        "<b>Camera bubble</b>: a small round window that shows what Wield sees, with your hand outlined. The ring turns green when it can see your hand.",
        "Turn it on in Settings, from the icon by the clock, or say <b>“Hey Wield, show camera”</b> (“hide camera” to close it). Drag it anywhere.",
        "Great for recording a demo: press Win + Alt + R and your video shows your hand and the screen together. Nothing from the camera is saved.",
    ],
    "1.5.0": [
        "<b>A smooth hand mouse</b>: point to move, one pinch to click, 👍 / 👎 to scroll.",
        "<b>Less arm movement</b>: wherever your hand starts is the middle of the screen (Settings: how far you move your hand).",
        "<b>Studios keep running</b> when you go Home or to Settings. A green dot shows which one is on.",
        "<b>New versions pop up as a notification</b>, and “Tell us about a problem” writes an email for you.",
    ],
    "1.4.0": [
        "<b>Six hand signs</b> that mean the same thing in every app. See them on Home.",
        "<b>Point to scroll</b>: ☝️ point up or 👇 down and hold.",
        "<b>“Hey Wield, go to page 12”</b> in Word and PDFs.",
        "<b>Themes change straight away</b>, and everything is worded more simply.",
        "<b>You can see when Wield is listening</b>: a green dot on its icon by the clock. Softer sounds, too.",
    ],
    "1.3.0": [
        "<b>Hands-free mode</b>: Wield watches in the background; ✋ or “Hey Wield, wake up” and your gestures work in any app.",
        "<b>Hand mouse</b>: “Hey Wield, mouse mode”, then point to move and pinch to click.",
        "<b>What can I do?</b>: “Hey Wield, help” shows every gesture and phrase on screen.",
        "<b>Tidier studios</b> that open one section at a time, and studios you can remove and bring back.",
        "<b>A proper installer</b> with a desktop icon, a Start-menu entry and an uninstaller.",
    ],
    "1.2.0": [
        "<b>Browse &amp; Media Studio</b>: scroll, videos, music, volume, tabs and windows by gesture or voice.",
    ],
    "1.1.0": [
        "A warmer look, white or black fog, pen sizes and smoother writing.",
        "Editable Coding and Gaming Studios, and update notifications.",
    ],
}


def _feature_release(version):
    """"1.4.1" -> (1, 4): fix-only updates (1.4.1, 1.4.2...) share 1.4's notes and tour."""
    parts = (str(version or "").split(".") + ["0", "0"])[:2]
    try:
        return int(parts[0]), int(parts[1])
    except ValueError:
        return None


def notes(version=VERSION):
    if version in NOTES:
        return NOTES[version]
    release = _feature_release(version)
    return NOTES.get(f"{release[0]}.{release[1]}.0", []) if release else []


def seen_version(settings=None):
    try:
        return (settings or SettingsManager()).get_setting(SEEN_KEY)
    except Exception:
        return None


def tour_due(settings=None):
    """'first' (never seen), 'update' (an older version's), or None."""
    seen = seen_version(settings)
    if not seen:
        return "first"
    if _feature_release(seen) != _feature_release(VERSION):
        return "update"
    return None             # same version, or only a fix-only update (1.4.0 -> 1.4.1)


def mark_seen(settings=None):
    try:
        (settings or SettingsManager()).set_setting(SEEN_KEY, VERSION)
    except Exception:
        pass
