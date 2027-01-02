"""Native Tideframe. No legacy picture builder or automatic style substitution."""
from pathlib import Path
import hashlib, json, os, shutil, subprocess as sp, sys, zipfile
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import store as S

SHA = '3663666afe408d363d4b0cf0a08bbc3be9487b2869b63d3c8c2aac3b75bb0983'
FILES = ['scripts/run.mjs','scripts/stage.mjs','scripts/study.mjs','.runtime/three.core.js',
         '.runtime/three.module.js','.runtime/LICENSE','LICENSE','ASSETS.md']
SHOWS = {
    '9d612a3a82c2484870f7de8fe1a9031b56b466f068e29be68b001ff90573b902': 'flight',
    '5c1df500039300f268e712c2d339c198fae7ff3c3fffb514afbde1138ec49128': 'eel',
}
def require(ok, why):
    if not ok:
        raise ValueError(why)

def read(path):
    return json.loads(path.read_bytes())

def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=True), encoding='utf8')

def provision(st, dest):
    dest=Path(dest)/'native.zip'
    require(st.download('kit/tideframe/'+SHA+'.zip', dest) and S.sha256(dest)==SHA, 'private runtime unavailable')
    return str(dest.resolve())

def direct(tl, wide):
    lines=tl['lines']
    key=hashlib.sha256(json.dumps([(l['id'],l['text']) for l in lines],sort_keys=True).encode()).hexdigest()
    require(key in SHOWS and (SHOWS[key]=='eel')==wide, 'Native Tideframe performance required for this script')
    for l in lines:
        for j,w in enumerate(l['words']):
            if w['e']==w['s'] and j==0 and len(l['words'])>1:
                nxt=l['words'][1]
                w['s']=max(0,min(w['s'],nxt['s']-.1))
                w['e']=nxt['s']
        require(l['words'] and all(0<=w['s']<w['e']<=tl['total']+.05 for w in l['words']), 'missing spoken cues')
        l['hold']=wide and l['id'] in ('c4_10','c4_15','c5_07','c5_14','c5_17','c6_03','c6_10')
    return dict(width=1920 if wide else 1080,height=1080 if wide else 1920,story=SHOWS[key],
                lines=lines,total=int(tl['total']*60),proof='qc.json')

def performance(cfg):
    return HERE/('directed.mjs' if cfg['story']=='directed' else 'performance.mjs')

def stage_script(cfg):
    script=performance(cfg).read_text(encoding="utf8")
    if cfg["story"]=="directed":
        actors="\n".join((HERE/name).read_text(encoding="utf8") for name in ("bird_story.js","fish_story.js"))
        call="""if(birdTexts.length && l.subjects[0]?.kind==='bird')birdBeat(i,l,t,subjects.get(identity(l.subjects[0],0)))
  if(fishTexts.length)fishBeat(i,l,t)
  window.qc.storyText=birdTexts.concat(fishTexts)"""
        script=script.replace("// INJECT_STORY_ACTORS",actors).replace("// RUN_STORY_ACTORS",call)
    return script.encode("utf8")

def render(path, cfg, archive, output, start=0, end=None):
    require(S.sha256(archive)==SHA,'runtime mismatch')
    path.mkdir(exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        require(z.namelist()==FILES,'invalid library')
        for f in FILES:
            dst=path/f
            dst.parent.mkdir(exist_ok=True)
            dst.write_bytes(z.read(f))
    (path/'scripts/episode.mjs').write_bytes(stage_script(cfg))
    count=(end or cfg['total'])-start
    save(path/'job.json',dict(cfg,start=start,frames=count))
    env={k:v for k,v in os.environ.items() if k.upper() in ('SYSTEMROOT','TEMP','TMP','WINDIR','PATH','PROGRAMFILES','PROGRAMFILES(X86)','LANG','HOME','DISPLAY','XAUTHORITY','LIBGL_ALWAYS_SOFTWARE','XDG_RUNTIME_DIR')}
    if sys.platform=='win32':
        env['LOCALAPPDATA']=os.environ['LOCALAPPDATA']
        env['USERPROFILE']=os.environ['USERPROFILE']
        env['COMSPEC']=os.environ['COMSPEC']
        env['SYSTEMDRIVE']=os.environ['SYSTEMDRIVE']
    if sys.platform=='linux':
        env['LIBGL_ALWAYS_SOFTWARE']='1'
    with sp.Popen(['node','scripts/run.mjs'],cwd=path,env=env,stdout=sp.PIPE) as node:
        r=sp.run(['ffmpeg','-loglevel','error','-f','image2pipe','-framerate','60','-c:v','mjpeg','-i','pipe:0',
                  '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709','-pix_fmt','yuv420p',
                  '-c:v','libx264','-preset','veryfast','-crf','17','-video_track_timescale','60000',output],stdin=node.stdout)
        node.stdout.close()
        code=node.wait()
        require(code==r.returncode==0,'native picture failed')
    qc=read(path/'qc.json')
    require(qc['fps']==60 and qc['frames']==count and not qc['stopped'],'stage failed')
    return qc

def audit(final,cfg):
    stream=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',final]))['streams'][0]
    require((stream['width'],stream['height'],stream['avg_frame_rate'],int(stream['nb_frames']))==
            (cfg['width'],cfg['height'],'60/1',cfg['total']),'wrong master')
    stamps=sorted(float(t) for t in sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
            'packet=pts_time','-of','csv=p=0',final]).splitlines())
    require(len(stamps)==cfg['total'] and all(abs(t-i/60)<.000002 for i,t in enumerate(stamps)),'bad cadence')
    return dict(engine='Tideframe',version='Native60',runtime=SHA,performance=S.sha256(performance(cfg)),
                frames=cfg['total'],fps=60,width=cfg['width'],height=cfg['height'],lines=len(cfg['lines']),
                cues=sum(len(l['words']) for l in cfg['lines']),sha256=S.sha256(final))

def replay(d, step, lane, index, count):
    import pipe as P
    wide=lane=='episode'
    P.WORK='ep/work/' if wide else 'work/'
    num=5 if wide else 35
    prefix='verification/tideframe/'+os.environ['GITHUB_RUN_ID']+'/'+lane+'/'
    d.mkdir(exist_ok=True)
    part=d/f'part{index}.mp4'
    cfgfile=d/'config.json'
    final=d/'final.mp4'
    if step in ('prepare','fetch'):
        st=S.open_store()
        state=S.get_json(st,f'{P.WORK}{num:04d}/state.json')
        def get(k):
            return S.get_json(st,P.wk(state,k+'.json'))
        tech,approval,plan,fc=get('technical'),get('approval'),get('plan'),get('factcheck')
        require(approval['result'] in ('PASS','OVERRIDE') and approval['sha256']==tech['sha256'],'source approval')
        require(fc['verdict']=='PASS' and not fc['fixes'] and fc['plan_sha256']==P.sha_obj(plan),'fact gate')
        tl=get('timeline')
        cfg=direct(tl,wide)
        save(cfgfile,cfg)
        if step=='prepare':
            provision(st,d)
        else:
            require(st.download(P.wk(state,'final.mp4'),d/'original.mp4') and S.sha256(d/'original.mp4')==tech['sha256'],'sound source')
            P.kit_get(st,d/'kit')
            for j in range(count):
                p=d/f'part{j}.mp4'
                q=S.get_json(st,prefix+p.name+'.json')
                require(q['start']==j*cfg['total']//count and q['end']==(j+1)*cfg['total']//count and
                        q['input']==S.sha256(cfgfile) and q['commit']==os.environ['GITHUB_SHA'] and
                        st.download(prefix+p.name,p) and S.sha256(p)==q['sha256'],'segment mismatch')
    elif step=='probe':
        cfg=read(cfgfile)
        qc=render(d/'stage',cfg,d/'native.zip',part,0,12)
        sp.run(['ffmpeg','-v','error','-xerror','-i',part,'-f','null','-'],check=True)
        print('Tideframe native graphics check',qc)
    elif step=='draw':
        cfg=read(cfgfile)
        a,b=[i*cfg['total']//count for i in (index,index+1)]
        qc=render(d/'stage',cfg,d/'native.zip',part,a,b)
        save(d/'proof.json',dict(start=a,end=b,input=S.sha256(cfgfile),commit=os.environ['GITHUB_SHA'],sha256=S.sha256(part),qc=qc))
    elif step=='store':
        st=S.open_store()
        st.upload(part,prefix+part.name)
        S.put_json(st,prefix+part.name+'.json',read(d/'proof.json'))
    elif step=='finish':
        cfg=read(cfgfile)
        listing=d/'list.txt'
        listing.write_text(''.join(f'file part{i}.mp4\n' for i in range(count)))
        sp.run(['ffmpeg','-v','error','-f','concat','-i',listing,'-i',d/'original.mp4','-map','0:v:0','-map','1:a:0',
                '-vf','settb=1/60000,setpts=N*1000','-r','60','-c:v','libx264','-preset','fast','-crf','16','-c:a','copy','-movflags','+faststart',final],check=True)
        proof=audit(final,cfg)
        def audio(p):
            return sp.check_output(['ffmpeg','-v','error','-i',p,'-map','0:a:0','-c','copy','-f','hash','-'])
        require(audio(final)==audio(d/'original.mp4'),'sound changed')
        print(proof,flush=True)
        for name,args in [('visual_qc',[]),('virality_gates',['--format','long' if wide else 'short','--json'])]:
            r=sp.run([sys.executable,'-I',d/'kit/tools'/(name+'.py'),*args,final],capture_output=True,text=True)
            summary=r.stdout if name=='visual_qc' else r.stderr
            require(r.returncode==0 and 'PASS' in (summary.strip().splitlines() or [''])[-1],name+' failed')
            print(name,'PASS')
        save(d/'receipt.json',proof)
    elif step=='archive':
        st=S.open_store()
        proof=read(d/'receipt.json')
        require(proof['sha256']==S.sha256(final),'archive mismatch')
        st.upload(final,prefix+'final.mp4')
        require(st.download(prefix+'final.mp4',d/'verify.mp4') and S.sha256(d/'verify.mp4')==proof['sha256'],'readback')
        S.put_json(st,prefix+'receipt.json',proof)
        print('Private master verified',lane,proof['sha256'])

if __name__=='__main__':
    step,lane,index,count=sys.argv[1:]
    replay(Path(os.environ['RUNNER_TEMP'])/'native',step,lane,int(index),int(count))

