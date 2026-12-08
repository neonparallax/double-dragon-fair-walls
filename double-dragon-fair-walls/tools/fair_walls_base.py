# Double Dragon: Fair Walls - base step (used by build_fair_walls.py).
# Adds the wobbling brick warning to Double Dragon (USA): new flush-brick sprite frames that share the
# brick hitbox, the warning parked out of collision during the fuse, and the code that restores the brick
# when it fires. It also swaps the random heights for a fixed sequence; build_fair_walls.py undoes that.
# Usage: python3 fair_walls_base.py in.nes out.nes 0x14
import sys, zlib
src, dst = sys.argv[1], sys.argv[2]
W = int(sys.argv[3],0) if len(sys.argv)>3 else 0x20      # warning length (object ticks; 1 tick = 2 frames)
rom = bytearray(open(src,'rb').read())
H = 16
B6 = H + 6*0x4000          # bank 6, mapped at $8000 during gameplay
B7 = H + 7*0x4000          # fixed bank at $C000
def b6(a): return B6 + a - 0x8000
def b7(a): return B7 + a - 0xC000
def put(off, data, expect=None):
    if expect is not None:
        assert rom[off:off+len(expect)] == bytes(expect), (hex(off), rom[off:off+len(expect)].hex())
    rom[off:off+len(data)] = bytes(data)
lo = lambda a: a & 0xFF; hi = lambda a: a >> 8
CNT = (0xF0, 0x07)          # $07F0: brick sequence counter (unused RAM, cleared at power-on)
D = 0x18                    # warning brick sits D deeper / D lower so it can't touch the player

SEQ, TBL, BLK = 0x98A0, 0x98E0, 0xBFC0
FLUSH = 0x0C                # unused frame number in sprite set $10 (bank 3 frame table at $AFBE)
JIG = int(sys.argv[4],0) if len(sys.argv)>4 else 0x01
FX, FY = (int(sys.argv[5],0), int(sys.argv[6],0)) if len(sys.argv)>6 else (-8, 8)
assert rom[b6(0x98A0):b6(0x98F0)] == bytes(0x50) and rom[b6(0xBFB2):b6(0xBFE8)] == bytes(0x36)
# next height for this wall: table[wall*8 + counter], counter advances 0..7 and wraps
seq = [0xA9,0x10, 0x95,0x9A, 0xA5,0x15, 0x29,0x10, 0x4A, 0x0D,*CNT, 0xA8, 0xB9,lo(TBL),hi(TBL),
       0x48, 0xEE,*CNT, 0xAD,*CNT, 0x29,0x07, 0x8D,*CNT, 0x68, 0x60]
RST = SEQ + len(seq)
# player is outside a wall: restart that wall's sequence (and do what the original exit did)
rst = [0xA9,0x00, 0x8D,*CNT, 0xA9,0x7F, 0x95,0xA2, 0x60]
# warning phase: blink the loose brick; on the last tick move it back into place and let it fire
FIRE = RST + len(rst)        # restore the real position, then let the original code fire it
fire = [0xB5,0x5A, 0x29,0xFC, 0x95,0x5A, 0xB5,0x72, 0x38, 0xE9,0x70, 0x18, 0x75,0x8A, 0x95,0x8A, 0xA9,0x70, 0x95,0x72, 0x60]
assert FIRE + len(fire) <= TBL
blk = [0xD6,0xAA, 0xF0,0x1E,
       0xB5,0x8A, 0x10,0x08, 0xA9,0x00, 0x95,0x8A, 0xA9,0x80, 0x95,0x72,   # feet height: shift less so it stays on screen
       0xA9,FLUSH, 0x95,0xA2,                                               # flush brick face (new frame)
       0xB5,0xAA, 0x4A, 0xB0,0x06, 0xB5,0x5A, 0x49,JIG, 0x95,0x5A,          # rattle in place
       0x68, 0x68, 0x60, 0x4C,lo(FIRE),hi(FIRE)]
assert BLK + len(blk) <= 0xBFE8
# heights: 0 feet, 1 waist, 2 chest, 3 overhead (safe)
wallA = [3,0,2,3,1,3,2,0]
wallB = [2,3,0,1,3,2,3,1]
put(b6(SEQ), seq); put(b6(RST), rst); put(b6(FIRE), fire); put(b6(TBL), wallA+wallB); put(b6(BLK), blk)
# --- hooks in the fixed bank ---
put(b7(0xD296), [0x20,lo(SEQ),hi(SEQ),0xEA,0xEA,0xEA,0xEA], [0x20,0xEF,0xFD,0x4A,0x4A,0x29,0x03])
for a in (0xD26D, 0xD274, 0xD286):
    put(b7(a), [0x4C,lo(RST),hi(RST)], [0x4C,0x0B,0xD3])
put(b7(0xD2C1), [0xA9,0x70+D], [0xA9,0x70])                # spawn deeper...
put(b7(0xD2C5), [0xA9,(0x10-D)&0xFF], [0xA9,0x10])         # ...and lower, same spot on screen
put(b7(0xD314), [0x20,lo(BLK),hi(BLK),0xEA], [0xD6,0xAA,0xD0,0x17])
put(b7(0xD2AB), [0xEA,0xEA], [0xC6,0x15])                 # let the last column use all 4 heights
put(b7(0xD350), [W,W,W,W], [0x06,0x0C,0x18,0x20])         # same warning for every height
# --- new sprite frame: just the brick's front face (tiles from frame $21), set back into the wall ---
B3 = H + 3*0x4000
def b3(a): return B3 + a - 0x8000
MS, MT, MO = 0xBD10, 0xBD18, 0xBD20
assert rom[b3(0xBD08):b3(0xBD40)] == bytes(0x38)
assert rom[b3(0xAFBE+2*FLUSH):b3(0xAFBE+2*FLUSH)+2] == bytes(2)
face_tiles = [0x92,0x93,0x94,0xA2,0xA3,0xA4]
offs = []
for (x,y) in [(12,0xF4),(20,0xF4),(28,0xF4),(12,0xEC),(20,0xEC),(28,0xEC)]:
    offs += [(x+FX)&0xFF, (y+FY)&0xFF]
put(b3(MS), [6, 0x02, lo(MT),hi(MT), lo(MO),hi(MO), 0x00])
put(b3(MT), face_tiles); put(b3(MO), offs)
put(b3(0xAFBE+2*FLUSH), [lo(MS),hi(MS)])
# give the new frame the same hitbox entry as the half-out frame $21 (the original entry pointed at junk)
B4 = H + 4*0x4000
def b4(a): return B4 + a - 0x8000
put(b4(0xB3C9+2*FLUSH), [0x53,0xBC], [0x4B,0xBC])
open(dst,'wb').write(rom)
print('W=%#x crc %08X' % (W, zlib.crc32(bytes(rom[16:]))))
