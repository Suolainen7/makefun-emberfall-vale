# Emberfall Vale — an open-world micro-adventure

[![make.fun](https://make.fun/badge/best-open-world-game-20261224-0000.svg)](https://make.fun/bounty/best-open-world-game-20261224-0000)
![rank](https://make.fun/badge/best-open-world-game-20261224-0000/Suolainen7/makefun-emberfall-vale/rank.svg)
![reward](https://make.fun/badge/best-open-world-game-20261224-0000/Suolainen7/makefun-emberfall-vale/reward.svg)

Entry for the make.fun bounty [**"Make the best open world game"**](https://make.fun/bounty/best-open-world-game-20261224-0000)
(deadline 2026-12-27 00:00 UTC).

A complete, original open-world game in **one static HTML file** — no
network requests, no external assets, every pixel drawn procedurally
with Canvas 2D. Open `game/index.html` in a desktop browser and play
offline.

## The world

A 3400×2500 procedurally-painted valley you can cross on foot or by
steam-cart:

- **Emberfall Town** — fountain plaza, 14 cottages, Elder Maren
- **Whisperwood** — pine forest where ember crystals glow; slimes roam
- **Old Windmill**, a river with a wooden bridge, and a lake with a harbor and sailboat
- **Emberlight Lighthouse** — rotating twin beams at dusk
- **Castle Brightmere** — twin bannered towers in the north-east
- **Summit Beacon** — snowline peak above the clouds of the vale

## The quest chain (5 parts)

1. Speak with Elder Maren in town
2. Gather 5 ember crystals in Whisperwood
3. Carry them to the lighthouse (the steam-cart is faster — press **E** beside it)
4. Ride to the castle gate and warn the wardens
5. Climb the summit and light the beacon

A golden marker, dashed in-world route and live minimap route always
show the way. After the finale the vale stays open for free roam.

## Systems

- On-foot movement with sprint + stamina, mouse-aimed sword combat vs. slimes, coins, health
- Drivable steam-cart (accelerate / brake / reverse / steer, steam particles)
- 4-minute day/night cycle: sunrise and sunset warmth, stars, moon, fireflies, lit windows and lamps
- Passing rain showers, animated lake sparkle, fountain, windmill sails
- HUD: quest tracker, health/stamina, coins, clock, minimap with route; **M** opens the full map
- Title screen, pause, defeat/victory screens, restart

## Controls

| Input | Action |
|---|---|
| WASD / Arrows | Move (drive: W/S throttle, A/D steer) |
| Shift | Sprint |
| E | Talk / enter & exit the steam-cart / light the beacon |
| Mouse + Click (or Space) | Aim and swing sword |
| M | Full map |
| P | Pause |
| R | Restart after defeat/victory |

## Repository layout

- `game/index.html` — the entire game (single file, offline)
- `main.ts` — Node 22+ check/build script: validates offline-ness and
  script syntax, verifies screenshots, copies `game/` to `out/`.
  Run: `node main.ts`
- `screenshots/` — 4 staged scenes (title/town, crystal forest,
  steam-cart to the lighthouse, summit beacon at night)
- `render-screenshots.py` — how the screenshots were produced (below)
- `LICENSE` — MIT

## Screenshot method (honest note)

The build environment's headless Chromium is blocked by policy, so the
four images in `screenshots/` are **program-rendered equivalents**
(Pillow) of the game's staged scenes — same world layout, palette, HUD
and quest states — not browser captures. The game itself stages the
identical scenes at `game/index.html#shot=1` … `#shot=4`; re-capture
those in a desktop browser before submitting if the rules require
literal browser screenshots.

## Before submitting (owner checklist)

- [ ] Add `vendor/makefun-game.ts`, copied unchanged from the official
      make.fun kit (not included here — it must come from the kit, so it
      was deliberately not fabricated).
- [ ] Attach the AI coding-agent session transcripts, per bounty rules.
- [ ] Optionally re-capture screenshots in a real browser (`#shot=1..4`).
- [ ] Push to a public GitHub repository owned by your account, created
      after the competition opened, then submit before the deadline.
