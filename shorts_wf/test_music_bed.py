"""Offline cue tests. No audio files, credentials, network or native runtime required."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import music_bed


class MixerRegression(unittest.TestCase):
    def test_no_legacy_impulse(self):
        import foley, tempfile
        import numpy as np
        import soundfile as sf
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'master.wav'
            a=np.zeros(540000)
            sf.write(p,a,48000)
            self.assertEqual(foley.check_stock_hit(p),0)
            t=np.arange(9600)/48000
            a[476000:485600]=.33*sum(x*np.sin(2*np.pi*y*t)*np.exp(-z*t)
                                    for x,y,z in ((.55,90,5),(.45,180,7),(.35,360,12)))
            sf.write(p,a,48000)
            with self.assertRaisesRegex(ValueError,'legacy impact'):
                foley.check_stock_hit(p)


def fixture():
    rows = []
    for idx, (kind, text, action, setting) in enumerate([
        ("bird", "You watch.", "observe", "beach"),
        ("bird", "Doug sleeps.", "hold", "night"),
        ("bird", "Both halves?", "impact", "sky"),
        ("bird", "It flies.", "move", "sky"),
    ]):
        start = idx * 3.
        words = [dict(w=w, s=start+.11+j*.84, e=start+.78+j*.84) for j, w in enumerate(text.split())]
        rows.append(dict(id="l"+str(idx), text=text, start=start, end=start+2.9, words=words,
                         scene=dict(set=setting), subjects=[dict(kind=kind)], action=1, event=action))
    return dict(total=12, lines=rows), dict(lines=[dict(id=x["id"], chapter=i//2) for i,x in enumerate(rows)])


def sequence(tl, plan, cfg):
    parts, _, sheet = music_bed.score(tl, plan, cfg)
    return {p.name:p.notes for p in parts},sheet


class ScoreTests(unittest.TestCase):
    def test_same_story_same_performance(self):
        tl,plan=fixture()
        seq, sheet=sequence(tl,plan,tl)
        self.assertEqual((seq,sheet),sequence(tl,plan,tl))
        self.assertEqual(sheet["notes"],sum(len(notes) for notes in seq.values()))
        self.assertEqual(["flight","suspend","reveal","release"],[c["feel"] for c in sheet["cues"]])
        self.assertEqual(sheet["cues"][2]["chapter"],1)
        for notes in seq.values():
            for t,d,key,v in notes:
                self.assertGreaterEqual(t,0)
                self.assertLessEqual(t+d,tl["total"])
                self.assertGreater(d,0)
                self.assertTrue(0 < key < 128 and 0 < v < 128)

    def test_change_in_scene_or_action_changes_music(self):
        tl,plan=fixture()
        cfg=copy.deepcopy(tl)
        cfg["lines"][0]["subjects"]=[dict(kind="fish")]
        cfg["lines"][0]["scene"]["set"]="ocean"
        original, _=sequence(tl,plan,tl)
        changed, sheet=sequence(tl,plan,cfg)
        self.assertEqual(sheet["cues"][0]["feel"],"current")
        self.assertNotEqual(original,changed)
        self.assertTrue(any(abs(t-sheet["cues"][2]["action"])<.0001
                            for t,*_ in changed["basses_spic"]))

    def test_recordings_caught_is_a_revelation(self):
        tl,plan=fixture()
        tl["lines"][2]["text"]="Recordings caught both halves."
        _,sheet=sequence(tl,plan,tl)
        self.assertEqual(sheet["cues"][2]["feel"],"reveal")

    def test_ride_links_channels_and_controls_abrupt_peaks(self):
        import numpy as np
        sr=music_bed.SR
        # Seeded broadband noise tests gain matching and retains the stereo ratio.
        x=np.random.default_rng(2).normal(0,.01,4*sr)
        x[2*sr:3*sr]*=6
        stereo=np.stack([x,.7*x],axis=1)
        result=music_bed.level_score(stereo.copy())
        self.assertTrue(np.allclose(result[:,1],result[:,0]*.7))
        self.assertLess(np.max(np.abs(result)),.90)
        self.assertLess(np.std(result[2*sr:3*sr])/np.std(result[sr:2*sr]),2.5)

    def test_stale_picture_rejected(self):
        tl,plan=fixture()
        cfg=copy.deepcopy(tl)
        cfg["lines"][0]["text"]="Different picture."
        with self.assertRaises(ValueError):
            sequence(tl,plan,cfg)


if __name__ == "__main__":
    unittest.main()

