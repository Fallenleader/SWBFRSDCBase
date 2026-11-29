# gdb script (drive.py --gdb): every call of the damage applier 089E1FDC (a0 victim, a1 the damage record: +0 amount, +4 the attacker's
# id, 999 none; +8.. the rest, raw).  Writes /tmp/damage_log.log: clock, victim id / class, the record's words (+0 as float too).
import gdb, struct
B = 0x7fffdc000000
inf = gdb.selected_inferior()
out = open('/tmp/damage_log.log', 'w')
def u32(a):
    try: return struct.unpack('<I', bytes(inf.read_memory(B + a, 4)))[0]
    except Exception: return 0
def u16(a):
    try: return struct.unpack('<H', bytes(inf.read_memory(B + a, 2)))[0]
    except Exception: return 0
def f32(a):
    try: return struct.unpack('<f', bytes(inf.read_memory(B + a, 4)))[0]
    except Exception: return 0.0
def vid(o):
    i = o + u32(u32(o) - 16) if u32(o) else 0
    return u32(i + 4), u16(i + 8)
clk = [0]
class Clock(gdb.Breakpoint):
    def stop(s): clk[0] += 1; return False
class Dmg(gdb.Breakpoint):
    def stop(s):
        a0 = int(gdb.parse_and_eval('$rdi')) & 0xffffffff; a1 = int(gdb.parse_and_eval('$rsi')) & 0xffffffff
        i, c = vid(a0)
        out.write('%d dmg victim %x cls %x amt %.2f by %d w %s\n' % (clk[0], i, c, f32(a1), u32(a1 + 4), ' '.join('%08x' % u32(a1 + 4 * k) for k in range(2, 8))))
        out.flush(); return False
Clock('rs_patches_frame'); Dmg('func_089E1FDC')
gdb.execute('set pagination off'); gdb.execute('run')
