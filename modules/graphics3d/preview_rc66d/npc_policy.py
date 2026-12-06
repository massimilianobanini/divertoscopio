"""Private opt-in NPC policy. Only actor's PEE observation and Master-specified goals.
No authoritative mutation, hidden positions, automatic attack, or reaction consumption.
Square, single-cell walking actors only. Master schedules each tick and validates proposal.
"""
from collections import deque
from dataclasses import dataclass

@dataclass
class Memory:
    last_seen: tuple|None=None
    patrol_index: int=0
    search_ticks: int=0

def neighbors(p):
    return [(p[0]+x,p[1]+y,p[2]) for x,y in [(1,0),(0,1),(-1,0),(0,-1)]]

def propose(view, target_label, memory, patrol=(), search_limit=3):
    if view['grid']['kind']!='square':raise ValueError('solo griglia quadrata')
    own=[a for a in view['actors'] if a['visibility']=='owned'];assert len(own)==1
    actor=own[0];start=tuple(actor['at']);assert actor['footprint']==[[0,0]]
    known={tuple(c['at']):c for c in view['cells'] if c['surface'] and c['z']==actor['z'] and c['at'][2]==start[2]}
    targets=[a for a in view['actors'] if a['label']==target_label and a['visibility']!='owned']
    if len(targets)>1:raise ValueError('bersaglio ambiguo: Master deve disambiguare')
    if target_label is None:memory.last_seen=None;memory.search_ticks=0
    visible=targets[0] if targets and targets[0]['visibility']!='memory' else None
    if visible:
        memory.last_seen=tuple(visible['at']);memory.search_ticks=0
    occupied={ (a['at'][0]+x,a['at'][1]+y,a['at'][2]) for a in view['actors'] if a['visibility'] not in ('memory','owned') for x,y in a['footprint']}
    blocked={frozenset((tuple(w['a']),tuple(x+y for x,y in zip(w['a'],w['direction'])))) for w in view['walls'] if not w['open'] and w['low']<=actor['z']<w['high']}
    # Conservative known volumes: raw player view does not specify movement blocking.
    occupied|={tuple(c) for v in view['volumes'] if v['low']<=actor['z']<v['high'] for c in v['cells']}
    # Plan using only NPC knowledge; unknown obstacles may reject a step at execution.
    prev={start:None};queue=deque([start]);dist={start:0}
    while queue:
        p=queue.popleft()
        for q in neighbors(p):
            if q in prev or q not in known or q in occupied or frozenset((p,q)) in blocked:continue
            prev[q]=p;dist[q]=dist[p]+1;queue.append(q)
    def move(goal,mode):
        if goal not in prev or goal==start:return {'action':'wait','mode':mode}
        p=goal
        while prev[p]!=start:p=prev[p]
        return {'action':'move','mode':mode,'step':{'to':list(p),'height_m':known[p]['z']/1000}}
    if visible:
        target=tuple(visible['at']);goals=[p for p in neighbors(target) if p in prev and frozenset((p,target)) not in blocked]
        if start in goals:return {'action':'attack_proposal','mode':'engage','target_label':target_label}
        if goals:return move(min(goals,key=lambda p:(dist[p],p)),'pursuit')
        return {'action':'wait','mode':'blocked_pursuit'}
    if memory.last_seen is not None:
        t=memory.last_seen
        if start!=t and t in prev:return move(t,'last_seen')
        memory.search_ticks+=1
        if memory.search_ticks<=search_limit:return {'action':'search_proposal','mode':'search','at':list(start)}
        memory.last_seen=None;memory.search_ticks=0
    if patrol:
        goal=tuple(patrol[memory.patrol_index%len(patrol)])
        if start==goal:memory.patrol_index=(memory.patrol_index+1)%len(patrol);goal=tuple(patrol[memory.patrol_index])
        return move(goal,'patrol')
    return {'action':'wait','mode':'idle'}
