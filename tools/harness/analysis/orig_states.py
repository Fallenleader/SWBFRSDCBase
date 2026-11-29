#!/usr/bin/env python3
"""Original runs (drive.py out dirs with game.log RS_AI_BOTS=1 RS_AI_BOTS_ALL=1 and state.log): per team after 120 s, on foot in a squad / on foot / bound for a vehicle / aboard.  HEURISTIC: aboard = within 25 m of its veh0 object (state.log bisected at pfr = f + 1265, an approximate alignment); dead units vanish from [BOT].  Usage: orig_states.py DIR [DIR ...]"""
import re,collections,bisect,sys
for d in sys.argv[1:]:
    V=collections.defaultdict(list); pfr=0
    for l in open(d+'/state.log'):
        if l.startswith('pfr'): pfr=int(l.split()[1])
        elif l.startswith('obj'):
            a=l.split(); V[a[1]].append((pfr,float(a[3]),float(a[5])))
    R=re.compile(r'\[BOT\] f(\d+) goal (\S+) id (\w+) team (\d) pos (\S+) \S+ (\S+) moved (\S+).* alive (\d) .*squad (\w+) .* fl (\w+) veh0 (\w+)')
    C=collections.Counter()
    for l in open(d+'/game.log'):
        m=R.search(l)
        if not m or m.group(3)=='30d63' or m.group(8)!='1': continue
        f=int(m.group(1)); v=m.group(11); t=m.group(4)
        if f<7200: continue
        if v=='3e7': C[(t,'squad' if m.group(9)!='00000000' else 'foot')]+=1; continue
        L=V[v]; i=min(bisect.bisect_left(L,(f+1265,-1e9,0)),len(L)-1); p,x,z=L[i]
        dd=((x-float(m.group(5)))**2+(z-float(m.group(6)))**2)**.5
        C[(t,'aboard' if dd<25 else 'bound')]+=1
    for t in '23':
        n=sum(c for k,c in C.items() if k[0]==t); print(d,t,{k[1]:'%d%%'%(100*c/n) for k,c in sorted(C.items()) if k[0]==t})
