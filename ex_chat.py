"""HYPERION CHAT (3.9): FRIENDS list + 1:1 chat for HYPERION DIGITAL EX.
- Identity: an X25519 key pair kept in the app-data folder; the friend code is the public key (HX-...).
- Transport: the free public ntfy.sh relay (no account, works across networks). Each profile listens on an inbox topic derived
  from its public key, so anyone holding the friend code can reach it. The relay keeps messages at most 12 h.
- End-to-end encryption: X25519 shared secret -> HKDF-SHA256 -> AES-256-GCM. The relay only sees ciphertext.
- Messages vanish 24 h after they were sent, on both sides (local purge).
©2026 EX Inc./HYPERION DIGITAL ©2026"""
import base64, hashlib, json, os, threading, time, urllib.request, urllib.error
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import serialization, hashes
import ex_connect as xc

RELAY = os.environ.get("HDX_CHAT_RELAY") or "https://ntfy.sh"
TTL = 24 * 3600
RAW = serialization.Encoding.Raw
PUB = serialization.PublicFormat.Raw
B32 = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"


def _b32(b):
    return base64.b32encode(b).decode().rstrip("=")


def _unb32(s):
    s = s.upper().replace("-", "").replace(" ", "")
    return base64.b32decode(s + "=" * ((8 - len(s) % 8) % 8))


def encode_code(pub):
    s = _b32(pub)
    return "HX-" + "-".join(s[i:i + 4] for i in range(0, len(s), 4))


def decode_code(code):
    s = str(code or "").strip().upper()
    if s.startswith("HX"):
        s = s[2:]
    raw = _unb32(s)
    if len(raw) != 32:
        raise ValueError("bad friend code")
    return raw


def inbox_topic(pub):
    return "hdx-" + hashlib.sha256(b"hyperion-chat-inbox-v1" + pub).hexdigest()[:32]


class Chat:
    def __init__(self, data_dir, profile):
        self.dir = os.path.join(data_dir, "chat"); os.makedirs(self.dir, exist_ok=True)
        self.profile = profile
        kp = os.path.join(self.dir, "identity.key")
        if os.path.exists(kp):
            self.priv = X25519PrivateKey.from_private_bytes(open(kp, "rb").read())
        else:
            self.priv = X25519PrivateKey.generate()
            with open(kp, "wb") as f:
                f.write(self.priv.private_bytes(RAW, serialization.PrivateFormat.Raw, serialization.NoEncryption()))
        self.pub = self.priv.public_key().public_bytes(RAW, PUB)
        self.code = encode_code(self.pub)
        self.path = os.path.join(self.dir, "chat.json")
        try:
            self.data = json.load(open(self.path, encoding="utf-8"))
        except Exception:
            self.data = {}
        self.data.setdefault("friends", {})    # pubhex -> {name, added, last_seen, pic?}
        self.data.setdefault("messages", {})   # pubhex -> [{id, from_me, text, ts, kind}]
        self.data.setdefault("since", int(time.time()) - 12 * 3600)
        self.data.setdefault("seen", [])
        self.lock = threading.Lock()
        self.last_error = None
        self.changed = False
        self.purge()

    def save(self):
        with self.lock:
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=1, ensure_ascii=False)
            os.replace(tmp, self.path)

    # ---- crypto
    def _key(self, peer_pub, purpose):
        shared = self.priv.exchange(X25519PublicKey.from_public_bytes(peer_pub))
        a, b = sorted([self.pub, peer_pub])
        return HKDF(algorithm=hashes.SHA256(), length=32, salt=a + b, info=b"hyperion-chat-v1-" + purpose).derive(shared)

    def _seal(self, peer_pub, obj):
        n = os.urandom(12)
        ct = AESGCM(self._key(peer_pub, b"msg")).encrypt(n, json.dumps(obj, ensure_ascii=False).encode(), self.pub + peer_pub)
        return json.dumps({"v": 1, "from": base64.b64encode(self.pub).decode(), "n": base64.b64encode(n).decode(),
                           "c": base64.b64encode(ct).decode()})

    def _open(self, env):
        sender = base64.b64decode(env["from"])
        pt = AESGCM(self._key(sender, b"msg")).decrypt(base64.b64decode(env["n"]), base64.b64decode(env["c"]), sender + self.pub)
        return sender, json.loads(pt.decode())

    # ---- relay
    def _post(self, topic, body):
        req = urllib.request.Request(RELAY + "/" + topic, data=body.encode(), method="POST", headers=dict(xc.UA))
        with xc.open_url(req, timeout=15) as r:
            r.read()

    def _send(self, peer_hex, obj):
        peer = bytes.fromhex(peer_hex)
        self._post(inbox_topic(peer), self._seal(peer, obj))

    def poll(self):
        """fetch new inbox messages; returns True if anything changed"""
        since = self.data.get("since") or (int(time.time()) - 12 * 3600)
        url = "%s/%s/json?poll=1&since=%d" % (RELAY, inbox_topic(self.pub), int(since))
        try:
            req = urllib.request.Request(url, headers=dict(xc.UA))
            with xc.open_url(req, timeout=20) as r:
                lines = r.read().decode("utf-8", "replace").splitlines()
            self.last_error = None
        except Exception as e:
            self.last_error = type(e).__name__
            return False
        changed = False
        newest = since
        for ln in lines:
            try:
                ev = json.loads(ln)
            except Exception:
                continue
            if ev.get("event") != "message":
                continue
            newest = max(newest, int(ev.get("time", 0)))
            mid = ev.get("id")
            if mid in self.data["seen"]:
                continue
            self.data["seen"] = (self.data["seen"] + [mid])[-500:]
            try:
                sender, obj = self._open(json.loads(ev.get("message", "")))
            except Exception:
                continue          # not for us / tampered / wrong key
            changed = self._handle(sender.hex(), obj) or changed
        self.data["since"] = newest
        changed = self.purge() or changed
        self.save()
        return changed

    def _handle(self, peer_hex, obj):
        kind = obj.get("t")
        ts = float(obj.get("ts") or time.time())
        fr = self.data["friends"]
        if kind == "hello":
            if peer_hex not in fr:
                fr[peer_hex] = {"name": obj.get("name") or "Friend", "added": time.time(), "last_seen": time.time(), "pending": True}
            else:
                fr[peer_hex]["name"] = obj.get("name") or fr[peer_hex].get("name")
            fr[peer_hex]["last_seen"] = time.time()
            if obj.get("reply") is not True:
                try:
                    self._send(peer_hex, {"t": "hello", "name": self.my_name(), "ts": time.time(), "reply": True})
                except Exception:
                    pass
            return True
        if peer_hex not in fr:
            fr[peer_hex] = {"name": obj.get("name") or "Friend", "added": time.time(), "pending": True}
        fr[peer_hex]["last_seen"] = time.time()
        if obj.get("name"):
            fr[peer_hex]["name"] = obj["name"]
        if kind == "presence":
            return True
        if kind == "msg":
            if time.time() - ts > TTL:
                return True
            self.data["messages"].setdefault(peer_hex, []).append({"id": obj.get("id"), "from_me": False, "text": str(obj.get("text", ""))[:2000], "ts": ts})
            return True
        return False

    def my_name(self):
        return (self.profile.data.get("name") if self.profile else None) or "Player"

    # ---- actions
    def add_friend(self, code):
        pub = decode_code(code)
        if pub == self.pub:
            raise ValueError("That is your own friend code.")
        h = pub.hex()
        self.data["friends"].setdefault(h, {"name": "Friend", "added": time.time(), "last_seen": 0})
        self.data["friends"][h].pop("pending", None)
        self.save()
        self._send(h, {"t": "hello", "name": self.my_name(), "ts": time.time()})
        return h

    def remove_friend(self, h):
        self.data["friends"].pop(h, None); self.data["messages"].pop(h, None); self.save()

    def send(self, h, text):
        text = text.strip()[:2000]
        if not text:
            return
        mid = base64.b16encode(os.urandom(6)).decode()
        ts = time.time()
        self._send(h, {"t": "msg", "id": mid, "text": text, "ts": ts, "name": self.my_name()})
        self.data["messages"].setdefault(h, []).append({"id": mid, "from_me": True, "text": text, "ts": ts})
        self.save()

    def presence(self):
        for h in list(self.data["friends"]):
            try:
                self._send(h, {"t": "presence", "name": self.my_name(), "ts": time.time()})
            except Exception:
                pass

    def online(self, h):
        return time.time() - float(self.data["friends"].get(h, {}).get("last_seen") or 0) < 150

    def purge(self):
        now = time.time(); changed = False
        for h, ms in list(self.data["messages"].items()):
            keep = [m for m in ms if now - float(m.get("ts", 0)) < TTL]
            if len(keep) != len(ms):
                self.data["messages"][h] = keep; changed = True
        return changed

    def messages(self, h):
        self.purge()
        return list(self.data["messages"].get(h, []))
