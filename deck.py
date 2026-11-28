"""Stream Deck -> WoW keybinds, in pages. Each deck key holds one keyboard combo while pressed.

    deck.py            run on the deck
    deck.py --preview  write preview-<page>.png for every page, list missing icons
    deck.py --sheet    print what to put on which action bar slot in WoW
    deck.py --fetch-icons  download missing spell icons from Wowhead into icons/
    deck.py --export-profile  write WoW.streamDeckProfile for the Elgato app (Windows)
"""
import base64
import io
import json
import os
import re
import secrets
import sys
import time
import tomllib
import urllib.request
import uuid
import zipfile
from pathlib import Path
from types import SimpleNamespace

from PIL import Image, ImageDraw, ImageFont
from pynput.keyboard import Controller, Key, KeyCode
from StreamDeck.DeviceManager import DeviceManager
from StreamDeck.ImageHelpers import PILHelper

ROOT = Path(__file__).parent
ICONS = ROOT / "icons"
KEY_COUNT = 15
COLORS = {"damage": "#b91c1c", "aoe": "#c2410c", "defensive": "#15803d", "utility": "#6d28d9", "nav": "#374151"}
# ctrl+shift+<key> -> suggested action bar slot, for the bind sheet
BARS = [("Bottom Left bar", "1234567890-="), ("Bottom Right bar", "qwertyuiopzx"), ("Right bar", "asdfghjkl")]
ICON_URL = "https://wow.zamimg.com/images/wow/icons/large/{}.jpg"
WIN_VK = {"-": 0xBD, "=": 0xBB}  # VK_OEM_MINUS, VK_OEM_PLUS; letters and digits use their ASCII code
# 15-key MK.2 key format, for previews and profile images; a real deck reports its own
FAKE_DECK = SimpleNamespace(key_image_format=lambda: {"size": (72, 72), "format": "JPEG", "flip": (True, True), "rotation": 0})
PROFILE = ROOT / "WoW.streamDeckProfile"


def char_key(k, windows=sys.platform == "win32"):
    """On Windows, pynput sends a char as a text packet if the layout needs Shift for it,
    which WoW can't bind. Fixed virtual-key codes are always real key presses."""
    return KeyCode.from_vk(WIN_VK.get(k, ord(k.upper()))) if windows else k


def parse(combo):
    """'shift+ctrl+f1' -> ([Key.shift, Key.ctrl], Key.f1). Single chars become char_key()."""
    *mods, key = combo.lower().split("+")
    named = lambda k: getattr(Key, k) if len(k) > 1 else char_key(k)
    return [getattr(Key, m) for m in mods], named(key)


def slug(label):
    return re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")


def load(path=ROOT / "config.toml"):
    cfg = tomllib.loads(path.read_text())
    pages = cfg["pages"]
    if "home" not in pages:
        sys.exit("config.toml: needs a 'home' page")
    for name, keys in pages.items():
        if len(keys) > KEY_COUNT:
            sys.exit(f"config.toml: page '{name}' has {len(keys)} keys, max {KEY_COUNT}")
        for k in keys:
            if "goto" in k and k["goto"] not in pages:
                sys.exit(f"config.toml: '{k['label']}' on '{name}' goes to unknown page '{k['goto']}'")
            if "send" in k:
                try:
                    k["combo"] = parse(k["send"])
                except AttributeError:
                    sys.exit(f"config.toml: '{k['label']}' on '{name}' has an unknown key in '{k['send']}'")
    return cfg


class Pager:
    """Which page is showing and what each press does. No hardware, so it can be tested."""

    def __init__(self, pages, send, show):
        self.pages, self.send, self.show, self.held = pages, send, show, {}
        self.goto("home")

    def goto(self, name):
        self.page = name
        self.show(self.pages[name])

    def on_key(self, i, pressed):
        if not pressed:
            # release what this key pressed, even if the page changed while it was held
            if i in self.held:
                self.send(self.held.pop(i), False)
            return
        keys = self.pages[self.page]
        k = keys[i] if i < len(keys) else {}
        if "goto" in k:
            self.goto(k["goto"])
        elif "combo" in k:
            self.held[i] = k["combo"]
            self.send(k["combo"], True)


def font(size):
    return ImageFont.load_default(size=size)


def fit(lines, width, size):
    while size > 8 and max(font(size).getlength(line) for line in lines) > width:
        size -= 1
    return font(size)


def wrap(label, width, size):
    """One line if it fits at `size`, else two lines split as evenly as possible."""
    words = label.split()
    if len(words) == 1 or font(size).getlength(label) <= width:
        return [label]
    splits = [(" ".join(words[:n]), " ".join(words[n:])) for n in range(1, len(words))]
    return list(min(splits, key=lambda s: max(len(s[0]), len(s[1]))))


def icon_path(k):
    return ICONS / f"{slug(k['label'])}.png"


def render(deck, k):
    """Icon + small label if icons/<slug>.png exists, else the label on its role color."""
    if icon_path(k).exists():
        lines = wrap(k["label"], 68, 9)
        icon = Image.open(icon_path(k)).convert("RGBA")
        img = PILHelper.create_scaled_key_image(deck, icon, margins=[0, 0, 4 + 10 * len(lines), 0])
        draw = ImageDraw.Draw(img)
        draw.multiline_text((img.width / 2, img.height - 2), "\n".join(lines), font=fit(lines, img.width - 4, 12), anchor="md", align="center", spacing=0, fill="white")
        return img
    color = COLORS[k.get("role", "nav" if "goto" in k else "utility")]
    img = PILHelper.create_key_image(deck, background=color)
    draw = ImageDraw.Draw(img)
    lines = wrap(k["label"], img.width - 8, 14)
    draw.multiline_text((img.width / 2, img.height / 2), "\n".join(lines), font=fit(lines, img.width - 8, 14), anchor="mm", align="center", fill="white")
    return img


def key_image(deck, keys, i):
    """Rendered key, or a black one for positions past the list and empty {} keys."""
    return render(deck, keys[i]) if i < len(keys) and "label" in keys[i] else PILHelper.create_key_image(deck)


def fetch_icons(pages):
    ICONS.mkdir(exist_ok=True)
    todo = {icon_path(k): k["icon"] for keys in pages.values() for k in keys if "icon" in k and not icon_path(k).exists()}
    got = 0
    for path, name in sorted(todo.items()):
        if not re.fullmatch(r"[a-z0-9_]+", name):
            print(f"  skipped {path.name}: '{name}' isn't a WoW icon name")
            continue
        try:
            with urllib.request.urlopen(ICON_URL.format(name), timeout=10) as r:
                Image.open(io.BytesIO(r.read())).save(path)
            got += 1
            print(f"  got {path.name}")
        except OSError as e:  # network errors and unreadable images are both OSErrors
            print(f"  failed {path.name} ({name}): {e}")
    print(f"downloaded {got} of {len(todo)} missing icons" if todo else "all icons present")


def preview(pages):
    gap, pad = 14, 24
    for name, keys in pages.items():
        sheet = Image.new("RGB", (pad * 2 + 5 * 72 + 4 * gap, pad * 2 + 3 * 72 + 2 * gap), "#111")
        for i in range(KEY_COUNT):
            sheet.paste(key_image(FAKE_DECK, keys, i), (pad + (i % 5) * (72 + gap), pad + (i // 5) * (72 + gap)))
        sheet.save(ROOT / f"preview-{name}.png")
        print(f"wrote preview-{name}.png")
    missing = sorted({icon_path(k).name for keys in pages.values() for k in keys if "label" in k and not icon_path(k).exists()})
    if missing:
        print(f"\n{len(missing)} icons missing from icons/ (keys show text until added):")
        print("\n".join(f"  {m}" for m in missing))


def slot(send):
    *mods, key = send.lower().split("+")
    if sorted(mods) == ["ctrl", "shift"]:
        for bar, keys in BARS:
            if key in keys:
                return f"{bar} button {keys.index(key) + 1}"
    return "any free slot"


def sheet(pages):
    print("Put each macro/item/spell on its action bar slot, then bind that slot to the combo")
    print("(Esc > Options > Keybindings > Action Bars). Macros go in /macro first.")
    print("Easiest: with deck.py running, click the slot's binding and press the deck key itself.\n")
    for name, keys in pages.items():
        rows = [(i, k) for i, k in enumerate(keys) if "send" in k and not k.get("default")]
        if not rows:
            continue
        print(f"== {name}")
        for i, k in rows:
            print(f"  key {i:>2}  {k['label']:<20} {k['send']:<14} {slot(k['send']):<27} icons/{icon_path(k).name}")
            for line in k.get("macro", "").splitlines():
                print(f"{'':<12}macro | {line}")
        print()


# Elgato Stream Deck profile format 3.0 (app 7.1+), copied from a real Windows 7.4 export for the MK.2:
# github.com/thisis-romar/opendeck-factory profiles/vs-code. Elgato doesn't document it.
MK2 = {"Model": "20GBA9901", "Name": "Stream Deck MK.2", "UUID": "00000000-0000-0000-0000-000000000000"}
MOD_BITS = {"shift": 1, "ctrl": 2, "alt": 4, "cmd": 8}
QT_KEY = {"-": 0x2D, "=": 0x3D}  # Qt::Key_Minus, Qt::Key_Equal; letters and digits use their ASCII code
NO_HOTKEY = {"KeyCmd": False, "KeyCtrl": False, "KeyModifiers": 0, "KeyOption": False, "KeyShift": False, "NativeCode": 146, "QTKeyCode": 33554431, "VKeyCode": -1}


def elgato_hotkey(send):
    """'ctrl+shift+1' -> the Windows Elgato app's hotkey record. Raises KeyError for keys it can't map."""
    *mods, key = send.lower().split("+")
    if not re.fullmatch(r"[a-z0-9=-]", key):
        raise KeyError(key)
    vk = WIN_VK.get(key, ord(key.upper()))
    plain = key not in WIN_VK
    return {"KeyCmd": "cmd" in mods, "KeyCtrl": "ctrl" in mods, "KeyModifiers": sum(MOD_BITS[m] for m in mods),
            "KeyOption": "alt" in mods, "KeyShift": "shift" in mods,
            "NativeCode": vk, "QTKeyCode": vk if plain else QT_KEY[key], "VKeyCode": vk if plain else -1}


def elgato_action(action, plugin, plugin_name, name, settings, image):
    return {"ActionID": str(uuid.uuid4()), "LinkedTitle": True, "Name": name,
            "Plugin": {"Name": plugin_name, "UUID": plugin, "Version": "1.0"}, "Resources": None, "Settings": settings,
            "State": 0, "States": [{"Image": image, "ShowTitle": False, "Title": ""}], "UUID": action}  # label is in the image


def export_profile(pages, path=PROFILE):
    """One Stream Deck page per config page, Home first. Navigation keys use Go to Page, the rest Hotkey."""
    names = ["home"] + [n for n in pages if n != "home"]
    ids = {n: str(uuid.uuid4()).upper() for n in names + [None]}  # None: the app's empty pinned-keys page
    base = f"Profiles/{str(uuid.uuid4()).upper()}.sdProfile"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        put = lambda name, obj: z.writestr(name, json.dumps(obj, indent=1))
        put("package.json", {"AppVersion": "7.4.1.22720", "DeviceModel": MK2["Model"], "DeviceSettings": None, "FormatVersion": 1,
                             "OSType": "Windows", "OSVersion": "10.0.19045",
                             "RequiredPlugins": ["com.elgato.streamdeck.system.hotkey", "com.elgato.streamdeck.page"]})
        put(f"{base}/manifest.json", {"Device": MK2, "Name": "WoW", "Version": "3.0",
                                      "Pages": {"Current": MK2["UUID"], "Default": ids[None], "Pages": [ids[n] for n in names]}})
        put(f"{base}/Profiles/{ids[None]}/manifest.json", {"Controllers": [{"Actions": {}, "Type": "Keypad"}], "Icon": "", "Name": ""})
        for name in names:
            actions = {}
            for i, k in enumerate(pages[name]):
                if "goto" not in k and "send" not in k:
                    continue
                image = f"Images/{base64.b32encode(secrets.token_bytes(20)).decode()[:26]}Z.png"
                png = io.BytesIO()
                key_image(FAKE_DECK, pages[name], i).resize((144, 144), Image.LANCZOS).save(png, "PNG")
                z.writestr(f"{base}/Profiles/{ids[name]}/{image}", png.getvalue())
                if "goto" in k:
                    # PageIndex counts from 1, per three projects that read real exports (Deckly, Keyside, flightsim-on-linux)
                    act = elgato_action("com.elgato.streamdeck.page.goto", "com.elgato.streamdeck.page", "Pages", "Go to Page",
                                        {"PageIndex": names.index(k["goto"]) + 1}, image)
                else:
                    try:
                        hotkey = elgato_hotkey(k["send"])
                    except KeyError:
                        sys.exit(f"config.toml: '{k['label']}' on '{name}' sends '{k['send']}', which the profile export can't map")
                    act = elgato_action("com.elgato.streamdeck.system.hotkey", "com.elgato.streamdeck.system.hotkey",
                                        "Activate a Key Command", "Hotkey", {"Coalesce": True, "Hotkeys": [hotkey] + [NO_HOTKEY] * 3}, image)
                actions[f"{i % 5},{i // 5}"] = act  # "column,row"
            put(f"{base}/Profiles/{ids[name]}/manifest.json", {"Controllers": [{"Actions": actions, "Type": "Keypad"}], "Icon": "", "Name": name})
    print(f"wrote {path.name}: {len(names)} pages. Double-click it on Windows to import it into the Elgato Stream Deck app.")


kb = Controller()


def send(combo, down):
    # ponytail: 1 deck press = 1 key press, mirrored down/up. No sequences/automation (Blizzard ToS).
    # Holding two deck keys that share a modifier: releasing one lets go of it for both.
    mods, key = combo
    if down:
        for m in mods:
            kb.press(m)
        kb.press(key)
    else:
        kb.release(key)
        for m in reversed(mods):
            kb.release(m)


def main():
    cfg = load()
    pages = cfg["pages"]
    if "--preview" in sys.argv:
        return preview(pages)
    if "--sheet" in sys.argv:
        return sheet(pages)
    if "--fetch-icons" in sys.argv:
        return fetch_icons(pages)
    if "--export-profile" in sys.argv:
        return export_profile(pages)

    os.chdir(ROOT)  # Windows: the Stream Deck library loads ./hidapi.dll from the current folder
    decks = DeviceManager().enumerate()
    if not decks:
        sys.exit("No Stream Deck found. Quit the Elgato app (it holds the device); on a Mac run `brew install hidapi`, on Windows put hidapi.dll in this folder.")
    deck = decks[0]
    deck.open()
    deck.reset()
    deck.set_brightness(cfg.get("brightness", 40))
    print(f"{deck.deck_type()} ({deck.key_count()} keys) ready. Ctrl+C to quit.")

    def show(keys):
        images = [PILHelper.to_native_key_format(deck, key_image(deck, keys, i)) for i in range(deck.key_count())]
        with deck:
            for i, img in enumerate(images):
                deck.set_key_image(i, img)

    pager = Pager(pages, send, show)
    deck.set_key_callback(lambda _deck, i, pressed: pager.on_key(i, pressed))
    try:
        while True:
            time.sleep(1)  # unlike Event().wait(), sleep lets Ctrl+C through on Windows
    except KeyboardInterrupt:
        pass
    finally:
        with deck:
            deck.reset()
            deck.close()


if __name__ == "__main__":
    main()
