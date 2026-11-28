# wow-deck

Turns a 15-key Stream Deck (MK.2) into WoW keybinds. On Windows it builds a profile for Elgato's free Stream Deck app. It can also drive the deck itself from Python, without the Elgato app.

Your spells stay on your keyboard. The deck holds what the keyboard is bad at: window toggles, items, travel, and **combo macros**. These are in-game WoW macros that pair an off-cooldown button with an attack, or stop your cast so another spell fires instantly.

Pages: **Home** → Utility, Prot Warrior, Frost Mage. Every page has Back.
- **Utility** (both characters): windows, nameplates, Skull Marker, mount, hearth, food, bandage, potions.
- **Prot Warrior**: levels 21–30 from KallTorak's guide (shouts, stance-swap Retaliation/Disarm/Hamstring, Last Stand, Shield Wall, Fear, Challenging Shout…), then items (elixirs, buff food, weapon stone, explosives). From KallTorak (Mobalytics), Icy Veins and RankedBoost's WoW Forever guides.
- **Frost Mage**: combos (Ice Lance!, Barrier!, Ice Block!, mouseover Polymorph/Decurse, best Mana Gem…), then conjures, buffs and Alliance teleports/portals. From Asuna_qt (Mobalytics), Icy Veins and RankedBoost.

The deck only ever holds Ctrl+Shift, never Alt (WoW's self-cast key). No macro branches on a held modifier, so the deck can't change what a macro does.

## Windows setup (once)

1. Install the **Elgato Stream Deck** app from [elgato.com](https://www.elgato.com/downloads), version 7.1 or newer. It's free.
2. Install **Python 3.11 or newer** from [python.org](https://www.python.org/downloads/). Tick "Add python.exe to PATH".
3. Double-click **`setup.bat`**. It installs packages, runs the tests, downloads the icons and writes **`WoW.streamDeckProfile`**.
4. Double-click **`WoW.streamDeckProfile`**. The Elgato app imports it as a profile called **WoW**. Pick it for your deck in the app.

That's it: the Elgato app runs the deck from now on, starts with Windows, and Python isn't needed while you play. The deck shows **Home**. Tap Utility, Prot Warrior or Frost Mage; More/Combos flips a class's two pages; Back goes Home.

If the import fails or a page jump lands on the wrong page, open an issue with what the app says. Elgato doesn't publish the profile format; this one is copied from a real Windows export.

### Alternative: direct mode, without the Elgato app

1. Download `hidapi-win.zip` from the [hidapi releases](https://github.com/libusb/hidapi/releases) and copy `x64\hidapi.dll` into this folder.
2. Quit the Elgato app (right-click its tray icon → Quit). Only one program can hold the deck.
3. Double-click **`start.bat`** every time you play, and keep its window open. Ctrl+C or closing it stops the deck.

If WoW runs as administrator, run `start.bat` as administrator too, or Windows blocks the keystrokes.

## macOS (direct mode only)

```bash
brew install hidapi
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python deck.py --fetch-icons
.venv/bin/python deck.py
```

Quit the Elgato app. Also grant your terminal **Accessibility** access (System Settings → Privacy & Security → Accessibility), or keystrokes are silently dropped. The profile export targets the Windows Elgato app only.

Keystrokes go to the window in front, so keep WoW focused.

## Set up WoW (once per character)

Print the list of what goes where:

- **Windows:** `.venv\Scripts\python deck.py --sheet`
- **macOS:** `.venv/bin/python deck.py --sheet`

1. Turn on the **Bottom Left, Bottom Right and Right** action bars (Esc → Options → Action Bars).
2. For each line: create the listed macro (`/macro` → New, paste the lines), or drag the item/spell onto the named action bar slot.
3. Bind each slot (Esc → Options → Keybindings → Action Bars): click the slot's binding, then **press the deck key itself**. No typing combos.

### Prot rotation (keyboard, not the deck)

From KallTorak's Mobalytics guide, levels 21–30. You live in **Defensive Stance**, so fill its bar (keys 1–8). Put the same things on the **Battle Stance** bar: there, key 1 also swaps you back to Defensive.

| Key | Spell or macro | Lines |
|---|---|---|
| 1 | Block+Revenge | `#showtooltip Revenge` / `/cast Defensive Stance` / `/cast Shield Block` / `/cast Revenge` |
| 2 | Sunder Armor | the spell itself |
| 3 | Taunt+Sunder | `#showtooltip Taunt` / `/cast [stance:2,@target,harm,nodead] Taunt` / `/cast [@target,harm,nodead] Sunder Armor` |
| 4 | Interrupt | `#showtooltip` / `/cast [equipped:Shields] Shield Bash; Pummel` |
| 5 | Heroic Strike | the spell itself |
| 6 | Thunder Clap | the spell itself |
| 7 | Victory Rush | `#showtooltip Victory Rush` / `/targetenemy [noexists][dead]` / `/cast Victory Rush` |
| 8 | Cleave | the spell itself |

Each `/` starts a new line in the macro.

**Single target:** keep Battle Shout up → Charge → Shield Block on cooldown → Revenge when lit → Victory Rush after a kill → Demo Shout → Sunder to 5 → Thunder Clap → Heroic Strike with spare rage.
**Packs:** Charge → Thunder Clap on cooldown → Demo Shout → Shield Block → Revenge → Sunder → Retaliation on big pulls → Cleave with spare rage.

**Talents 21–30:** 21–22 Master of Defense, 23 Improved Thunder Clap, 24 Improved Bloodrage, 25 Vanguard, 26 Improved Bloodrage, 27–29 Improved Sunder Armor, 30 Concussion Blow.

At level 40 (Shield Slam), add Block+Slam: `#showtooltip Shield Slam` / `/cast Shield Block` / `/cast Shield Slam`.

Prot and Frost use the same slots per position, so once the bindings exist each character's bars just hold their own macros and items. WoW saves keybinds and macros to your account, so they follow you between computers. Map, Bags, Character, Spellbook, Talents, Quest Log and Nameplates use WoW's default keys and need no setup.

## Icons

`deck.py --fetch-icons` (run by `setup.bat`) downloads the real WoW icon for every key that names one (`icon = "..."` in `config.toml`) from Wowhead's image server into `icons/`. That folder is not committed. Re-run it after adding keys; existing icons are kept. To use your own picture, drop a PNG named after the key label (`Last Stand` → `icons/last-stand.png`). Keys without an icon show their name on a color: red damage, orange AoE, green defensive, purple utility, grey navigation.

## Changing the layout

Edit `config.toml`, then:

- `deck.py --preview` writes `preview-<page>.png` for every page and lists missing icons.
- `test_deck.py` checks navigation, that no combo is used twice, that nothing uses Alt or `[mod:]`, and the exported profile.

Then run `deck.py --export-profile` and import the new `WoW.streamDeckProfile` (delete the old WoW profile in the Elgato app first), or restart direct mode.

## License

MIT, see [LICENSE](LICENSE). World of Warcraft icons are Blizzard's; they're downloaded to your computer, not shipped here. Not affiliated with Blizzard or Elgato.
