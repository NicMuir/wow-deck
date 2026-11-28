# wow-deck

Drives a 15-key Stream Deck directly over USB (no Elgato app) and turns key presses into WoW keybinds.

Your spells stay on your keyboard. The deck holds what the keyboard is bad at: window toggles, items, travel, and **combo macros** (in-game WoW macros that pair an off-cooldown button with an attack, or stop your cast to fire instantly).

Pages: **Home** → Utility, Prot Warrior, Frost Mage. Every page has Back.
- **Utility** (both characters): windows, nameplates, Skull Marker, mount, hearth, food, bandage, potions.
- **Prot Warrior**: combos (Block+Slam, Block+Revenge, Taunt+Sunder, Oh No!…), then items (elixirs, buff food, weapon stone, explosives). From KallTorak (Mobalytics), Icy Veins and RankedBoost's WoW Forever guides.
- **Frost Mage**: combos (Ice Lance!, Barrier!, Ice Block!, mouseover Polymorph/Decurse, best Mana Gem…), then conjures, buffs and Alliance teleports/portals. From Asuna_qt (Mobalytics), Icy Veins and RankedBoost.

The deck only ever holds Ctrl+Shift (never Alt, WoW's self-cast key), and no macro branches on a held modifier, so the deck can't change what a macro does.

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

The sheet lists every key that needs setup: create the listed macro (`/macro`) or drag the item/spell onto that action bar slot, and bind the slot to the combo. Enable the Bottom Left, Bottom Right and Right action bars first. Prot and Frost share the same slots, so bindings are done once; each character's bars hold its own spells. Map, Bags, Character, Spellbook, Talents, Quest Log and Nameplates use WoW's default keys.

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
