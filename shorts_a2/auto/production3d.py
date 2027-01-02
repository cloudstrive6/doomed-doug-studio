"""Private native picture jobs. Only data crosses from a writer into the sandbox."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import native as N
import store as S

EVENTS={
    'duck':r'duck|hid(?:e|ing)|crouch',
    'impact':r'strik|bit(?:e|ing)|hit|attack|slam|shock|sting|pounc|snap|twitch|jump|crash',
    'hold':r'freez|frozen|stiff|motionless|immobile|paraly|stops?$',
    'move':r'swim|run|glid|escap|walk|chase|swing|turn|dive|fall|drop|reach|launch|splash|crawl|fly|flap',
}
def prefix():
    run=os.environ['GITHUB_RUN_ID']
    N.require(run.isdecimal(),'invalid job')
    return 'native/work/'+run+'/'

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def schedule(timeline,flat,wide):
    rows=timeline['lines']
    N.require(len(rows)==len(flat['lines']) and rows,'empty performance')
    result=[]
    sys.path.insert(0,str(ROOT/'shorts_wf'))
    import wfkit
    spec=wfkit.wf_fields(flat,max_hits=18 if wide else 3,cinema=False)
    distance=0
    for l,src,edit in zip(rows,flat['lines'],spec['lines']):
        N.require((l['id'],l['text'])==(src['id'],src['text']),'spoken line mismatch')
        cues=[dict(c) for c in l['words']]
        N.require(cues and [c['w'] for c in cues]==l['text'].split(),'unmatched spoken words')
        for j,c in enumerate(cues):
            if c['e']==c['s'] and j==0 and len(cues)>1:
                c['e']=cues[1]['s']
                c['s']=max(0,c['e']-.1)
            N.require(0<=c['s']<c['e']<=timeline['total']+.05,'invalid timing')
        sc=src['scene']
        subjects=[]
        labels=[str(v) for v in (sc.get('label'),sc.get('big'),(sc.get('card') or {}).get('value')) if v is not None and str(v)]
        for a in sc.get('actors') or []:
            if a.get('label'):
                labels.append(a['label'])
            for j in range(a.get('count',1)):
                subjects.append(dict(kind=a['kind'],color=a.get('color'),color2=a.get('color2'),layer=a.get('layer','front'),motion=a.get('motion','still'),size=a.get('size',1),
                                     **{'from':a['from'],'to':a.get('to')}))
        events=[(j,k) for j,c in enumerate(cues) for k,pat in EVENTS.items()
                if re.match(pat,re.sub('[^a-z]','',c['w'].lower()))]
        j,event=events[0] if events else (max(0,len(cues)//2),'observe')
        if 'cue' in sc or 'beat' in sc:
            tokens=[c['w'] for c in cues]
            N.require(tokens.count(sc.get('cue'))==1 and sc.get('beat') in (*EVENTS,'observe'),'invalid direction cue')
            j,event=tokens.index(sc['cue']),sc['beat']
        hold=event=='hold' or bool(re.search(r'no pulse|perfectly still|cannot move',l['text'],re.I))
        if hold:
            event='hold'
        for actor in subjects:
            if hold or (actor['motion']=='pounce' and event!='impact'):
                actor.update(motion='still',to=None)
        peak=[round(60*cues[min(len(cues)-1,v)]['s']) for v in edit['hits']]
        stride={'walk':.98,'run':1.96}.get((sc.get('doug') or {}).get('pose'),0) if event!='hold' else 0
        result.append(dict(l,words=cues,scene={'set':sc['set'],'doug':sc.get('doug'),'zoom':sc.get('zoom',1),'focus':sc.get('focus',[.5,.5])},
                           labels=list(dict.fromkeys(labels)),peak=peak,travel=distance,stride=stride,
                           subjects=subjects,action=j,event=event,hold=hold))
        distance+=stride
    starts={l['id']:l['start'] for l in result}
    turns=[starts[a['line']] for a in flat.get('advances',[])]
    intervals=[round(end-start,3) for start,end in zip(turns,turns[1:]+[timeline['total']])]
    import cinema
    joins=cinema.spot(result)
    return dict(lines=result,joins=joins,advance_intervals=intervals,width=1920 if wide else 1080,height=1080 if wide else 1920,story='directed',
                total=int(timeline['total']*60),proof='qc.json')

def check_overlay_claims(flat):
    """Do not turn a null result about capture success into an individual safety claim."""
    for row in flat['lines']:
        sc=row['scene']
        text=[sc.get('label'),sc.get('big'),(sc.get('card') or {}).get('value')]
        text.extend(a.get('label') for a in sc.get('actors') or [])
        if any(re.search(r'\bno\W+added\W+risk\b',str(t),re.I) for t in text):
            raise ValueError('Unsupported risk caption. Name the measured outcome and qualify the result.')

def prepare_voice(st,plan,flat,wide):
    check_overlay_claims(flat)
    import pipe as P
    key=prefix()
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        spec={'lines':[{'text':l['text'],'id':l['id']} for l in flat['lines']]}
        N.save(d/'plan.json',spec)
        if P.CINEMA:
            prior='native/work/53284931170/' if wide else 'native/work/53284940632/'
            source=S.get_json(st,prior+'meta.json')
            timeline=S.get_json(st,prior+'timeline.json')
            (d/'build').mkdir()
            path=d/'build/narration.wav'
            N.require(source['plan']==digest(plan) and source['timeline']==digest(timeline)
                      and source['commit']=='fdb5daa30c05d6e252dd60d57d0d5c523142c222'
                      and st.download(prior+'narration.wav',path) and S.sha256(path)==source['voice'],
                      'changed narration checkpoint')
            N.require(digest(schedule(timeline,flat,wide))==source['config'],'changed stage cues')
        else:
            sp.run([sys.executable,ROOT/'shorts_wf/wf.py',d,'voice'],cwd=ROOT,check=True)
            timeline=N.read(d/'build/timeline.json')
        config=schedule(timeline,flat,wide)
        narration=d/'build/narration.wav'
        meta=dict(plan=digest(plan),config=digest(config),voice=S.sha256(narration),timeline=digest(timeline),
                  commit=os.environ['GITHUB_SHA'],runtime=N.SHA,performance=hashlib.sha256(N.stage_script(dict(story='directed'))).hexdigest())
        st.upload(narration,key+'narration.wav')
        for name,data in [('timeline',timeline),('config',config),('meta',meta)]:
            S.put_json(st,key+name+'.json',data)
    P.out_var(picture='yes')
    return 0

def load(st,name):
    return S.get_json(st,prefix()+name+'.json')

def check(st):
    meta=load(st,'meta')
    N.require(meta['commit']==os.environ['GITHUB_SHA'] and meta['runtime']==N.SHA
              and meta['performance']==hashlib.sha256(N.stage_script(dict(story='directed'))).hexdigest(),'changed production version')
    return meta

def worker(step,i,n):
    d=Path(os.environ['RUNNER_TEMP'])/'native'
    d.mkdir(exist_ok=True)
    part=d/f'part{i}.mp4'
    if step=='prepare':
        st=S.open_store()
        meta=check(st)
        cfg=load(st,'config')
        N.require(meta['config']==digest(cfg),'performance changed')
        N.save(d/'config.json',cfg)
        N.provision(st,d)
    elif step=='draw':
        cfg=N.read(d/'config.json')
        a,b=[j*cfg['total']//n for j in (i,i+1)]
        qc=N.render(d/'stage',cfg,d/'native.zip',part,a,b)
        N.save(d/'proof.json',dict(start=a,end=b,config=digest(cfg),sha256=S.sha256(part),qc=qc))
    elif step=='store':
        st=S.open_store()
        proof=N.read(d/'proof.json')
        N.require(proof['config']==check(st)['config'] and proof['sha256']==S.sha256(part),'wrong segment')
        st.upload(part,prefix()+part.name)
        S.put_json(st,prefix()+part.name+'.json',proof)
    else:
        raise ValueError('unknown worker operation')

def collect(st,d,plan,wide):
    meta=check(st)
    cfg=load(st,'config')
    timeline=load(st,'timeline')
    N.require((meta['plan'],meta['timeline'],meta['config'])==(digest(plan),digest(timeline),digest(cfg)),'input changed')
    n=16 if wide else 2
    b=d/'wf/build'
    b.mkdir(parents=True,exist_ok=True)
    N.save(b/'timeline.json',timeline)
    N.save(b/'config.json',cfg)
    f=b/'narration.wav'
    N.require(st.download(prefix()+f.name,f) and S.sha256(f)==meta['voice'],'voice mismatch')
    seen=set()
    peaks=set()
    visible=set()
    story_text=set()
    for i in range(n):
        part=b/f'part{i}.mp4'
        q=load(st,part.name)
        a,end=[j*cfg['total']//n for j in (i,i+1)]
        N.require(q['config']==meta['config'] and (q['start'],q['end'])==(a,end) and
                  q['qc']['frames']==end-a and q['qc']['fps']==60 and q['qc']['stopped']==0 and
                  st.download(prefix()+part.name,part) and S.sha256(part)==q['sha256'],'invalid segment')
        qc=q['qc']
        N.require(qc['screenChecks']==end-a and not qc['collisions'] and qc['hero']==end-a,'framing failure')
        seen.update(qc['rows'])
        peaks.update(qc['peaks'])
        story_text.update(qc.get('storyText',[]))
        visible.update(qc['shown'])
    N.require(seen==set(range(len(cfg['lines']))) and peaks=={h for l in cfg['lines'] for h in l['peak']},'missed hit or line')
    N.require(visible=={v for l in cfg['lines'] for v in l['labels']},'missing overlay')
    N.save(b/'visible.json',sorted(visible | story_text))
    listing=b/'list.txt'
    listing.write_text(''.join(f'file part{i}.mp4\n' for i in range(n)))
    sp.run(['ffmpeg','-v','error','-f','concat','-i',listing,'-vf','settb=1/60000,setpts=N*1000','-r','60',
            '-c:v','libx264','-preset','fast','-crf','16',b/'video_noaudio.mp4'],check=True)
    N.audit(b/'video_noaudio.mp4',cfg)

def finish(w,spec):
    import wf
    b=w/'build'
    cfg=N.read(b/'config.json')
    tl=N.read(b/'timeline.json')
    N.require(not wf.first_aid_check(spec) and any(l.get('hits') for l in spec['lines']),'editorial check failed')
    N.require(not any(re.search(r'\b(send this to|share this|tag a|comment if|follow for)\b',l['text'],re.I)
                      for l in spec['lines']),'share bait')
    import foley
    sound=foley.make(b,cfg)
    music=N.read(b/'score.json')
    N.require(music['bed_sha256']==S.sha256(b/'bed.wav') and len(music['cues'])==len(cfg['lines']),'missing score cues')
    wf._sound(b,tl,dict(spec,cinema_foley=True),b/'video_noaudio.mp4')
    proof=N.audit(b/'final.mp4',cfg)
    proof.update(commit=os.environ['GITHUB_SHA'],direction='native',shots=len(cfg['lines']),
                 planned_turn_seconds=cfg.get('advance_intervals',[]),
                 action_frames=[round(l['words'][l['action']]['s']*60) for l in cfg['lines']],
                 estimated_lines=sum(l.get('align')!='whisper' for l in tl['lines']))
    proof.update(stock_hit_similarity=foley.check_stock_hit(b/"master.wav"),stock_hits=0,music=music,foley=sound,transitions=cfg['joins'],
                 habitats=sorted(set(l['habitat'] for l in cfg['lines'])),
                 mixed_music=S.sha256(b/'music_ducked.wav'),master_audio=S.sha256(b/'master.wav'))
    N.save(b/'native.json',proof)
    N.require((b/'visible.json').is_file(),'missing screen check')

if __name__=='__main__':
    worker(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))

