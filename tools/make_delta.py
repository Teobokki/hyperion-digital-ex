"""3.9: build the delta-update assets for a release from the onedir build (dist/HYPERION DIGITAL EX):
  dist/hde-manifest-<V>.json  every installed file: path, size, SHA-256
  dist/hde-files-<V>.zip     every installed file (deflated); the store pulls single entries with HTTP Range
usage: python tools/make_delta.py 3.9"""
import hashlib, json, os, sys, zipfile
V = sys.argv[1]
root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dist", "HYPERION DIGITAL EX")
files = []
for d, _dirs, names in os.walk(root):
    for n in names:
        p = os.path.join(d, n)
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
        files.append({"path": os.path.relpath(p, root).replace("\\", "/"), "size": os.path.getsize(p), "sha256": h.hexdigest()})
files.sort(key=lambda f: f["path"].lower())
zp = os.path.join(os.path.dirname(root), "hde-files-%s.zip" % V)
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for f in files:
        z.write(os.path.join(root, *f["path"].split("/")), f["path"])
mp = os.path.join(os.path.dirname(root), "hde-manifest-%s.json" % V)
with open(mp, "w", encoding="utf-8") as f:
    json.dump({"version": V, "files": files}, f, indent=1)
print(mp, os.path.getsize(mp)); print(zp, os.path.getsize(zp)); print("files", len(files))
