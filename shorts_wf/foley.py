"""Original procedural Foley. 24 kHz spot effects mixed below the dry performance."""
import hashlib
import json
import re
import numpy as np
import soundfile as sf
from scipy.signal import butter,sosfilt

RATE=24000

def check_stock_hit(master):
    """Reject the old three-part bass hit anywhere in the master, including between cues."""
    from scipy.signal import correlate, resample_poly
    t=np.arange(2400)/12000
    ref=sum(a*np.sin(2*np.pi*f*t)*np.exp(-r*t) for a,f,r in ((.55,90,5),(.45,180,7),(.35,360,12)))
    ref*=np.minimum(1,t/.003)
    peak=0.
    with sf.SoundFile(master) as src:
        if src.samplerate != 48000:
            raise ValueError('expected 48 kHz master')
        for block in src.blocks(blocksize=480000, overlap=12000,always_2d=True):
            audio=resample_poly(block.mean(axis=1),1,4)
            if len(audio)<len(ref):continue
            q=np.r_[0.,np.cumsum(audio**2)]
            energy=np.maximum(0,q[len(ref):]-q[:-len(ref)])
            score=correlate(audio,ref,'valid',method='fft')/np.sqrt(energy*np.dot(ref,ref)+1e-6)
            peak=max(peak,float(np.max(score)))
    if peak>.79:
        raise ValueError(f'legacy impact detected in master ({peak:.3f})')
    return round(peak,4)

def make(folder,cfg):
    seed=int(hashlib.sha256(json.dumps(cfg['lines'],sort_keys=True).encode()).hexdigest()[:12],16)
    rng=np.random.default_rng(seed)
    bus=np.zeros(round(cfg['total']/60*RATE)+RATE,dtype='f')
    events=[]
    def time(d):
        return np.arange(max(1,round(d*RATE)),dtype='f')/RATE
    def noise(t,lo,hi):
        filt=butter(2,[lo,hi],fs=RATE,btype='bandpass',output='sos')
        x=sosfilt(filt,rng.standard_normal(len(t)))
        return x/(x.std()+1e-7)
    def put(start,x,db):
        a=int(start*RATE)
        if a<0:x=x[-a:];a=0
        b=min(a+len(x),len(bus))
        if b>a:bus[a:b]+=x[:b-a]*10**(db/20)
    def swish(at,d,low,high,db):
        t=time(d);u=t/d
        put(at-.62*d,(noise(t,low,high)*np.sin(np.pi*u)**2+
            .42*noise(t,high,high*1.65)*np.sin(np.pi*u)**5),db)
    def flecks(at,n,db):
        for j in range(n):
            # Soft turbulent water, no rising oscillator or sharp pop.
            swish(at+rng.uniform(-.045,.22),.24,310,780,db-7-rng.uniform(0,5))
    def stamp(at,kind):
        events.append([round(at,3),kind])
    rows=cfg['lines']
    for i,l in enumerate(rows):
        h=l['habitat'];start=l['start'];end=rows[i+1]['start'] if i+1<len(rows) else cfg['total']/60
        at=l['words'][l['action']]['s']
        t=time(end-start+.36);u=start+t-.18
        env=np.minimum(1,t/.36)*np.minimum(1,(t[-1]-t)/.36)
        water=h=='lagoon';coast=h=='shore'
        if water:
            room=noise(t,70,340)*(.7+.24*np.sin(2.1*u))+.14*noise(t,770,2700)
            if i%3==0:flecks(start+.24,4,-37)
        elif coast:
            swell=(.5+.5*np.sin(1.23*u+.62*np.sin(.45*u)))**2
            room=noise(t,90,560)*.73+(.14+.6*swell)*noise(t,770,4200)
        else:
            room=noise(t,110,860)*(.34+.12*np.sin(1.2*u))
        put(start-.18,room*env,-43)
        if i==0 or rows[i-1]['habitat']!=h:stamp(start,'ambience-'+h)
        words=l['text'].lower()
        if water:
            if l['hold']:
                swish(at-.15,.48,94,380,-35);stamp(at,'current-settle')
            elif l['event'] in ('impact','move') or re.search(r'\b(dart|turn|miss|rush|lunge|chase|sprint|swerv|scatter)',words):
                swish(at,.46,67,470,-29)
                for j in range(min(6,len(l['subjects']))):
                    swish(at+.035*j,.12+.018*j,270,1050,-43)
                flecks(at,5,-34);stamp(at,'school-rush')
            elif i%4==2:
                flecks(at,3,-35);stamp(at,'bubbles')
        elif any(a['kind']=='bird' for a in l['subjects']):
            if 'has to land to sleep' in words:
                land=next(w['s'] for w in l['words'] if w['w'].lower()=='land')
                swish(land-.36,.62,270,980,-40);stamp(land-.36,'feather-settle')
            elif not l['hold']:
                for j in range(2 if l['event']=='move' else 1):
                    swish(at+.39*j,.29,130,650,-32)
                    for feather in range(4):swish(at+.39*j+feather*.021,.11,1200,3850,-44)
                stamp(at,'wing-pass')
            if l['stride']:
                for n in range(1,5):
                    foot=start+(end-start)*n/5
                    t=time(.115)
                    put(foot,noise(t,520,2100)*np.sin(np.pi*t/.115)**2,-41)
                    stamp(foot,'sand-step' if coast else 'footstep')
        elif any(a['motion']=='drop' for a in l['subjects']) and coast:
            swish(at,.26,270,2500,-29);flecks(at,9,-31);stamp(at,'splash')
        elif l['event'] in ('duck','impact','move'):
            swish(at,.24,165,1250,-34);stamp(at,'movement')
    for mark in cfg['joins']:
        if mark['kind'] in ('pass','bank','rise'):
            swish(mark['mid'],mark['span']*1.8,95,550 if rows[mark['to']]['habitat']=='lagoon' else 1540,-36)
            stamp(mark['mid'],mark['kind'])
    assert events and np.isfinite(bus).all() and np.max(np.abs(bus))>.001
    sf.write(folder/'foley.wav',bus,RATE,subtype='FLOAT')
    return dict(events=sorted(events),seed=seed,sha256=hashlib.sha256((folder/'foley.wav').read_bytes()).hexdigest())

