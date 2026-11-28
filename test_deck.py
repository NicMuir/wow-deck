from pynput.keyboard import Key

from deck import Pager, load, parse

assert parse("1") == ([], "1")
assert parse("M") == ([], "m")
assert parse("space") == ([], Key.space)
assert parse("ctrl+shift+f1") == ([Key.ctrl, Key.shift], Key.f1)
assert parse("alt+shift+-") == ([Key.alt, Key.shift], "-")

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

print("ok")
