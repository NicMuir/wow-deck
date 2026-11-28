# wow-deck

Drives a 15-key Stream Deck directly over USB (no Elgato app) and turns key presses into WoW keybinds. Works on Windows and macOS.

Your spells stay on your keyboard. The deck holds what the keyboard is bad at: window toggles, items, travel, and **combo macros** (in-game WoW macros that pair an off-cooldown button with an attack, or stop your cast to fire instantly).

Pages: **Home** → Utility, Prot Warrior, Frost Mage. Every page has Back.
- **Utility** (both characters): windows, nameplates, Skull Marker, mount, hearth, food, bandage, potions.
- **Prot Warrior**: combos (Block+Slam, Block+Revenge, Taunt+Sunder, Oh No!…), then items (elixirs, buff food, weapon stone, explosives). From KallTorak (Mobalytics), Icy Veins and RankedBoost's WoW Forever guides.
- **Frost Mage**: combos (Ice Lance!, Barrier!, Ice Block!, mouseover Polymorph/Decurse, best Mana Gem…), then conjures, buffs and Alliance teleports/portals. From Asuna_qt (Mobalytics), Icy Veins and RankedBoost.

The deck only ever holds Ctrl+Shift (never Alt, WoW's self-cast key), and no macro branches on a held modifier, so the deck can't change what a macro does.

**The layout lives in this program, not on the Stream Deck.** The deck only shows and does something while `deck.py` is running on the computer it's plugged into.

## Windows setup (once)

1. Install **Python 3.11 or newer** from [python.org](https://www.python.org/downloads/) (tick "Add python.exe to PATH").
2. Download `hidapi-win.zip` from the [hidapi releases](https://github.com/libusb/hidapi/releases) and copy `x64\hidapi.dll` into this folder.
3. Quit the **Elgato Stream Deck** app (right-click its tray icon → Quit). Only one program can hold the deck.
4. Double-click **`setup.bat`**. It creates the Python environment, installs packages, runs the tests and downloads the icons.

## macOS setup (once)

```bash
brew install hidapi
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python deck.py --fetch-icons
```

Quit the Elgato app, and grant your terminal **Accessibility** access (System Settings → Privacy & Security → Accessibility), or keystrokes are silently dropped.

## Every time you play

- **Windows:** double-click **`start.bat`**. Keep the window open while you play; Ctrl+C or closing it stops the deck.
- **macOS:** `.venv/bin/python deck.py`

The deck lights up on **Home**. Tap Utility, Prot Warrior or Frost Mage; More/Combos flips a class's two pages; Back goes Home. Keystrokes go to the window in front, so keep WoW focused. If WoW runs as administrator on Windows, run `start.bat` as administrator too, or Windows blocks the keystrokes.

## Set up WoW (once per character)

Print the list of what goes where:

- **Windows:** `.venv\Scripts\python deck.py --sheet`
- **macOS:** `.venv/bin/python deck.py --sheet`

1. Turn on the **Bottom Left, Bottom Right and Right** action bars (Esc → Options → Action Bars).
2. For each line: create the listed macro (`/macro` → New, paste the lines), or drag the item/spell onto the named action bar slot.
3. Bind each slot (Esc → Options → Keybindings → Action Bars): click the slot's binding, then **press the deck key itself** while the deck is running. No typing combos.

Prot and Frost use the same slots per position, so once the bindings exist each character's bars just hold their own macros and items. WoW saves keybinds and macros to your account, so they follow you between computers. Map, Bags, Character, Spellbook, Talents, Quest Log and Nameplates use WoW's default keys and need no setup.

## Icons

`deck.py --fetch-icons` (run by `setup.bat`) downloads the real WoW icon for every key that names one (`icon = "..."` in `config.toml`) from Wowhead's image server into `icons/`. That folder is not committed. Re-run it after adding keys; existing icons are kept. To use your own picture, drop a PNG named after the key label (`Block+Slam` → `icons/block-slam.png`). Keys without an icon show their name on a color: red damage, orange AoE, green defensive, purple utility, grey navigation.

## Changing the layout

Edit `config.toml`, then:

- `deck.py --preview` writes `preview-<page>.png` for every page and lists missing icons.
- `test_deck.py` checks navigation, that no combo is used twice, and that nothing uses Alt or `[mod:]`.

Restart the deck to load the new layout.
