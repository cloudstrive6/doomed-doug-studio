"""Frame-locked camera and location cues, shared with the foley pass."""

WATER={'fish','eel','shark','octopus','jelly'}

def spot(lines):
    def animals(row):
        return [a for a in row['subjects'] if a['kind'] in WATER]
    school=any(len(animals(l))>=5 for l in lines)
    coast=any(l['scene']['set']=='beach' for l in lines) and any(
        v['kind']=='bird' for l in lines for v in l['subjects'])
    joins=[]
    for i,l in enumerate(lines):
        place=l['scene']['set']
        airborne=place in ('sky','beach') and any(v['kind']=='fish' and v['motion'] in ('drop','fly') for v in l['subjects'])
        water=bool(animals(l)) and (school or not airborne) or (school and not l['subjects'])
        l['habitat']='lagoon' if water else 'shore' if place=='beach' or (coast and place in ('night','sky')) else place
        if not i: continue
        a=lines[i-1]
        same=a['habitat']==l['habitat']
        if same and a['scene']['set']==place and len(a['subjects'])==len(l['subjects']):continue
        cut=l['start']
        leave=max([a['words'][a['action']]['s']]+[v/60 for v in a['peak']])
        arrive=min([l['words'][l['action']]['s']]+[v/60 for v in l['peak']])
        span=min(.44,(cut-leave-.055)*.66,(cut-a['start'])*.35,(l['end']-cut)*.35,(arrive-leave-.12)*.45)
        mid=min(cut,arrive-span-.04)
        if span<.12 or mid-span<=leave+.04:
            continue
        # A geography change can be concealed. Within the same space stay with Doug.
        if not same: kind='pass'
        elif place==a['scene']['set']:kind='match'
        elif l['event']=='impact':kind='push'
        else:kind=('arc','rise','track','match','pass','bank','push')[len(joins)%7]
        joins.append(dict(mid=mid,cut=cut,span=span,kind=kind,dir=1 if (a['scene'].get('doug') or {}).get('x',.34)<.5 else -1,
                          **{'from':i-1,'to':i}))
    return joins

