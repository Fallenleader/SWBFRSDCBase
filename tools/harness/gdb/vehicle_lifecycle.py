# gdb script (drive.py --gdb): the ground-vehicle AI pilot's lifecycle at its decision points.
#   0894F4F4(node 0x420, state)  - the pilot node's state change (1 drive to a post, 2 out at once, 3 abandon: out after 1 s)
#   0894483C(move node 0x480, target) - the move's target set: initial distance +116, smoothed approach speed +120, radius +112
#   089D1F3C(vehicle)            - everyone out
# Writes /tmp/vehicle_lifecycle.log: one line per event, the patches-frame clock first.
import gdb, struct
B = 0x7fffdc000000
inf = gdb.selected_inferior()
out = open('/tmp/vehicle_lifecycle.log', 'w')
def u32(a):
    try: return struct.unpack('<I', bytes(inf.read_memory(B + a, 4)))[0]
    except Exception: return 0
def u16(a):
    try: return struct.unpack('<H', bytes(inf.read_memory(B + a, 2)))[0]
    except Exception: return 0
def f32(a):
    try: return struct.unpack('<f', bytes(inf.read_memory(B + a, 4)))[0]
    except Exception: return 0.0
def arg(r): return int(gdb.parse_and_eval(r)) & 0xffffffff
def vid(o):
    i = o + u32(u32(o) - 16) if u32(o) else 0
    return u32(i + 4), u16(i + 8), i
clk = [0]
class Clock(gdb.Breakpoint):
    def stop(s): clk[0] += 1; return False
def node_info(n):
    return 'id %04x st %d fl %x' % (u16(n + 10), u32(n + 28), u32(n + 8))
class State(gdb.Breakpoint):
    def stop(s):
        n = arg('$rdi'); st = arg('$rsi'); pil = u32(n + 24); veh = u32(pil + 48)
        i, cls, ib = vid(veh); ch = u32(n + 16)
        c = ''
        if 0x08800000 <= ch < 0x0c000000:
            c = ' child[%s tgt %.1f %.1f %.1f d %.2f s %.3f r %.1f]' % (node_info(ch), f32(ch + 48), f32(ch + 52), f32(ch + 56), f32(ch + 116), f32(ch + 120), f32(ch + 112))
        if st == 1:   # the posts the draw looks at (fixed objects on Boz Pity: 100005..100009 and the AT-AT's 200007)
            out.write('%d posts %s\n' % (clk[0], ' '.join('%d:o%d e%d/%d f%x' % (u32(a + 60), u32(a + 12), u32(a + 5) & 0xff, u32(a + 64) & 0xff, u32(a + 192)) for a in (0x0AE854B0, 0x0AE85B40, 0x0AE86250, 0x0AE86970, 0x0AE87090, 0x0AFAB8E0))))
        out.write('%d state veh %x cls %x node[%s] -> %d v232 %x v228 %x v252 %d team %d%s\n' % (clk[0], i, cls, node_info(n), st, u32(veh + 232), u32(veh + 228), u32(veh + 252), u32(veh + 12), c))
        out.flush(); return False
class Target(gdb.Breakpoint):
    def stop(s):
        n = arg('$rdi'); t = arg('$rsi')
        out.write('%d target move[%s] owner %x to %.1f %.1f %.1f\n' % (clk[0], node_info(n), u32(n + 24), f32(t), f32(t + 4), f32(t + 8)))
        fin = TargetDone(gdb.newest_frame(), internal=True); fin.n = n
        return False
class TargetDone(gdb.FinishBreakpoint):
    def stop(s):
        n = s.n
        out.write('%d target-set move[%s] ret %d d %.2f s %.3f r %.1f\n' % (clk[0], node_info(n), int(s.return_value) & 0xffffffff if s.return_value is not None else -1, f32(n + 116), f32(n + 120), f32(n + 112)))
        out.flush(); return False
    def out_of_scope(s): pass
class Exit(gdb.Breakpoint):
    def stop(s):
        veh = arg('$rdi'); i, cls, ib = vid(veh)
        out.write('%d exit veh %x cls %x v252 %d v228 %x v232 %x\n' % (clk[0], i, cls, u32(veh + 252), u32(veh + 228), u32(veh + 232)))
        out.flush(); return False
Clock('rs_patches_frame'); State('func_0894F4F4'); Target('func_0894483C'); Exit('func_089D1F3C')
gdb.execute('set pagination off'); gdb.execute('run')
