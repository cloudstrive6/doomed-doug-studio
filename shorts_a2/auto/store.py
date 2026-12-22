"""Private store for the A2 Shorts pipeline: Doomed Doug's own B2 bucket, under a2auto/ (one bucket per channel).

Work in progress, the private scoring kit, scores and the private ledger copy live here, never in this public repo.
A2_STORE=dir:<path> uses a local folder instead (tests and dry runs). Otherwise A2_B2_KEY_ID, A2_B2_APP_KEY and
A2_B2_BUCKET name a key limited to the channel's bucket. Nothing secret is printed.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
from pathlib import Path

PREFIX = "a2auto/"


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _safe(key: str) -> str:
    if not key or key.startswith("/") or ".." in key.split("/") or "\\" in key:
        raise ValueError("unsafe store key")
    return key


class DirStore:
    def __init__(self, root):
        self.root = Path(root)

    def _p(self, key, raw=False):
        return self.root / (_safe(key) if raw else PREFIX + _safe(key))

    def get(self, key, raw=False) -> bytes | None:
        p = self._p(key, raw)
        return p.read_bytes() if p.exists() else None

    def put(self, key, data: bytes, raw=False):
        p = self._p(key, raw)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(p.name + ".part")
        tmp.write_bytes(data)
        tmp.replace(p)

    def download(self, key, dest, raw=False) -> bool:
        p = self._p(key, raw)
        if not p.exists():
            return False
        Path(dest).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, dest)
        return True

    def upload(self, path, key, raw=False):
        p = self._p(key, raw)
        p.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, p.with_name(p.name + ".part"))
        p.with_name(p.name + ".part").replace(p)

    def list(self, prefix, raw=False) -> list[str]:
        base = self.root / (prefix if raw else PREFIX + prefix)
        root = self.root if raw else self.root / PREFIX
        if not base.parent.exists():
            return []
        out = []
        for p in root.rglob("*"):
            if p.is_file() and not p.name.endswith(".part"):
                k = p.relative_to(root).as_posix()
                if k.startswith(prefix):
                    out.append(k)
        return sorted(out)

    def copy(self, key, raw_dest):
        dst = self.root / _safe(raw_dest)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(self._p(key), dst)


class B2Store:
    def __init__(self):
        from b2sdk.v2 import B2Api, InMemoryAccountInfo
        api = B2Api(InMemoryAccountInfo())
        api.authorize_account("production", os.environ["A2_B2_KEY_ID"], os.environ["A2_B2_APP_KEY"])
        self.bucket = api.get_bucket_by_name(os.environ["A2_B2_BUCKET"])

    def _k(self, key, raw=False):
        return _safe(key) if raw else PREFIX + _safe(key)

    def get(self, key, raw=False):
        import io
        try:
            buf = io.BytesIO()
            self.bucket.download_file_by_name(self._k(key, raw)).save(buf)
            return buf.getvalue()
        except Exception as e:  # b2sdk raises FileNotPresent for a missing file
            if type(e).__name__ in ("FileNotPresent", "FileNotFound"):
                return None
            raise

    def put(self, key, data: bytes, raw=False):
        self.bucket.upload_bytes(data, self._k(key, raw))

    def download(self, key, dest, raw=False) -> bool:
        try:
            Path(dest).parent.mkdir(parents=True, exist_ok=True)
            self.bucket.download_file_by_name(self._k(key, raw)).save_to(str(dest))
            return True
        except Exception as e:
            if type(e).__name__ in ("FileNotPresent", "FileNotFound"):
                return False
            raise

    def upload(self, path, key, raw=False):
        self.bucket.upload_local_file(local_file=str(path), file_name=self._k(key, raw))

    def list(self, prefix, raw=False):
        full = self._k(prefix, raw) if prefix else ("" if raw else PREFIX)
        base = "" if raw else PREFIX
        return sorted(fv.file_name[len(base):] for fv, _ in self.bucket.ls(full, recursive=True))

    def copy(self, key, raw_dest):
        fv = self.bucket.get_file_info_by_name(self._k(key))
        self.bucket.copy(fv.id_, _safe(raw_dest))


def open_store():
    spec = os.environ.get("A2_STORE", "")
    if spec.startswith("dir:"):
        return DirStore(spec[4:])
    return B2Store()


def get_json(store, key, default=None):
    b = store.get(key)
    return default if b is None else json.loads(b.decode("utf-8"))


def put_json(store, key, obj):
    store.put(key, (json.dumps(obj, indent=1, ensure_ascii=False) + "\n").encode("utf-8"))
