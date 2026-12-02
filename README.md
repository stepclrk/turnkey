# Turnkey

A maze game for phone and desktop browsers. You are a wizard turned into a key: take a
colour, open the doors of that colour, avoid the ghosts and find the exit. Six worlds, 60 levels.

It began as a homage to *Bewitched* (Imagine Software, VIC-20, 1983). The mechanics come from
that game; the code, graphics and levels are new.

## Play

The whole game is `index.html`. Open it in a browser, or serve the folder:

```
python3 -m http.server 8000
```

- Touch: swipe to steer, tap to stop.
- Keyboard: arrow keys or WASD, space to stop, Esc or P to pause.

## How it is built

One self-contained HTML file: markup, styles and script together, drawn on a canvas, sound from
the Web Audio API. No build step and no libraries. The only outside resources are two Google
Fonts (Unbounded and Figtree).

Inside the script:

| Part | What it does |
| --- | --- |
| `levelCfg(i)` | What level `i` contains: size, doors, ghosts, power-ups, spikes, darkness. |
| `genLevel(cfg)` | Builds the level from a fixed seed, so every level is the same each time. |
| rules | Movement, doors, ghosts, hazards, stars. |
| drawing | Canvas rendering, camera, lantern darkness. |
| interface | Home, level map, pause and result screens. |

The level code sits between `/*LOGIC-START*/` and `/*LOGIC-END*/` so the tests can load it without a browser.

### Why levels cannot become unwinnable

The maze is a spanning tree hanging off the open top corridor, so each door on the route to the
exit has to be opened. All four colours always wait in niches in the top wall, off the corridor,
and doors stay open once opened. Shrines, portals and big sparks sit in dead ends, so nothing on
the way out passes through them.

### Worlds

1. The Cellars: keys, doors, drifting ghosts.
2. Drowned Vaults: colour shrines, stalkers, the hourglass.
3. The Ossuary: portals, wardens, haste.
4. Clockwork Deep: timed spikes.
5. The Lightless: darkness and wraiths.
6. The Crown Vault: everything, and keys that tarnish after one door.

### Near-miss design

- A loss shows how many doors were left, one pip per door on the way out.
- A loss with only the exit door left offers one extra heart, once per level.
- A win one or two sparks, or one hit, short of three stars says so.

Levels are fixed, so every near-miss shown is a real one. Nothing is tuned to make the player fail just short.

### Saved progress

Stars are kept in `localStorage`. When the page runs as a Claude artifact with the `db` and
`user` capabilities declared, they are also saved per signed-in viewer and merged on load.
Outside that host the cloud part does nothing.

## Tests

```
node tests/check_levels.js          # all 60 levels: solvable, items placed validly
python3 tests/near_miss.py          # near-miss screens and the second chance
python3 tests/playthrough.py        # a bot plays all 60 levels through the real page
python3 tests/playthrough.py 0 10   # or a range (0-based, end exclusive)
```

The browser tests need Python with Playwright. Set `CHROME=/path/to/chrome` to use an installed
browser. They inject a test hook at the `/*HOOK*/` marker in a temporary copy of the page.

The playthrough bot is invulnerable. A pass shows each level can be finished and runs without
errors; it does not show the difficulty is right.

## Not yet done

- Difficulty has not been tuned by people playing it.
- Level 6-2 has one portal pair instead of two (not enough dead ends).

## Licence

Copyright © 2026 stepclrk. All rights reserved.

No open licence is granted. You may view the code here, but you may not copy, modify or
distribute it without permission. This may change later.
