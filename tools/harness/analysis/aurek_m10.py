#!/usr/bin/env python3
"""M10 summary of Aurek runs (AK_DEBUG_BOTS=1 AK_DEBUG_COMMANDER=1 [AK_DEBUG_PILOT=1 AK_DEBUG_BOTVEH=1] logs).

Per log: the match time reached, tickets lost per side (from the last 'commander N plan' line; starts 100 / 125 on Boz Pity),
the Alliance's (Aurek team 0) state shares after 120 s - aboard (veh >= 0), bound (want_veh >= 0), in a squad on foot, on foot -
the drivers' trip ends (there / stalled) and the time aboard of each driver trip that ended in getting out.
Usage: aurek_m10.py run1.log [run2.log ...] [--start=100,125] [--window=120,170] (the original's [BOT] baselines c2/r1/h1/g0/o2 run 134-168 s)"""
import re, sys, collections
R = re.compile(r'\[bots\] t (\S+) bot (\d+) team (\d) alive (\d) pos \S+ \S+ \S+ squad (-?\d+) goal -?\d+ veh (-?\d+) wantveh \d/(-?\d+)')
P = re.compile(r'commander \d plan at (\S+) s \(tickets (\d+) / (\d+)\)')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
start = (100, 125); win = (120.0, 1e9)
for a in sys.argv[1:]:
    if a.startswith('--start'): start = tuple(int(x) for x in a.split('=')[1].split(','))
    if a.startswith('--window'): win = tuple(float(x) for x in a.split('=')[1].split(','))
for f in args:
    C = collections.Counter(); last = None; tmax = 0; ends = collections.Counter(); board = {}; trips = []
    for l in open(f, errors='ignore'):
        m = R.search(l)
        if m:
            t = float(m.group(1)); tmax = max(tmax, t); b = m.group(2); veh = int(m.group(6))
            if m.group(3) == '0' and m.group(4) == '1':
                if veh >= 0 and b not in board: board[b] = t
                if veh < 0 and b in board: trips.append(t - board.pop(b))
                if win[0] <= t < win[1]:
                    k = 'aboard' if veh >= 0 else 'bound' if int(m.group(7)) >= 0 else 'squad' if int(m.group(5)) >= 0 else 'foot'
                    C[k] += 1
            elif m.group(3) == '0': board.pop(b, None)
            continue
        m = P.search(l)
        if m: last = m.groups()
        if 'move ends there' in l: ends['there'] += 1
        elif 'move ends stalled' in l: ends['stalled'] += 1
    n = sum(C.values()) or 1
    lost = (start[0] - int(last[1]), start[1] - int(last[2])) if last else ('?', '?')
    trips.sort()
    print('%s: to %.0f s; tickets lost A %s E %s; Alliance in the window: %s; trips %s; time aboard (Alliance, s) %s' % (
        f, tmax, lost[0], lost[1], ' '.join('%s %.0f%%' % (k, 100 * C[k] / n) for k in ('aboard', 'bound', 'squad', 'foot')),
        dict(ends), [round(x) for x in trips]))
