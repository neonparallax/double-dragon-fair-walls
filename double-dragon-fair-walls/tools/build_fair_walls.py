"""Build Double Dragon: Fair Walls 1.0 from an original ROM and write the IPS patch.

    python3 build_fair_walls.py "Double Dragon (USA).nes"

Needs: Python 3, plus fair_walls_base.py and ips.py from this folder.
The ROM must be Double Dragon (USA) with its 16-byte iNES header
(headered CRC32 62AFE166, No-Intro headerless CRC32 0F1CC048). No ROM is included.

Steps:
 1. fair_walls_base.py adds the warning: a flush brick face that wobbles during each brick's
    fuse (new sprite frames sharing the brick hitbox), parked where it can't collide, and the
    code that puts the brick back in place when it fires. (This base also replaced the random
    heights with a fixed sequence; step 2 undoes that.)
 2. This script restores the original's random height, last-column rule and fuse table, then
    sets the fuse to at least half a second, adds the last-column pause, and selects the brick
    sprite set before each warning.
"""
import sys, os, subprocess, zlib, tempfile
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import ips

src = sys.argv[1]
orig = open(src, 'rb').read()
assert zlib.crc32(orig) == 0x62AFE166, "expected Double Dragon (USA) with iNES header (CRC32 62AFE166)"
b6 = lambda a: 16 + 6*0x4000 + a - 0x8000          # PRG bank 6 at $8000
b7 = lambda a: 16 + 7*0x4000 + a - 0xC000          # fixed bank at $C000

# 1. warning base (40-frame fuse placeholder; replaced below)
tmp = os.path.join(tempfile.mkdtemp(), 'base.nes')
subprocess.run([sys.executable, os.path.join(here, 'fair_walls_base.py'), src, tmp, '0x14'], check=True, stdout=subprocess.DEVNULL)
r = bytearray(open(tmp, 'rb').read())

# 2a. restore the original random height (JSR $FDEF + LSR LSR AND #3), last-column rule, fuse table
for a, n in ((0xD296, 7), (0xD2AB, 2), (0xD350, 4)):
    r[b7(a):b7(a+n)] = orig[b7(a):b7(a+n)]
# 2b. the base's sequence reset hooks are no longer needed: point them at the game's "no brick" exit
for h in (0xD26D, 0xD274, 0xD286):
    assert r[b7(h):b7(h+3)] == bytes([0x4C, 0xBE, 0x98]); r[b7(h):b7(h+3)] = bytes([0x4C, 0x0B, 0xD3])
# 2c. new spawn routine at $98A0 (reuses the base's sequence space)
PAUSE = (0xE4, 0x07)                                # RAM $07E4: last-column pause counter
code = [0xA9,0x10, 0x95,0x9A,                       # brick sprite set before the warning
        0xA5,0x15, 0x29,0x0C, 0xC9,0x0C, 0xD0,0x0D,  # last column of a wall?
        0xCE,*PAUSE, 0x30,0x05, 0x68,0x68, 0x4C,0x0B,0xD3,   # still pausing: no brick yet
        0xA9,0x18, 0x2C,                            # brick now; ~50 frames of quiet after it
        0xA9,0x00, 0x8D,*PAUSE, 0x4C,0xEF,0xFD]     # other columns: no pause. Then the original RNG.
r[b6(0x98A0):b6(0x98C8)] = bytes(code) + bytes(40 - len(code))
r[b7(0xD296):b7(0xD299)] = bytes([0x20, 0xA0, 0x98])
# 2d. fuse per height in ticks of 2 frames: low, waist, chest, top = 30, 30, 48, 64 frames
r[b7(0xD350):b7(0xD354)] = bytes([15, 15, 24, 32])

out = 'Double Dragon (Fair Walls 1.0).nes'
open(out, 'wb').write(r)
open('Double Dragon Fair Walls 1.0.ips', 'wb').write(ips.make(orig, bytes(r)))
print(out, 'CRC32 %08X' % zlib.crc32(r), '(expected 7CDC7B16)')
