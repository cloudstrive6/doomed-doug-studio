"""Old format retired (2026-12-01): the monitor's YouTube check leaves old-format videos completely alone, and What If
videos keep their normal checks. Offline, YouTube is faked. Run: python tests/test_retired_format.py"""
import datetime as dt
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from studio import health, youtube  # noqa: E402

NOW = dt.datetime(2026, 12, 2, 12, tzinfo=dt.timezone.utc)
Z = lambda h: (NOW + dt.timedelta(hours=h)).isoformat().replace("+00:00", "Z")  # noqa: E731


class Api:
    """videos().list answers from `state` and records the ids asked for. Anything else fails the test."""
    def __init__(self, state):
        self.state, self.asked = state, []

    def videos(self):
        return self

    def list(self, part, id):
        ids = id.split(",")
        self.asked += ids
        found = {"items": [{"id": v, "status": self.state[v]} for v in ids if v in self.state]}
        return type("Call", (), {"execute": lambda _: found})()

    def __getattr__(self, name):
        raise AssertionError(f"write attempted: videos().{name}")


def priv(at=None, up="processed"):
    return {"privacyStatus": "private", "uploadStatus": up, **({"publishAt": at} if at else {})}


def run(status, hours, fmt=None, old_active=False, missing_short=False):
    """One episode (a long video and a Short, both due in `hours`). Returns (issues, ids asked for, retries), and
    checks that no file was changed."""
    with tempfile.TemporaryDirectory() as d:
        ep = Path(d) / "episodes" / "060-x"
        ep.mkdir(parents=True)
        (ep / "status.json").write_text('{"stage": "uploaded", "history": []}')
        (ep / "metadata.json").write_text(json.dumps(
            {"title": "t", "youtube_id": "LONG", "publish_at": Z(hours), **({"format": fmt} if fmt else {})}))
        shorts = [{"id": "short01", "youtube_id": "SHORT", "publish_at": Z(hours)}]
        if missing_short:
            shorts.append({"id": "short02"})
        (ep / "shorts.json").write_text(json.dumps({"shorts": shorts}))
        before = {p.name: p.read_bytes() for p in ep.iterdir()}
        api, retries = Api({} if status is None else {"LONG": status, "SHORT": status}), []
        saved = (health.ROOT, health.NOW, health._retry_shorts, youtube.yt, youtube.old_format_active)
        health.ROOT, health.NOW = Path(d), lambda: NOW
        health._retry_shorts = lambda ep, ids, summary: retries.append(ids) or (True, summary)
        youtube.yt, youtube.old_format_active = (lambda: api), (lambda: old_active)
        try:
            issues = health.check_youtube(True)
        finally:
            health.ROOT, health.NOW, health._retry_shorts, youtube.yt, youtube.old_format_active = saved
        assert {p.name: p.read_bytes() for p in ep.iterdir()} == before, "a record was changed"
        return issues, api.asked, retries


# every odd or genuine reading the two reviews worried about
STATES = [None, priv(), priv(Z(5)), priv(Z(30)), priv(Z(-30)), priv(Z(-1)), priv(Z(5), "failed"), priv(Z(5), "rejected"),
          priv(Z(5), "uploaded"), {"privacyStatus": "public", "uploadStatus": "processed"},
          {"privacyStatus": "unlisted", "uploadStatus": "processed"}]
HOURS = (-500, -50, -3, -1, -0.2, 0, 0.2, 5, 200)


def test_old_format_is_left_completely_alone():
    for st in STATES:
        for h in HOURS:
            assert run(st, h) == ([], [], []), (st, h)            # no problem raised, no lookup, no change


def test_old_format_shorts_are_never_uploaded():
    issues, asked, retries = run(priv(Z(-5)), -5, missing_short=True)
    assert not issues and not asked and not retries


def test_what_if_keeps_normal_checks():
    fmt = "what-if-v1 (toon engine)"
    issues, asked, _ = run(None, 5, fmt=fmt)
    assert sorted(asked) == ["LONG", "SHORT"] and {i.owner for i in issues} == {"agent"}
    assert any(i.key.startswith("publish_time") for i in run(priv(Z(30)), 5, fmt=fmt)[0])
    assert any(i.key.startswith("not_public") for i in run(priv(Z(-1)), -1, fmt=fmt)[0])
    assert run(priv(Z(-5)), -5, fmt=fmt, missing_short=True)[2] == [["short02"]]


def test_control_old_format_on_is_checked():
    issues, asked, _ = run(None, 5, old_active=True)              # so the tests above pass because of the switch
    assert sorted(asked) == ["LONG", "SHORT"] and len(issues) == 2


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
    print("ALL OK")
