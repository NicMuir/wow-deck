# wow-deck

Drives a 15-key Stream Deck directly over USB (no Elgato app) and turns key presses into WoW keybinds.

Pages: **Home** → Utility, Prot Warrior, Frost Mage. Each class has two pages: page 1 is everything you press in a fight, page 2 cooldowns/CC/buffs. Every page has Back.
- Prot Warrior follows KallTorak's *Protection Warrior Guide - Leveling & Endgame* (Mobalytics) and Icy Veins' WoW Forever Protection Warrior rotation.
- Frost Mage follows Asuna_qt's *Frost Mage Guide - Talents, Rotations & More* (Mobalytics) and Icy Veins' WoW Forever Frost Mage rotation.

## Setup

```bash
brew install hidapi
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

- **Quit the Elgato Stream Deck app** — only one program can hold the device.
- Grant your terminal **Accessibility** access (System Settings → Privacy & Security → Accessibility), or keystrokes are silently dropped.

## Set up WoW once

```bash
.venv/bin/python deck.py --sheet
```

The sheet lists every key that needs setup: put the ability (or the listed macro) on that action bar slot and bind the slot to the combo. Enable the Bottom Left, Bottom Right and Right action bars first. Prot and Frost share the same slots, so bindings are done once; each character's bars hold its own spells. Map, Bags, Character, Spellbook, Talents, Quest Log and Nameplates use WoW's default keys.

## Icons

```bash
.venv/bin/python deck.py --fetch-icons
```

Downloads the real WoW spell icon for every key that names one (`icon = "..."` in `config.toml`) from Wowhead's image server into `icons/`. That folder is not committed. Re-run it after adding keys; existing icons are kept. To use your own picture, drop a PNG named after the key label (`Shield Block` → `icons/shield-block.png`). Keys without an icon show their name on a color: red damage, orange AoE, green defensive, purple utility, grey navigation.

## Preview and run

```bash
.venv/bin/python deck.py --preview
```

```bash
.venv/bin/python deck.py
```

`--preview` writes `preview-<page>.png` for every page and lists missing icons. Edit pages in `config.toml`; `test_deck.py` checks navigation and that no combo is used twice.
Keystrokes go to the focused window, so keep WoW in front.
