"""Old format retired (2026-12-01): the fixed rules for scheduled old-format videos. Offline, YouTube is faked.
Run: python tests/test_retired_format.py"""
import datetime as dt
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from studio import health, meta, youtube  # noqa: E402

NOW = dt.datetime(2026, 12, 2, 12, tzinfo=dt.timezone.utc)
Z = lambda h: (NOW + dt.timedelta(hours=h)).isoformat().replace("+00:00", "Z")  # noqa: E731


class Call:
    def __init__(self, result):
        self.result = result

    def execute(self):
        return self.result


class Api:
    """videos().list answers from `state`; videos().update is recorded, never sent."""
    def __init__(self, state):
        self.state, self.updates = state, []

    def videos(self):
        return self

    def list(self, part, id):
        return Call({"items": [{"id": v, "status": self.state[v]} for v in id.split(",") if v in self.state]})

    def update(self, part, body):
        self.updates.append(body)
        return Call({})


def run(status, hours, fmt=None, label="long", fix=True, old_active=False, hold=False):
    """One episode whose video (or Short) is due in `hours`; returns (issues, record, updates, meta file)."""
    with tempfile.TemporaryDirectory() as d:
        ep = Path(d) / "episodes" / "060-x"
        ep.mkdir(parents=True)
        (ep / "status.json").write_text('{"stage": "uploaded", "history": []}')
        m = {"title": "t", "description": "d", "youtube_id": "LONG", "publish_at": Z(-500 if label != "long" else hours)}
        if fmt:
            m["format"] = fmt
        if hold and label == "long":
            m["youtube_hold"] = "earlier reading"
        (ep / "metadata.json").write_text(json.dumps(m))
        shorts = [{"id": "short01", "youtube_id": "SHORT", "publish_at": Z(hours),
                   **({"youtube_hold": "earlier reading"} if hold else {})}] if label == "short01" else []
        (ep / "shorts.json").write_text(json.dumps({"shorts": shorts}))
        vid = "LONG" if label == "long" else "SHORT"
        state = {} if status is None else {vid: status}
        if label != "long":
            state["LONG"] = {"privacyStatus": "public", "uploadStatus": "processed"}
        api = Api(state)
        health.ROOT, health.NOW = Path(d), lambda: NOW
        youtube.yt, youtube.old_format_active = (lambda: api), (lambda: old_active)
        health._retry_shorts = lambda *a: (_ for _ in ()).throw(AssertionError("re-upload attempted"))
        issues = health.check_youtube(fix)
        f = ep / ("metadata.json" if label == "long" else "shorts.json")
        rec = json.loads(f.read_text())
        return issues, rec if label == "long" else rec["shorts"][0], api.updates


def priv(at=None, up="processed"):
    return {"privacyStatus": "private", "uploadStatus": up, "license": "youtube", **({"publishAt": at} if at else {})}


def test_nobody_is_asked():
    for st, h in ((None, 5), (None, -50), (priv(), 5), (priv(), -50), (priv(Z(9)), 5), (priv(Z(-1)), -1),
                  (priv(Z(5), "failed"), 5), (priv(Z(5), "rejected"), 5), (priv(Z(5), "uploaded"), 5)):
        for label in ("long", "short01"):
            issues, _, _ = run(st, h, label=label)
            assert all(i.owner == "auto" for i in issues), (st, h, label, issues)


def test_on_schedule_is_untouched():
    for label in ("long", "short01"):
        issues, rec, up = run(priv(Z(5)), 5, label=label)
        assert not issues and not up and "youtube_hold" not in rec and rec["publish_at"] == Z(5)


def test_youtube_date_wins():
    for label in ("long", "short01"):
        issues, rec, up = run(priv(Z(30)), 5, label=label)
        assert issues[0].fixed and rec["publish_at"] == Z(30) and not up


PAST = "2020-01-01T00:00:00Z"


def test_private_or_missing_is_held_not_cancelled():
    for st in (priv(), None):
        for label in ("long", "short01"):
            for h in (5, -1):                     # before its time, and just after it
                issues, rec, up = run(st, h, label=label)
                assert issues[0].fixed and rec["youtube_hold"] and not up and "cancelled" not in rec
                assert rec["publish_at"] == Z(h) and rec["youtube_id"]        # date, slot and id are kept
                assert not meta._live({**rec, "publish_at": PAST})            # not cross-posted while held
                issues, rec, up = run(st, h, label=label, hold=True)          # still the same next hour: stays held
                assert not issues and rec["youtube_hold"] == "earlier reading" and not up
    assert meta._live({"publish_at": PAST})


def test_one_odd_reading_clears_itself():
    public = {"privacyStatus": "public", "uploadStatus": "processed"}
    for label in ("long", "short01"):
        for st, h in ((priv(Z(5)), 5), (public, -1), (public, -500), ({**public, "privacyStatus": "unlisted"}, -1)):
            issues, rec, up = run(st, h, label=label, hold=True)
            assert issues[0].fixed and "youtube_hold" not in rec and rec["publish_at"] == Z(h) and not up, (label, st, h)
            assert meta._live({**rec, "publish_at": PAST})
        issues, rec, up = run(priv(Z(30)), 5, label=label, hold=True)         # rescheduled while held
        assert "youtube_hold" not in rec and rec["publish_at"] == Z(30) and not up


def test_long_past_or_missed_lookups_do_nothing():
    for st in (priv(), None):                     # an old video made private or deleted much later
        issues, rec, up = run(st, -50)
        assert not issues and "youtube_hold" not in rec and not up
    api = Api({"V": priv(Z(5))})                  # missing from the bulk answer, found by the direct lookup
    assert health.settle_frozen(api, Path("x"), "long", "V", Z(5), None, True) is None


def test_hold_never_frees_the_day():
    with tempfile.TemporaryDirectory() as d:
        ep = Path(d) / "episodes" / "060-x"
        ep.mkdir(parents=True)
        (ep / "metadata.json").write_text(json.dumps({"youtube_id": "V", "publish_at": Z(5), "youtube_hold": "x"}))
        old, youtube.ROOT = youtube.ROOT, Path(d)
        try:
            assert youtube.taken_slots() == [Z(5)]
        finally:
            youtube.ROOT = old


def test_one_failure_does_not_stop_the_rest():
    real = health.settle_frozen
    health.settle_frozen = lambda *a: (_ for _ in ()).throw(RuntimeError("quota"))
    try:
        issues, rec, up = run(priv(), 5, label="short01")     # both its videos fail, and neither stops the check
        assert len(issues) == 2 and all(i.owner == "auto" and not i.fixed for i in issues) and "youtube_hold" not in rec
    finally:
        health.settle_frozen = real


def test_missed_publish_goes_public_as_planned():
    issues, rec, up = run(priv(Z(-1)), -1)
    assert issues[0].fixed and up[0]["status"]["privacyStatus"] == "public" and "publishAt" not in up[0]["status"]
    assert up[0]["status"]["license"] == "youtube"
    assert not run(priv(Z(-0.2)), -0.2)[2]       # give YouTube 30 minutes
    assert not run(priv(Z(-1), "uploaded"), -1)[2]   # still processing
    assert not run(priv(Z(-1), "rejected"), -1)[2]   # YouTube rejected it
    assert not run(priv(Z(-30)), -30)[2]         # more than a day late: leave it
    assert not run({"privacyStatus": "unlisted", "uploadStatus": "processed"}, -1)[2]


def test_dry_run_changes_nothing():
    for st, h in ((priv(), 5), (priv(Z(30)), 5), (priv(Z(-1)), -1)):
        issues, rec, up = run(st, h, fix=False)
        assert issues and not issues[0].fixed and not up and "youtube_hold" not in rec and rec["publish_at"] == Z(h)


def test_what_if_keeps_normal_checks():
    issues, rec, up = run(None, 5, fmt="what-if-v1 (toon engine)")
    assert [i.owner for i in issues] == ["agent"] and "youtube_hold" not in rec and not up
    issues, _, _ = run(None, 5, old_active=True)   # control: with the old format on, the agent gets it as before
    assert [i.owner for i in issues] == ["agent"]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
    print("ALL OK")
