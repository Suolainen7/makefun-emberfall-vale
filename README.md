# Emberfall Vale — an open-world micro-adventure

[![make.fun](https://make.fun/badge/best-open-world-game-20261224-0000.svg)](https://make.fun/bounty/best-open-world-game-20261224-0000)
![rank](https://make.fun/badge/best-open-world-game-20261224-0000/Suolainen7/makefun-emberfall-vale/rank.svg)
![reward](https://make.fun/badge/best-open-world-game-20261224-0000/Suolainen7/makefun-emberfall-vale/reward.svg)

Entry for the make.fun bounty
[**"Make the best open world game"**](https://make.fun/bounty/best-open-world-game-20261224-0000).

A complete, original open-world game in **one static HTML file**. No
network requests, no external assets — every pixel is drawn
procedurally with Canvas 2D. Open `game/index.html` in a desktop
browser and play offline.

## The world

A 3400×2500 valley you can cross on foot or by steam-cart:

- **Emberfall Town** — fountain plaza, 14 cottages, Elder Maren
- **Whisperwood** — pine forest where ember crystals glow; slimes roam
- **Old Windmill**, a river with a wooden bridge, a lake with a harbor
- **Emberlight Lighthouse** — rotating twin beams after dusk
- **Castle Brightmere** — twin bannered towers in the north-east
- **Summit Beacon** — a snowline peak above the vale

## The quest chain (5 parts)

1. Speak with Elder Maren in town
2. Gather 5 ember crystals in Whisperwood
3. Carry them to the lighthouse (the steam-cart is faster — **E** beside it)
4. Ride to the castle gate and warn the wardens
5. Climb the summit and light the beacon

A golden marker, a dashed in-world route and a live minimap route
always show the way. After the finale the vale stays open for free roam.

## Systems

- On-foot movement with sprint and stamina, mouse-aimed sword combat
  against slimes, coins and health
- Drivable steam-cart: throttle, brake, reverse, steering, steam puffs
- A 4-minute day/night cycle with stars, moon, lit windows and
  lighthouse beams; passing rain showers
- HUD with quest tracker, health/stamina, coins, clock and minimap;
  **M** opens the full map
- Title, pause, defeat and victory screens

## Controls

| Input | Action |
|---|---|
| WASD / Arrows | Move (driving: W/S throttle, A/D steer) |
| Shift | Sprint |
| E | Talk / enter & exit the steam-cart / light the beacon |
| Mouse + Click (or Space) | Aim and swing the sword |
| M | Full map |
| P | Pause |
| R | Restart after defeat/victory |

## Repository layout

- `game/index.html` — the entire game (single file, offline)
- `main.ts` — Node 22+ check/build script: validates the game is
  offline, parses the inline script, verifies screenshots, then hands
  the entry in with the vendored library (game/, screenshots/ and
  `dossier.json` to the output directory).
  Run locally: `mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts`
- `vendor/makefun-game.ts` — copied unchanged from the official kit
- `screenshots/` — 4 staged scenes; the game stages the identical
  scenes at `game/index.html#shot=1` … `#shot=4`
- `LICENSE` — MIT

## License

MIT, see `LICENSE`.
