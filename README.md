[README.md](https://github.com/user-attachments/files/36017599/README.md)
# Double Dragon: Fair Walls

**NES fix: the Mission 4 wall bricks warn you before they fire.**

Mission 4 of *Double Dragon* opens with two walls whose bricks shoot out at Billy. In the original, each brick sits invisible in the wall and fires after a short random delay, at a random height. There's nothing to see, so getting through is mostly luck. Worse, the last column of each wall never gives you a safe opening, so even a perfect player usually takes a hit there.

**Fair Walls** keeps the game exactly as designed (one brick at a time, in the column in front of you, at random heights) and only adds what's needed to make it fair:

- Every brick visibly wobbles in the wall before it fires. The wobble is harmless.
- Every brick wobbles for at least half a second, so you always have time to react. Higher bricks still take longer, as in the original.
- The last column of each wall pauses briefly after each brick, so there's always a way through.

Nothing else is changed. Missions 1-3 play identically.

![Title screen](screenshots/title.png) ![Walking under a top brick](screenshots/brick-overhead.png) ![Waiting out a low brick](screenshots/brick-wait.png)

![Wall run](screenshots/wall-run.gif)

## How to play the walls

Watch the brick wobbling in front of you. A top brick passes over your head, so walk under it. For anything lower, stop (or step back), let it fire and go back in, then move on.

## Download

| Patch | Apply to |
|---|---|
| [`Double Dragon Fair Walls 1.0.ips`](patches/Double%20Dragon%20Fair%20Walls%201.0.ips) | Double Dragon (USA) |

Patch with any IPS patcher (Floating IPS, Lunar IPS, RomPatcher.js). **No ROMs are provided.**

### Base ROM

`Double Dragon (USA).nes`, with its 16-byte iNES header

| | CRC32 | SHA-1 |
|---|---|---|
| Base, without header (No-Intro) | `0F1CC048` | `96356da50ff4cd4e3d399181ac19dafbf298eea8` |
| Base, with header | `62AFE166` | `84698b12f4e56a37c67bb47359758124c9b012bb` |
| Patched, with header | `7CDC7B16` | `03a085b46dce35ee2f7112164778b09898ed7bc4` |

## What changed

| | Original | Fair Walls |
|---|---|---|
| Warning before a brick fires | none (invisible) | brick wobbles in the wall |
| Warning time, low / waist / chest / top | 12 / 24 / 48 / 64 frames | 30 / 30 / 48 / 64 frames |
| Brick heights | random | random (same random number generator) |
| Last column of each wall | bricks back to back, no opening | about 50 frames of quiet after each brick |

The warning is a flush brick face that jiggles in place, drawn with two new sprite frames that share the brick's hitbox. During the warning it is parked where it can't collide, and it is put back in place when it fires. The game's mapper (MMC1) is unchanged, so the patch runs anywhere the original does.

## Testing

- **Randomized attempts:** a scripted player with human reaction times (a third to half a second) tried both walls from random starting states in FCEUX.
  - Original (40 attempts): 2% got through without a hit (4.8 hits on average).
  - Original plus a warning only: hits drop, but the player stalls in the last column most of the time, because there's never an opening there.
  - Fair Walls (30 attempts): every attempt got through without a hit, in about 15 seconds.
- **Missions 1-3:** identical to the original (game state compared frame by frame).
- **Real hardware:** Analogue Pocket (openFPGA NES core).

The `tools/` folder has the Python script that builds the patch from an original ROM you supply (`python3 build_fair_walls.py "Double Dragon (USA).nes"`). It reproduces the release byte for byte. No ROM is included.

## Credits

- **NeonStreetlight**: concept, design, hardware testing
- Made with the help of **Claude** (Anthropic): disassembly, patch, test tools

*Double Dragon* is © Technos Japan / Arc System Works. This project distributes a patch only.
