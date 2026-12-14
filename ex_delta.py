"""HYPERION DIGITAL EX 3.9: delta self-updates for the installed (Setup) copy.
Each release publishes hde-manifest-<v>.json (every installed file: path, size, SHA-256) and hde-files-<v>.zip
(all installed files, deflated). The store compares its install folder with the manifest and fetches only the
changed files, each straight out of the zip with HTTP Range requests. Changed files are staged, verified,
and swapped in by a small .cmd helper after the store exits (with rollback); the store then restarts.
©2026 EX Inc./HYPERION DIGITAL ©2026"""
import hashlib, io, json, os, re, shutil, subprocess, sys, threading, time, urllib.request, urllib.error, zipfile
import ex_connect as xc

HELPER_MARK = "HDE-DELTA-HELPER"
CREATE_NO_WINDOW = 0x08000000


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def install_dir():
    """install folder of the Setup copy, or None (portable exe, source run)"""
    if not getattr(sys, "frozen", False):
        return None
    exe = os.path.abspath(sys.executable)
    if "\\programs\\" not in exe.lower() or not os.path.isdir(os.path.join(os.path.dirname(exe), "_internal")):
        return None
    return os.path.dirname(exe)


def safe_rel(p):
    p = str(p or "").replace("\\", "/")
    if not p or p.startswith("/") or ":" in p or any(part in ("", ".", "..") for part in p.split("/")):
        return None
    return p


class RangeReader(io.RawIOBase):
    """seekable read-only view of a remote file, fetched with HTTP Range requests (small reads are coalesced in 256 KB blocks)"""
    BLOCK = 256 * 1024

    def __init__(self, url, size=None):
        self.url = url; self.pos = 0; self.cache = {}; self.bytes_read = 0; self.requests = 0
        if size is None:
            r = self._get(0, 0)
            cr = r[1].get("Content-Range") or ""
            size = int(cr.rsplit("/", 1)[1]) if "/" in cr else None
        self.size = size

    def _get(self, start, end):
        last = None
        for attempt in range(4):
            try:
                req = urllib.request.Request(self.url, headers=dict(xc.UA, Range="bytes=%d-%d" % (start, end)))
                with xc.open_url(req, timeout=45) as r:
                    data = r.read()
                    self.requests += 1; self.bytes_read += len(data)
                    if r.status != 206:
                        raise IOError("server does not support HTTP Range")
                    return data, r.headers
            except Exception as e:
                last = e; time.sleep(1 + attempt)
        raise last

    def readable(self): return True
    def seekable(self): return True

    def tell(self): return self.pos

    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else (self.pos + off if whence == 1 else self.size + off)
        return self.pos

    def readinto(self, b):
        n = len(b)
        if n == 0 or self.pos >= self.size:
            return 0
        end = min(self.pos + n, self.size)
        out = bytearray()
        p = self.pos
        while p < end:
            blk = p // self.BLOCK
            if blk not in self.cache:
                if len(self.cache) > 8:
                    self.cache.clear()
                s = blk * self.BLOCK
                self.cache[blk] = self._get(s, min(s + self.BLOCK, self.size) - 1)[0]
            data = self.cache[blk]
            off = p - blk * self.BLOCK
            take = min(len(data) - off, end - p)
            if take <= 0:
                break
            out += data[off:off + take]; p += take
        b[:len(out)] = out
        self.pos += len(out)
        return len(out)


def fetch_manifest(url):
    m = xc.fetch_json(url, timeout=15)
    if not isinstance(m, dict) or not isinstance(m.get("files"), list) or not m.get("version"):
        raise ValueError("bad manifest")
    files = []
    for f in m["files"]:
        rel = safe_rel(f.get("path"))
        if not rel or not isinstance(f.get("sha256"), str) or not isinstance(f.get("size"), int):
            raise ValueError("bad manifest entry")
        files.append({"path": rel, "sha256": f["sha256"].lower(), "size": f["size"]})
    m["files"] = files
    return m


def local_state(root, files):
    """-> (changed entries, list of local paths that are not in the manifest and live under _internal)"""
    changed = []
    for f in files:
        p = os.path.join(root, *f["path"].split("/"))
        try:
            if os.path.getsize(p) == f["size"] and sha256_file(p) == f["sha256"]:
                continue
        except OSError:
            pass
        changed.append(f)
    wanted = {f["path"].lower() for f in files}
    extra = []
    base = os.path.join(root, "_internal")
    for d, _dirs, names in os.walk(base):
        for n in names:
            full = os.path.join(d, n)
            rel = os.path.relpath(full, root).replace("\\", "/")
            if rel.lower() not in wanted and not rel.lower().startswith("_internal/_hde"):
                extra.append(rel)
    return changed, extra


def stage_dir(data_dir, version):
    return os.path.join(data_dir, "updates", "delta-%s" % re.sub(r"[^0-9A-Za-z._-]", "_", str(version)))


def prepare(root, data_dir, manifest_url, files_url, version, progress=None, cancel=None):
    """download changed files into the staging folder. -> dict(stage, changed, removed, bytes, seconds) ; raises on failure"""
    t0 = time.time()
    man = fetch_manifest(manifest_url)
    if xc.vtuple(man["version"]) != xc.vtuple(version):
        raise ValueError("manifest version %s does not match %s" % (man["version"], version))
    changed, extra = local_state(root, man["files"])
    stage = stage_dir(data_dir, version)
    files_root = os.path.join(stage, "files")
    todo, have = [], 0
    for f in changed:
        sp = os.path.join(files_root, *f["path"].split("/"))
        if os.path.exists(sp) and os.path.getsize(sp) == f["size"] and sha256_file(sp) == f["sha256"]:
            have += f["size"]          # already staged earlier (resumed after a restart)
        else:
            todo.append(f)
    total = sum(f["size"] for f in changed)
    done = have
    if progress:
        progress(done, total, 0.0, len(changed))
    if todo:
        rr = RangeReader(files_url)
        with zipfile.ZipFile(io.BufferedReader(rr, buffer_size=64 * 1024)) as z:
            names = set(z.namelist())
            tb = time.time(); b0 = rr.bytes_read
            for f in todo:
                if cancel and cancel():
                    raise InterruptedError("cancelled")
                if f["path"] not in names:
                    raise ValueError("missing in update archive: %s" % f["path"])
                sp = os.path.join(files_root, *f["path"].split("/"))
                os.makedirs(os.path.dirname(sp), exist_ok=True)
                h = hashlib.sha256(); n = 0
                with z.open(f["path"]) as src, open(sp + ".part", "wb") as out:
                    while True:
                        b = src.read(1 << 18)
                        if not b:
                            break
                        out.write(b); h.update(b); n += len(b)
                        if progress:
                            el = max(time.time() - tb, 0.01)
                            progress(done + n, total, (rr.bytes_read - b0) / el, len(changed))
                if n != f["size"] or h.hexdigest() != f["sha256"]:
                    os.remove(sp + ".part")
                    raise ValueError("verification failed: %s" % f["path"])
                os.replace(sp + ".part", sp)
                done += n
    plan = {"version": str(version), "root": root, "files": [f["path"] for f in changed], "removed": extra,
            "manifest": man["files"], "staged_bytes": total, "prepared": time.strftime("%Y-%m-%d %H:%M:%S")}
    os.makedirs(stage, exist_ok=True)
    with open(os.path.join(stage, "plan.json"), "w", encoding="utf-8") as fh:
        json.dump(plan, fh, indent=1)
    if progress:
        progress(total, total, 0.0, len(changed))
    return {"stage": stage, "changed": [f["path"] for f in changed], "removed": extra, "bytes": total,
            "seconds": time.time() - t0, "files_total": len(man["files"])}


def staged_ready(data_dir, version):
    stage = stage_dir(data_dir, version)
    try:
        plan = json.load(open(os.path.join(stage, "plan.json"), encoding="utf-8"))
    except Exception:
        return None
    want = {f["path"]: f for f in plan.get("manifest", []) if isinstance(f, dict) and "path" in f}
    for rel in plan.get("files", []):
        sp = os.path.join(stage, "files", *rel.split("/"))
        f = want.get(rel)
        if not os.path.exists(sp) or not f or os.path.getsize(sp) != f.get("size") or sha256_file(sp) != f.get("sha256"):
            return None   # missing or changed since staging: download again
    return stage


def helper_script(stage, exe, pid, relaunch=True):
    """a .cmd that waits for the store (pid) to exit, swaps staged files in with backups, verifies, rolls back on failure, relaunches"""
    plan = json.load(open(os.path.join(stage, "plan.json"), encoding="utf-8"))
    root = plan["root"]; files = os.path.join(stage, "files"); back = os.path.join(stage, "rollback")
    log = os.path.join(stage, "apply.log")
    w = lambda rel: rel.replace("/", "\\")
    L = ["@echo off", "rem " + HELPER_MARK, "setlocal EnableExtensions",
         'set "ROOT=%s"' % root, 'set "STAGE=%s"' % files, 'set "BACK=%s"' % back, 'set "LOG=%s"' % log,
         'echo [%date% %time%] applying ' + str(plan["version"]) + ' > "%LOG%"']
    # wait (max ~60 s) until the store process has exited: its exe can be renamed afterwards
    L += ['set /a N=0', ':wait',
          'move /y "' + exe + '" "' + exe + '.hde_locktest" >nul 2>&1 && goto exited',
          'set /a N+=1', 'if %N% GEQ 120 goto exited', 'ping 127.0.0.1 -n 2 >nul', 'goto wait',
          ':exited', 'if exist "' + exe + '.hde_locktest" move /y "' + exe + '.hde_locktest" "' + exe + '" >nul',
          'if exist "%BACK%" rmdir /s /q "%BACK%"', 'mkdir "%BACK%" 2>nul']
    for i, rel in enumerate(plan["files"]):
        r = w(rel); d = os.path.dirname(r)
        if d:
            L.append('if not exist "%ROOT%\\' + d + '" mkdir "%ROOT%\\' + d + '"')
            L.append('if not exist "%BACK%\\' + d + '" mkdir "%BACK%\\' + d + '"')
        L += ['if exist "%ROOT%\\' + r + '" move /y "%ROOT%\\' + r + '" "%BACK%\\' + r + '" >nul || goto fail',
              'copy /y "%STAGE%\\' + r + '" "%ROOT%\\' + r + '" >nul || goto fail']
    for rel in plan.get("removed", []):
        r = w(rel); d = os.path.dirname(r)
        if d:
            L.append('if not exist "%BACK%\\' + d + '" mkdir "%BACK%\\' + d + '"')
        L.append('if exist "%ROOT%\\' + r + '" move /y "%ROOT%\\' + r + '" "%BACK%\\' + r + '" >nul')
    L += ['echo applied ok >> "%LOG%"', 'goto launch',
          ':fail', 'echo apply failed, rolling back >> "%LOG%"']
    for rel in plan["files"] + plan.get("removed", []):
        r = w(rel)
        L.append('if exist "%BACK%\\' + r + '" move /y "%BACK%\\' + r + '" "%ROOT%\\' + r + '" >nul')
    L += [':launch'] + (['start "" "%s"' % exe] if relaunch else []) + ['del "%~f0"', 'exit /b 0']
    p = os.path.join(stage, "apply_update.cmd")
    with open(p, "w", encoding="mbcs" if os.name == "nt" else "utf-8", newline="\r\n") as f:
        f.write("\n".join(L) + "\n")
    return p


def launch_helper(cmd, cwd):
    subprocess.Popen(["cmd", "/c", cmd], creationflags=CREATE_NO_WINDOW | 0x00000008 | 0x00000200, close_fds=True,
                     env=xc.clean_env(), cwd=cwd)


# ---------------------------------------------------------------- full download fallback (portable exe, or when delta is not possible)
def remote_size(url):
    """-> (size, supports_range)"""
    req = urllib.request.Request(url, headers=dict(xc.UA, Range="bytes=0-0"))
    with xc.open_url(req, timeout=30) as r:
        r.read()
        cr = r.headers.get("Content-Range") or ""
        if r.status == 206 and "/" in cr and cr.rsplit("/", 1)[1].isdigit():
            return int(cr.rsplit("/", 1)[1]), True
        cl = r.headers.get("Content-Length")
        return (int(cl) if cl and cl.isdigit() else None), False


def parallel_download(url, part, size, progress=None, cancel=None, workers=6, min_chunk=4 * 1024 * 1024):
    """download url into part using parallel HTTP Range chunks; each chunk resumes from its own .segN file.
    progress(done_bytes, total_bytes, bytes_per_second). Raises on failure (caller can fall back to a single stream)."""
    n = max(1, min(workers, size // min_chunk))
    if n <= 1:
        raise ValueError("too small for parallel download")
    step = size // n
    ranges = [(i, i * step, (size - 1) if i == n - 1 else (i + 1) * step - 1) for i in range(n)]
    segs = [("%s.seg%d" % (part, i), a, b) for i, a, b in ranges]
    # a single-stream partial from an older attempt cannot be reused as segments
    if os.path.exists(part) and not any(os.path.exists(s[0]) for s in segs):
        os.remove(part)
    state = {"err": None, "stop": False}
    lock = threading.Lock()

    def seg(path, a, b):
        want = b - a + 1
        backoff = 1
        while True:
            if state["stop"] or (cancel and cancel()):
                return
            have = os.path.getsize(path) if os.path.exists(path) else 0
            if have >= want:
                return
            try:
                req = urllib.request.Request(url, headers=dict(xc.UA, Range="bytes=%d-%d" % (a + have, b)))
                with xc.open_url(req, timeout=45) as r:
                    if r.status != 206:
                        raise IOError("no range support")
                    with open(path, "ab" if have else "wb") as f:
                        while True:
                            if state["stop"] or (cancel and cancel()):
                                return
                            chunk = r.read(1 << 16)
                            if not chunk:
                                break
                            f.write(chunk)
                backoff = 1
            except Exception as e:
                if isinstance(e, IOError) and "no range" in str(e):
                    with lock:
                        state["err"] = e; state["stop"] = True
                    return
                time.sleep(backoff); backoff = min(backoff * 2, 15)

    ths = [threading.Thread(target=seg, args=s, daemon=True) for s in segs]
    for t in ths:
        t.start()
    t0 = time.time(); b0 = None
    while any(t.is_alive() for t in ths):
        time.sleep(0.25)
        done = sum(min(os.path.getsize(p), b - a + 1) for p, a, b in segs if os.path.exists(p))
        if b0 is None:
            b0 = done
        if progress:
            progress(done, size, (done - b0) / max(time.time() - t0, 0.01))
    if cancel and cancel():
        raise InterruptedError("cancelled")
    if state["err"]:
        raise state["err"]
    for p, a, b in segs:
        if not os.path.exists(p) or os.path.getsize(p) != b - a + 1:
            raise IOError("incomplete segment")
    with open(part, "wb") as out:
        for p, _a, _b in segs:
            with open(p, "rb") as f:
                shutil.copyfileobj(f, out, 1 << 20)
    for p, _a, _b in segs:
        os.remove(p)
    if progress:
        progress(size, size, 0.0)


def single_download(url, part, size, progress=None, cancel=None):
    """resumable single-stream download into part"""
    backoff = 2
    while True:
        if cancel and cancel():
            raise InterruptedError("cancelled")
        have = os.path.getsize(part) if os.path.exists(part) else 0
        if size and have >= size:
            return
        try:
            req = urllib.request.Request(url, headers=dict(xc.UA, **({"Range": "bytes=%d-" % have} if have else {})))
            with xc.open_url(req, timeout=45) as r:
                if have and r.status == 200:
                    have = 0
                cr = r.headers.get("Content-Range")
                if cr and cr.rsplit("/", 1)[-1].isdigit():
                    size = int(cr.rsplit("/", 1)[-1])
                elif r.headers.get("Content-Length") and not size:
                    size = have + int(r.headers["Content-Length"])
                done = have; t0 = time.time()
                with open(part, "ab" if have else "wb") as f:
                    while not (cancel and cancel()):
                        b = r.read(65536)
                        if not b:
                            break
                        f.write(b); done += len(b)
                        if progress:
                            progress(done, size, (done - have) / max(time.time() - t0, 0.01))
            backoff = 2
            if not size or os.path.getsize(part) >= size:
                return
        except urllib.error.HTTPError as e:
            if e.code == 416:
                return
            time.sleep(backoff); backoff = min(backoff * 2, 30)
        except Exception:
            time.sleep(backoff); backoff = min(backoff * 2, 30)
