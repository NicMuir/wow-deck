from pynput.keyboard import Key

from pynput.keyboard import KeyCode

from deck import Pager, char_key, load, parse

assert parse("1") == ([], char_key("1"))
assert parse("M") == ([], char_key("m"))
assert parse("space") == ([], Key.space)
assert parse("ctrl+shift+f1") == ([Key.ctrl, Key.shift], Key.f1)
assert parse("ctrl+shift+-") == ([Key.ctrl, Key.shift], char_key("-"))

# AC8: on Windows, chars become fixed virtual-key codes (real key presses on any layout)
assert char_key("q", windows=True) == KeyCode.from_vk(0x51)
assert char_key("1", windows=True) == KeyCode.from_vk(0x31)
assert char_key("-", windows=True) == KeyCode.from_vk(0xBD)
assert char_key("=", windows=True) == KeyCode.from_vk(0xBB)
assert char_key("q", windows=False) == "q"

pages = load()["pages"]

# AC1: navigation, no deck attached, and no keystrokes from navigation keys
sent, shown = [], []
pager = Pager(pages, send=lambda combo, down: sent.append((combo, down)), show=shown.append)


def press(label):
    i = next(i for i, k in enumerate(pages[pager.page]) if k.get("label") == label)
    pager.on_key(i, True)
    pager.on_key(i, False)


assert pager.page == "home"
for cls in ("prot", "frost"):
    press("Prot Warrior" if cls == "prot" else "Frost Mage")
    assert pager.page == f"{cls}-1"
    press("More")
    assert pager.page == f"{cls}-2"
    press("Combos")
    assert pager.page == f"{cls}-1"
    press("Back")
    assert pager.page == "home"
press("Utility")
assert pager.page == "utility"
press("Back")
assert pager.page == "home"
assert sent == [], sent
assert shown[-1] is pages["home"]

# a held ability is released with its own combo even if the page changes mid-hold
press("Prot Warrior")
pager.on_key(0, True)  # Shield Block down
press("Back")
pager.on_key(0, False)
shield_block = parse("ctrl+shift+1")
assert sent == [(shield_block, True), (shield_block, False)], sent

# AC5: no combo used twice within Utility + one class (Utility defaults included)
for cls in ("prot", "frost"):
    combos = [k["send"] for p in ("utility", f"{cls}-1", f"{cls}-2") for k in pages[p] if "send" in k]
    dupes = {c for c in combos if combos.count(c) > 1}
    assert not dupes, f"{cls}: {dupes}"

# AC5: the deck never holds Alt (WoW self-cast), and no macro branches on a held modifier
for name, keys in pages.items():
    for k in keys:
        assert "alt" not in k.get("send", "").split("+"), f"{name} '{k['label']}' uses alt"
        assert "mod:" not in k.get("macro", ""), f"{name} '{k['label']}' macro uses [mod:]"

# AC9: the Elgato profile has every page, Home first, working page jumps, Windows hotkeys and images
import io, json, tempfile, zipfile
from pathlib import Path
from deck import export_profile

with tempfile.TemporaryDirectory() as tmp:
    export_profile(pages, Path(tmp) / "t.streamDeckProfile")
    # read into memory: an open zip file would stop Windows from deleting the temp folder
    z = zipfile.ZipFile(io.BytesIO((Path(tmp) / "t.streamDeckProfile").read_bytes()))
    files = set(z.namelist())
    read = lambda name: json.loads(z.read(name))
    assert "package.json" in files
    (root,) = [f for f in files if f.endswith(".sdProfile/manifest.json")]
    base = root.rsplit("/", 1)[0]
    page_ids = read(root)["Pages"]["Pages"]
    manifests = [read(f"{base}/Profiles/{pid}/manifest.json") for pid in page_ids]
    names = [m["Name"] for m in manifests]
    assert names[0] == "home" and sorted(names) == sorted(pages), names
    for m in manifests:
        actions = m["Controllers"][0]["Actions"]
        labeled = [(i, k) for i, k in enumerate(pages[m["Name"]]) if "label" in k]
        assert len(actions) == len(labeled), m["Name"]
        for i, k in labeled:
            a = actions[f"{i % 5},{i // 5}"]
            assert f"{base}/Profiles/{page_ids[names.index(m['Name'])]}/{a['States'][0]['Image']}" in files
            if "goto" in k:
                assert names[a["Settings"]["PageIndex"] - 1] == k["goto"], (m["Name"], k["label"])
            else:
                hk = a["Settings"]["Hotkeys"][0]
                if k["send"] == "ctrl+shift+1":
                    assert (hk["KeyModifiers"], hk["KeyCtrl"], hk["KeyShift"], hk["NativeCode"], hk["VKeyCode"]) == (3, True, True, 49, 49)
                if k["send"] == "ctrl+shift+-":
                    assert (hk["NativeCode"], hk["QTKeyCode"], hk["VKeyCode"]) == (189, 45, -1)
                if k["send"] == "m":
                    assert (hk["KeyModifiers"], hk["NativeCode"]) == (0, 77)

print("ok")
