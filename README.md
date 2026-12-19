# Christmas Port – Late Evening (World of Warships)

A client-side visual mod for the World of Warships 2027 New Year port (update 15.11, `Dock_NewYear2027`).
It turns the stock winter-dawn lighting into a late-evening scene:

- a lower, redder sun and a darker, bluer sky and fog
- more stars, and a slightly cool colour grade
- *optional:* soft, unseen dynamic lights: fill light over the village, warm lights on your ship
  (deck, both sides and stern), and a light on the 2027 sign

Models, the Christmas tree and the event itself are untouched. Only you see the change.

> **Unofficial fan mod, not reviewed or approved by Wargaming.** It is a client-side visual change
> only: it adds override files in `res_mods` (the folder the game provides for mods) and does not
> modify the game's original files, run code inside the game, or affect gameplay. It's a visual mod
> of the kind Wargaming's
> [Game Client Modification Policy](https://worldofwarships.com/en/news/general-news/game-client-modification-policy/)
> allows, but as with any mod not listed on the official Discord, you use it at your own risk.

![Ship and town at late evening](docs/ship-evening.jpg)
![Village and Christmas market](docs/village-panorama.jpg)
![Port overview](docs/port-overview.jpg)

## Install / uninstall

1. Download `ChristmasPort_LateEvening.zip` from **Releases** and unzip it anywhere.
2. Double-click **`Install.bat`**.
3. Pick your World of Warships folder. Steam libraries and Wargaming Game Center installs are found
   automatically, or you can paste a path.
4. Choose **Install** or **Uninstall**, then restart the game.

- Windows may show "Windows protected your PC". Click **More info**, then **Run anyway**.
  The script is plain text (`ChristmasPortEvening.ps1`); it only copies or removes the files in `files/`.
- If a file the mod replaces already exists (another mod), it is backed up and restored on uninstall.
  Uninstall only deletes files that exactly match this mod's.
- Aslain modpack users: the mod is also placed in `Aslain_Modpack\Custom_mods`, so modpack reinstalls keep it.
- After a game update, run `Install.bat` again.
- Upgrading: just run the new version's `Install.bat`. It recognises files from earlier versions
  (`known_hashes.txt`), so it doesn't back them up, and uninstall removes any version.

## How it works

Each port is its own resource package (`res_packages/spaces_dock_*.pkg` with an index in
`bin/<build>/idx/`). Files placed under `bin/<build>/res_mods/` with the same path override the packaged ones.

| File | What it controls |
|---|---|
| `spaces/Dock_NewYear2027/space.ubersettings` | Plain-text lighting: sun angle and colour, sky dome, fog, exposure, stars, colour grading |
| `content/prefabs/Dock_NewYear2027/d_NewYear2027_garlandTree/*.prefab` | JSON object groups. The port's lamps are `particles/env_lightSource.xml` effect nodes, `Intensities = [R, G, B, size, 1, 1]`. The fill lights are added here. Node keys must be hex strings, or the game silently drops the node. |

## Tools (for tweaking)

Python 3, standard library only. Put your game folder in `wows_dir.txt` or set `WOWS_DIR`.

| Script | Purpose |
|---|---|
| `tools/wowspkg.py` | Read-only lister/extractor for `.idx`/`.pkg` archives |
| `tools/tune.py` | `diff` / `install` / `remove` the lighting preset (`PRESET` dict) |
| `tools/lights.py` | `install` / `remove` the fill lights (`FILL_LIGHTS` list) |
| `tools/build_dist.py` | Rebuild `installer/files` and `dist/ChristmasPort_LateEvening.zip` |
| `tools/topdown.py` | Render a top-down map of the port layout, used for placing lights |

Run them with `python -I tools/<script>.py ...`, then restart the game client.

## Disclaimer

Unofficial fan mod, not affiliated with, reviewed or endorsed by Wargaming. Use at your own risk. World of Warships and its game files are
property of Wargaming. The files under `installer/files` are modified copies of game files, included so the mod works.
