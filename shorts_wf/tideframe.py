"""Private, hash-pinned 60 Hz performances rendered by Tideframe. No network or code loading."""
import hashlib
import io
import os
from functools import lru_cache
from pathlib import Path
from zipfile import ZipFile

from PIL import Image

SHA = 'd23b7d584f50a2da2c6c660c26ec77bdc926e4e3587efd1c76de45556b3f1827'
pastes = 0
KEY = 'kit/tideframe/' + SHA + '.zip'
POSES = ('stand', 'smile', 'shock', 'point', 'scratch', 'hide', 'worry')


def provision(store, directory):
    path = Path(directory) / 'tideframe.zip'
    if not store.download(KEY, path):
        raise ValueError('Missing Tideframe performance pack')
    verify(path)
    return {'WF_TIDEFRAME': str(path.resolve())}


@lru_cache(maxsize=2)
def verify(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != SHA:
        raise ValueError('Tideframe digest mismatch')
    return SHA


@lru_cache(maxsize=1)
def archive(path):
    verify(path)
    return ZipFile(path)


@lru_cache(maxsize=32)
def sprite(path, idx):
    with Image.open(io.BytesIO(archive(path).read(str(idx)+'.webp'))) as tile:
        if tile.size != ((480,600) if idx < 1680 else (400,400)) or tile.mode != 'RGBA':
            raise ValueError('Invalid Tideframe sprite')
        return tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if 840 <= idx < 1680 else tile.copy()


def index(pose, t, facing):
    # Settle without replaying the initial surprise or resetting an extended arm.
    frame = max(0, int(t*60 + .00001))
    if frame >= 120:
        frame = 78 + abs((frame-119) % 82 - 41)
    return 120 * (POSES.index(pose) + (7 if facing < 0 else 0)) + frame


def draw(F, d, x, feet, k, pose, t, facing, stage):
    path = os.environ.get('WF_TIDEFRAME')
    if not path or not stage or stage[1] or pose not in POSES or not hasattr(d, '_image'):
        return False
    image = d._image
    if image.width < 64:
        return False
    if pose != "point" and abs(stage[0][0]-x)>100*k:
        facing = 1 if stage[0][0]>=x else -1
    tile = sprite(path, index(pose,t,facing))
    scale = F.S(k*775)/548
    w,h = round(480*scale),round(600*scale)
    cx,cy = F.T(x,feet)
    cx = min(image.width-w*.46,max(w*.46,cx))
    left,top = round(cx-w*.5),round(cy-590*scale)
    if top < 0 or cy > image.height + 3:
        return False
    shadow = max(1,round(12*scale))
    d.ellipse((cx-w*.24,cy-shadow,cx+w*.24,cy+shadow),fill=(76,67,77))
    resized = tile.resize((w,h),Image.Resampling.BILINEAR)
    image.paste(resized,(left,top),resized)
    global pastes
    pastes += 1
    F.DOUG[0] = True
    return True

def head(F,d,x,y,k,face,yaw,gaze,tilt,blink):
    path = os.environ.get('WF_TIDEFRAME')
    if not path or not hasattr(d, '_image') or d._image.width < 64:
        return False
    expression = 4 if blink or face=='sleep' else {'shock':1,'smile':2,'angry':3}.get(face,5 if gaze[1]>.44 else 0)
    turn = max(0,min(14,round(7+5*yaw+2*gaze[0])))
    tile = sprite(path, 1680+15*expression+turn)
    size = max(4,round(F.S(k*394)))
    pic = tile.resize((size,size),Image.Resampling.BILINEAR)
    if abs(tilt)>.4:
        pic = pic.rotate(-tilt,Image.Resampling.BILINEAR,expand=True)
    cx,cy = F.T(x,y-8*k)
    global pastes
    d._image.paste(pic,(round(cx-pic.width/2),round(cy-pic.height/2)),pic)
    pastes += 1
    return True

def receipt_for(video, rig, used, frames, width, height):
    import subprocess
    import json
    stream = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_streams',
        '-of', 'json', str(video)]))['streams'][0]
    if (stream['width'], stream['height'], stream['avg_frame_rate'], stream['r_frame_rate'],
            int(stream['nb_frames'])) != (width, height, '60/1', '60/1', frames):
        raise ValueError('Unexpected Tideframe master format or frame count')
    return dict(mode='Tideframe hybrid', rig=verify(rig), used=used, frames=frames, fps=60,
                width=width, height=height, sha256=digest(video))


def digest(video):
    sha = hashlib.sha256()
    with open(video, 'rb') as file:
        for block in iter(lambda: file.read(1024*1024), b''):
            sha.update(block)
    return sha.hexdigest()


def validate(data, video):
    if (data['rig'] != SHA or not 0 < data['used'] <= data['frames'] or
            data['fps'] != 60 or (data['width'],data['height']) not in ((1080,1920),(1920,1080))
            or data['sha256'] != digest(video)):
        raise ValueError('Tideframe proof does not match the master')
    return data


def record(folder, rig, used, frames, width, height):
    import json
    video = folder / 'final.mp4'
    data = receipt_for(video, rig, used, frames, width, height)
    validate(data, video)
    (folder / 'tideframe.json').write_text(json.dumps(data), encoding='utf8')
    print('Tideframe hybrid:', used, 'of', frames, 'frames at 60 fps')
