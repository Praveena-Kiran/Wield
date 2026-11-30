"""
"Hey Wield, open browse and media": bring Wield to the front with a studio
open, even while it's running in the background.

    events = open_studio_events(["Presentation Studio", "My Cooking"])
    # [{"name": "Open Presentation Studio", "gesture": "🎤 open presentation",
    #   "action": "OpenStudio", "value": "Presentation Studio"}, ...]

Each studio answers to its name with and without the word "studio"
("open presentation", "open presentation studio"); "&" is said "and".
"open wield" / "show wield" just bring the window up (value None).
Phrases that would clash with another command, or that are too long to
say reliably, are left out.
"""

from backend.voice.commands import check_phrase, normalize_phrase, voice_trigger

OPEN_WIELD = ("open wield", "show wield")


def _spoken(title):
    """'Browse & Media Studio' -> 'browse and media studio'."""
    return normalize_phrase(title.replace("&", " and "))


def phrases_for(title):
    name = _spoken(title)
    if not name:
        return []
    short = name[: -len(" studio")] if name.endswith(" studio") else name
    found = []
    for words in (short, name if name != short else f"{short} studio"):
        phrase = f"open {words}"
        if phrase not in found:
            found.append(phrase)
    return found


def open_studio_events(titles, taken=()):
    """Voice events that open each studio (and Wield itself).

    taken: phrases already used by the running studio, so a studio named
    like a command ("YouTube") doesn't steal "open youtube"."""

    used = {normalize_phrase(p) for p in taken}
    events = []

    def add(phrase, name, value):
        ok, _message = check_phrase(phrase, used)
        if ok:
            used.add(phrase)
            events.append({
                "name": name,
                "gesture": voice_trigger(phrase),
                "action": "OpenStudio",
                "value": value,
            })

    for phrase in OPEN_WIELD:
        add(phrase, "Open Wield", None)
    for title in titles:
        for phrase in phrases_for(title):
            add(phrase, f"Open {title}", title)
    return events
