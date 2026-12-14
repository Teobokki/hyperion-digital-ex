"""HYPERION DIGITAL EX - the EX Inc. store and library. EX CONNECT installs and plays every EX app right here.
©2026 EX Inc./HYPERION DIGITAL ©2026"""
import os, sys, time, json, subprocess, webbrowser, re
from PySide6.QtCore import Qt, QObject, Signal, QTimer, QRectF, QPointF, QSize, QUrl
from PySide6.QtGui import (QShortcut, QKeySequence, QPixmap, QPainter, QColor, QLinearGradient, QFont, QIcon, QPainterPath, QBrush, QPen,
                           QDesktopServices, QFontDatabase)
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QLabel, QPushButton, QHBoxLayout, QVBoxLayout,
                               QGridLayout, QStackedWidget, QScrollArea, QFrame, QLineEdit, QProgressBar, QListWidget,
                               QListWidgetItem, QMenu, QMessageBox, QDialog, QFileDialog, QCheckBox, QComboBox, QSizePolicy, QToolButton)
import ex_connect as xc
import ex_delta as xd   # 3.9: delta self-updates
import ex_chat as xchat   # 3.9: FRIENDS / HYPERION CHAT
import ex_lang as xl   # 3.9: LANGUAGE switch
import ex_overlay as xov   # 3.9: in-game overlay

# 3.9 LANGUAGE: remember the English source of every text set on a widget, and show the translation for the current language.
_I18N = []   # (widget, kind, setter name, source)
def _xl_wrap(cls, setter, getter, kind):
    orig_set = getattr(cls, setter); orig_get = getattr(cls, getter)
    def new_set(self, text, *a, _o=orig_set, _k=kind, _s=setter, **kw):
        if isinstance(text, str):
            try:
                self.setProperty("_xl_" + _k, text)
            except Exception:
                pass
            text = xl.tr(text)
        return _o(self, text, *a, **kw)
    setattr(cls, setter, new_set)
    _I18N.append((cls, kind, setter, getter, orig_set, orig_get))

for _cls, _s, _g, _k in ((QLabel, "setText", "text", "text"), (QPushButton, "setText", "text", "text"), (QToolButton, "setText", "text", "text"),
                        (QCheckBox, "setText", "text", "text"), (QLineEdit, "setPlaceholderText", "placeholderText", "ph"),
                        (QWidget, "setToolTip", "toolTip", "tip"), (QWidget, "setWindowTitle", "windowTitle", "title")):
    _xl_wrap(_cls, _s, _g, _k)


def _xl_build_rev():
    rev = {}
    for en in xl.T:
        for c, _n in xl.LANGS:
            t = xl.word(en, c)
            if t != en:
                rev.setdefault(t, en)
    return rev


_XL_REV = _xl_build_rev()


def _xl_changes(t):
    return any(rx.match(t) for rx, _tb in xl._PH) or any(en in t for en in xl.PARTS)


def xl_retranslate():
    """apply the current language to every existing widget (no restart)"""
    for w in QApplication.allWidgets():
        for cls, kind, setter, getter, orig_set, orig_get in _I18N:
            if not isinstance(w, cls):
                continue
            if kind == "text" and isinstance(w, QComboBox):
                continue
            src = w.property("_xl_" + kind)
            try:
                cur = orig_get(w)
            except Exception:
                continue
            if src is None and isinstance(cur, str) and cur in _XL_REV:
                src = _XL_REV[cur]; w.setProperty("_xl_" + kind, src)   # already showing a translation (e.g. rebuilt while another language was active)
            if src is None:
                if isinstance(cur, str) and cur and (cur in xl.T or _xl_changes(cur)):
                    src = cur; w.setProperty("_xl_" + kind, src)   # texts set by constructors, e.g. QLabel("...")
                else:
                    continue
            try:
                orig_set(w, xl.tr(src))
            except Exception:
                pass
from ex_catalog import GAMES, APPS, UPCOMING
SOON = {a["id"]: a for a in UPCOMING}

APP_NAME = "HYPERION DIGITAL EX"
APP_VERSION = xc.APP_VERSION
PUBLISHER = "EX Inc./HYPERION DIGITAL"
COPYRIGHT = "\u00a92026 EX Inc./HYPERION DIGITAL \u00a92026"
RELEASES = "https://github.com/Teobokki/hyperion-digital-ex/releases/latest"

BG = "#0e0f0e"; BG2 = "#161816"; PANEL = "#161816"; PANEL2 = "#1f221f"; LINE = "#2c302c"
FG = "#eceeec"; MUTED = "#9a9f9a"; ACCENT = "#50af32"; GREEN = "#50af32"; GREEN2 = "#50af32"; ORANGE = "#d9a441"; RED = "#e5534b"


def res(*p):
    return os.path.join(getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__))), *p)


SVC = None          # set by Main: art comes from the remote catalog's cache first, then the store's own bundle


def art(aid, name):
    """1.1.11: art downloaded from the remote catalog (cached in %LOCALAPPDATA%) wins over the built-in copy"""
    return (SVC and SVC.art_path(aid, name)) or res("assets", "apps", aid, name)


def shots(aid):
    names = set()
    t = SVC.catalog.get(aid) if SVC else None
    if t and t.get("art"):
        names = {n for n in t["art"] if n.startswith("shot")}
    d = res("assets", "apps", aid)
    if not names and os.path.isdir(d):
        names = {f for f in os.listdir(d) if f.startswith("shot")}
    def k(n):
        try:
            return int(n[4:].split(".")[0])
        except ValueError:
            return 999
    return [art(aid, n) for n in sorted(names, key=k)] or [art(aid, "capsule.jpg")]


_PIX = {}


def pix(path):
    try:
        key = (path, os.path.getmtime(path))
    except OSError:
        key = (path, 0)
    if key not in _PIX:
        _PIX[key] = QPixmap(path)
    return _PIX[key]


def hero_pix(aid, w, h):
    """Wide hero art. Square key art (cover.jpg, e.g. FIREOUT SHINE) is drawn whole at full height on the right over a
    blurred fill of itself, so the logo is never cropped; other apps use their hero.jpg cropped to fill."""
    cv = art(aid, "cover.jpg")
    if not os.path.exists(cv):
        return cover_pix(pix(art(aid, "hero.jpg")), w, h)
    out = cover_pix(pix(art(aid, "hero_bg.jpg")), w, h)
    c = pix(cv)
    if not c.isNull():
        s = min(h, w); sc = c.scaled(s, s, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        qp = QPainter(out); qp.drawPixmap(max(0, w - s - int(w * 0.04)), (h - s) // 2, sc); qp.end()
    return out


def capsule_pix(aid, w, h, radius=0):
    """Card art. Square key art (cover.jpg) is fitted whole and centred over a blurred fill of itself (never cropped)."""
    cv = art(aid, "cover.jpg")
    if not os.path.exists(cv):
        return cover_pix(pix(art(aid, "capsule.jpg")), w, h, radius)
    c = pix(cv)
    if not c.isNull():
        bg = cover_pix(pix(art(aid, "hero_bg.jpg")), w, h); s = min(w, h)
        sc = c.scaled(s, s, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        qp = QPainter(bg); qp.drawPixmap((w - s) // 2, (h - s) // 2, sc); qp.end()
    if not radius:
        return bg
    return cover_pix(bg, w, h, radius)


def cover_pix(p, w, h, radius=0):
    """scale/crop pixmap to fill w x h"""
    if p.isNull():
        out = QPixmap(w, h); out.fill(QColor(PANEL)); return out
    s = p.scaled(w, h, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
    s = s.copy((s.width() - w) // 2, (s.height() - h) // 2, w, h)
    if not radius:
        return s
    out = QPixmap(w, h); out.fill(Qt.transparent)
    qp = QPainter(out); qp.setRenderHint(QPainter.Antialiasing)
    path = QPainterPath(); path.addRoundedRect(QRectF(0, 0, w, h), radius, radius)
    qp.setClipPath(path); qp.drawPixmap(0, 0, s); qp.end()
    return out


def spotlight_pix(aid, w, h):
    """Full-width spotlight art: hero.jpg fitted whole (nothing cropped) on a dark fill."""
    out = QPixmap(w, h); out.fill(QColor(14, 15, 14))
    hero_path = art(aid, "hero.jpg")
    p = pix(hero_path) if os.path.exists(hero_path) else QPixmap()
    if p.isNull():
        return out
    s = p.scaled(w, h, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    qp = QPainter(out); qp.setRenderHint(QPainter.SmoothPixmapTransform)
    if s.width() < w - 2:           # 3.2: compact card is wider than the art - fill the bars with a soft, dimmed blur of the same art (flat, no glow)
        tiny = cover_pix(p, max(16, w // 30), max(8, h // 30))
        qp.drawPixmap(0, 0, tiny.scaled(w, h, Qt.IgnoreAspectRatio, Qt.SmoothTransformation))
        qp.fillRect(0, 0, w, h, QColor(14, 15, 14, 110))
    qp.drawPixmap((w - s.width()) // 2, (h - s.height()) // 2, s); qp.end()
    return out


QSS = f"""
* {{ font-family: 'Segoe UI Variable Text', 'Segoe UI', 'Inter', 'Yu Gothic UI', 'Meiryo', 'Arial'; color: {FG}; }}
QMainWindow, #root {{ background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #121412, stop:0.5 #0e0f0e, stop:1 #0b0c0b); }}
QScrollArea, QScrollArea > QWidget > QWidget {{ background: transparent; border: none; }}
QScrollBar:vertical {{ background: {BG}; width: 8px; margin: 0; }}
QScrollBar::handle:vertical {{ background: #3a3f3a; border-radius: 4px; min-height: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
QScrollBar:horizontal {{ background: transparent; height: 8px; margin: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
QScrollBar::corner {{ background: transparent; }}
QScrollBar::handle:horizontal {{ background: #3a3f3a; border-radius: 5px; }}
#topbar {{ background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #1a1d1a, stop:1 #101210); border-bottom: 1px solid #232823; }}
#brand {{ font-size: 14px; font-weight: 800; letter-spacing: 1px; }}
#brandsub {{ font-size: 14px; font-weight: 300; letter-spacing: 1px; color: {ACCENT}; }}
QPushButton#nav {{ background: transparent; border: none; font-size: 12px; font-weight: 700; letter-spacing: 0px; color: {MUTED}; padding: 4px 4px; }}
QLabel#clock {{ color: #d3d7d3; font-size: 13px; font-weight: 600; letter-spacing: 1px; padding: 0 8px; background: transparent; }}
QPushButton#nav:hover {{ color: {FG}; }}
QPushButton#nav[active="true"] {{ color: {ACCENT}; border-bottom: 2px solid {ACCENT}; }}
QLineEdit {{ background: {PANEL}; border: 1px solid {LINE}; border-radius: 12px; padding: 4px 12px; font-size: 12px; color: {FG}; selection-background-color: {ACCENT}; }}
QLineEdit:focus {{ border: 1px solid {ACCENT}; }}
QPushButton {{ background: {PANEL2}; border: 1px solid {LINE}; border-radius: 12px; padding: 5px 14px; font-size: 12px; font-weight: 600; }}
QPushButton:hover {{ background: #2a2e2a; }}
QPushButton:disabled {{ color: #6f756f; }}
QPushButton#primary {{ background: {GREEN}; border: none; border-radius: 14px; font-size: 13px; font-weight: 800; letter-spacing: 1px; padding: 7px 20px; color: #0e0f0e; }}
QPushButton#primary:disabled {{ background: #2a2e2a; color: #b9beb9; }}
QPushButton#primary[mode="playing"]:disabled {{ background: #2e6b1f; color: #e4f7da; }}
QPushButton#primary:hover {{ background: #62c043; }}
QPushButton#primary[mode="update"] {{ background: {PANEL2}; border: 1px solid {GREEN}; color: {GREEN}; }}
QPushButton#primary[mode="busy"] {{ background: #2a2e2a; color: {MUTED}; }}
QPushButton#primary[mode="playing"] {{ background: #2e6b1f; color: #e4f7da; }}
QPushButton#ghost {{ background: transparent; border: 1px solid {LINE}; color: {MUTED}; }}
QPushButton#ghost:hover {{ color: {FG}; border-color: {ACCENT}; }}
QPushButton#link {{ background: transparent; border: none; color: {ACCENT}; padding: 2px; font-weight: 600; }}
QPushButton#badge {{ background: #142016; border: 1px solid #3a7f26; border-radius: 11px; padding: 2px 6px; font-size: 11px; font-weight: 700; color: #86d36a; }}
QPushButton#badge[off="true"] {{ background: #2a1717; border-color: #6b2d2d; color: #f29a9a; }}
QPushButton#update {{ background: {GREEN}; color: #0e0f0e; border: none; border-radius: 11px; padding: 2px 10px; font-size: 11px; font-weight: 700; }}
QProgressBar {{ background: #0a0b0a; border: 1px solid {LINE}; border-radius: 4px; height: 8px; text-align: center; font-size: 10px; }}
QProgressBar::chunk {{ background: {GREEN}; border-radius: 3px; }}
#h1 {{ font-size: 22px; font-weight: 800; }}
#h2 {{ font-size: 12px; font-weight: 800; letter-spacing: 2px; color: #c9cec9; padding: 2px 0; }}
#muted {{ color: {MUTED}; }}
#small {{ color: {MUTED}; font-size: 10px; }}
#card {{ background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(34,38,34,0.80), stop:1 rgba(15,17,15,0.86)); border: 2px solid rgba(255,255,255,0.07); border-radius: 8px; }}
#card:hover {{ background: #1d211d; border: 2px solid #ffffff; }}
#panel {{ background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(38,42,38,0.72), stop:1 rgba(16,18,16,0.78)); border: 1px solid rgba(255,255,255,0.09); border-radius: 8px; }}
#infobox {{ background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 rgba(255,255,255,0.06), stop:1 rgba(255,255,255,0.015)); border: 1px solid rgba(255,255,255,0.10); border-radius: 6px; }}
QListWidget {{ background: {BG2}; border: none; outline: none; }}
QListWidget::item {{ padding: 3px 6px; font-size: 12px; border-radius: 4px; color: {MUTED}; }}
QListWidget::item:selected {{ background: #252a25; color: {FG}; }}
QListWidget::item:hover {{ background: #1c201c; color: {FG}; }}
#footer {{ background: #0a0b0a; border-top: 1px solid {LINE}; }}
QCheckBox, QComboBox {{ font-size: 12px; }}
QComboBox {{ background: {PANEL}; border: 1px solid {LINE}; border-radius: 5px; padding: 4px 8px; }}
QComboBox QAbstractItemView {{ background: {PANEL}; selection-background-color: #252a25; }}
QMessageBox {{ background: {PANEL}; }}
QToolTip {{ background: {PANEL2}; color: {FG}; border: 1px solid {LINE}; }}
"""


class Bridge(QObject):
    event = Signal(str, str)


class ClickLabel(QLabel):
    clicked = Signal()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit()


def fit(b):
    """never let a top-bar button shrink below its text (no clipped labels)"""
    b.ensurePolished(); b.setMinimumWidth(b.sizeHint().width())


def lbl(text, name=None, wrap=False):
    l = QLabel(text)
    if name:
        l.setObjectName(name)
    l.setWordWrap(wrap)
    return l


# ---------------------------------------------------------------- action bar (Install / Play / Update / progress)
class ActionBar(QWidget):
    def __init__(self, ui, aid, big=True, uninstall=True, editions=False):
        super().__init__()
        self.ui, self.svc, self.aid = ui, ui.svc, aid; self.allow_uninst = uninstall; self.editions = editions
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(3)
        row = QHBoxLayout(); row.setSpacing(6)
        self.main = QPushButton("INSTALL"); self.main.setObjectName("primary"); self.main.setCursor(Qt.PointingHandCursor)
        self.main.setMinimumWidth((240 if editions else 150) if big else 110); self.main.clicked.connect(self.on_main)
        self.port = QPushButton("Get Portable"); self.port.setObjectName("ghost"); self.port.setCursor(Qt.PointingHandCursor)
        self.port.setMinimumWidth((210 if editions else 150) if big else 110); self.port.clicked.connect(self.on_portable)
        self.pause = QPushButton("Pause"); self.pause.setObjectName("ghost"); self.pause.clicked.connect(self.on_pause)
        self.cancel = QPushButton("Cancel"); self.cancel.setObjectName("ghost"); self.cancel.clicked.connect(lambda: self.svc.cancel(self.aid))
        self.uninst = QPushButton("Uninstall"); self.uninst.setObjectName("ghost"); self.uninst.clicked.connect(self.on_uninstall)
        row.addWidget(self.main); row.addWidget(self.port); row.addWidget(self.pause); row.addWidget(self.cancel); row.addStretch(1); row.addWidget(self.uninst)
        v.addLayout(row)
        self.bar = QProgressBar(); self.bar.setRange(0, 1000); self.bar.setTextVisible(False); self.bar.setFixedHeight(8)
        self.info = lbl("", "small", True)
        v.addWidget(self.bar); v.addWidget(self.info)
        self.refresh()

    def refresh(self):
        st = self.svc.status(self.aid); j = self.svc.job_for(self.aid); inf = self.svc.installed.get(self.aid)
        latest = self.svc.latest_version(self.aid)
        text = {"install": "INSTALL", "play": self.svc.row_of(self.aid).get("launch", "PLAY"), "update": "UPDATE", "playing": "PLAYING", "queued": "QUEUED",
                "downloading": "DOWNLOADING", "paused": "RESUME", "verifying": "VERIFYING", "installing": "INSTALLING", "error": "RETRY"}[st]
        mode = {"update": "update", "playing": "playing", "queued": "busy", "downloading": "busy", "verifying": "busy", "installing": "busy"}.get(st, "")
        if st == "update":
            text = "UPDATE TO %s" % latest
        if self.editions and self.svc.has_portable(self.aid) and st == "install":
            text = "INSTALL DESKTOP  v%s" % latest
        self.main.setText(("\u25B6  " if st == "play" else ("\u2B06  " if st == "update" else "")) + text)
        if self.main.property("mode") != mode:
            self.main.setProperty("mode", mode); self.main.style().unpolish(self.main); self.main.style().polish(self.main)
        self.main.setEnabled(st not in ("queued", "downloading", "verifying", "installing", "playing"))
        active = st in ("queued", "downloading", "paused", "verifying", "installing", "error")
        self.pause.setVisible(st in ("queued", "downloading")); self.cancel.setVisible(st in ("queued", "downloading", "paused", "error"))
        self.uninst.setVisible(self.allow_uninst and bool(inf) and not active and st != "playing")
        have_p = self.editions and self.svc.has_portable(self.aid)
        self.port.setVisible(bool(have_p))
        self.port.setText("GET PORTABLE  v%s" % latest)
        self.port.setEnabled(bool(have_p) and not self.svc.job_for(self.aid) and st not in ("playing",))
        self.bar.setVisible(active)
        if j:
            self.bar.setValue(int(j.fraction * 1000))
            if st == "installing":
                self.bar.setRange(0, 0)
            else:
                self.bar.setRange(0, 1000)
            self.info.setText(job_text(j))
        elif st == "playing":
            self.info.setText("EX CONNECT: running %s · this session %s" % (self.svc.catalog[self.aid]["name"], xc.human_time(time.time() - self.svc.running[self.aid][1])))
        elif inf:
            if st == "update":
                old = self.svc.outdated_copies(self.aid)
                copies = ", ".join("%s %s" % ("Portable" if k == "portable" else "Installed", v or "?") for k, _e, v in old)
                self.info.setText("Update available: %s  ·  you have %s  ·  EX CONNECT updates every copy" % (latest, copies))
                self.info.setStyleSheet("color:%s;font-weight:700" % ACCENT)
            else:
                self.info.setStyleSheet("")
                self.info.setText("Installed %s (%s)  ·  Up to date  ·  Play time %s" % (inf["version"], inf["source"], xc.human_time(self.svc.playtime(self.aid))))
        else:
            self.info.setText("Free  ·  %s download  ·  Version %s  ·  installs with EX CONNECT" % (self.svc.size_text(self.aid), latest))

    def on_main(self):
        st = self.svc.status(self.aid)
        if st == "install":
            self.svc.install(self.aid)
        elif st == "update":
            self.svc.install(self.aid, update=True)
        elif st == "play":
            try:
                self.svc.play(self.aid)
            except Exception as e:
                QMessageBox.warning(self, APP_NAME, "Could not start %s:\n%s" % (self.svc.catalog[self.aid]["name"], e))
        elif st in ("paused", "error"):
            self.svc.resume(self.aid)
        self.ui.refresh_all()

    def on_portable(self):
        self.svc.install_portable(self.aid)
        self.ui.refresh_all()

    def on_pause(self):
        self.svc.pause(self.aid)

    def on_uninstall(self):
        a = self.svc.catalog[self.aid]; inf = self.svc.installed.get(self.aid) or {}
        if QMessageBox.question(self, APP_NAME, "Uninstall %s?\n\n%s" % (a["name"], inf.get("exe", ""))) == QMessageBox.Yes:
            self.svc.uninstall(self.aid)


def job_text(j):
    if j.state == "downloading":
        t = "%s of %s" % (xc.human(j.done), xc.human(j.total) if j.total else "?")
        if j.speed > 0:
            t += "  ·  %s/s" % xc.human(j.speed)
            if j.total:
                t += "  ·  %s left" % xc.human_time((j.total - j.done) / max(j.speed, 1))
        if j.error:
            t += "  ·  " + j.error
        return "Downloading %s  ·  %d%%  ·  %s" % (j.name, int(j.fraction * 100), t)
    if j.state == "paused":
        return "Paused at %d%% (%s of %s). Resumes from where it stopped, even after a restart." % (int(j.fraction * 100), xc.human(j.done), xc.human(j.total))
    if j.state == "queued":
        return "Queued: %s (%d%% already downloaded)" % (j.name, int(j.fraction * 100))
    if j.state == "verifying":
        return "Verifying SHA-256 of %s…" % j.name
    if j.state == "installing":
        if j.kind == "portable":
            return "Saving portable to Downloads…  " + getattr(j, "verified", "")
        return "Installing silently with EX CONNECT…  " + getattr(j, "verified", "")
    if j.state == "error":
        return "Error: " + j.error
    return j.state


# ---------------------------------------------------------------- hero carousel
class Hero(QWidget):
    open_app = Signal(str)

    def __init__(self, ui, ids):
        super().__init__()
        self.ui, self.ids, self.i, self.prev, self.t = ui, ids, 0, None, 1.0
        self.setFixedHeight(400); self.setCursor(Qt.PointingHandCursor)
        self.timer = QTimer(self, interval=6500, timeout=lambda: self.go(self.i + 1)); self.timer.start()
        self.anim = QTimer(self, interval=16, timeout=self._tick)
        self.btn = QPushButton("View in store", self); self.btn.setObjectName("primary"); self.btn.clicked.connect(lambda: self.open_app.emit(self.ids[self.i]))
        self.l = QPushButton("\u2039", self); self.r = QPushButton("\u203A", self)
        for b, d in ((self.l, -1), (self.r, 1)):
            b.setFixedSize(40, 64); b.setStyleSheet("QPushButton{background:rgba(0,0,0,0.35);border:none;font-size:30px;border-radius:6px} QPushButton:hover{background:rgba(80,175,50,0.60)}")
            b.clicked.connect(lambda _=False, d=d: self.go(self.i + d))
            b.setVisible(len(ids) > 1)
        if len(ids) <= 1:
            self.timer.stop()

    def go(self, n):
        if len(self.ids) <= 1:
            return
        self.prev = self.i; self.i = n % len(self.ids); self.t = 0.0; self.anim.start(); self.timer.start()

    def _tick(self):
        self.t = min(1.0, self.t + 0.06); self.update()
        if self.t >= 1:
            self.anim.stop()

    def resizeEvent(self, e):
        self.btn.move(56, 312); self.l.move(8, self.height() // 2 - 32); self.r.move(self.width() - 48, self.height() // 2 - 32)

    def mousePressEvent(self, e):
        w = self.width(); n = len(self.ids)
        x0 = w / 2 - n * 11
        if e.position().y() > self.height() - 30:
            k = int((e.position().x() - x0) // 22)
            if 0 <= k < n:
                return self.go(k)
        self.open_app.emit(self.ids[self.i])

    def paintEvent(self, e):
        qp = QPainter(self); qp.setRenderHint(QPainter.Antialiasing); qp.setRenderHint(QPainter.SmoothPixmapTransform)
        w, h = self.width(), self.height()
        path = QPainterPath(); path.addRoundedRect(QRectF(0, 0, w, h), 10, 10); qp.setClipPath(path)
        def draw(aid, op):
            qp.setOpacity(op); qp.drawPixmap(0, 0, hero_pix(aid, w, h))
        if self.prev is not None and self.t < 1:
            draw(self.ids[self.prev], 1.0)
        draw(self.ids[self.i], self.t if self.prev is not None else 1.0)
        qp.setOpacity(1)
        g = QLinearGradient(0, 0, w * 0.75, 0); g.setColorAt(0, QColor(14, 15, 14, 235)); g.setColorAt(0.55, QColor(14, 15, 14, 120)); g.setColorAt(1, QColor(14, 15, 14, 0))
        qp.fillRect(0, 0, w, h, g)
        g2 = QLinearGradient(0, h * 0.6, 0, h); g2.setColorAt(0, QColor(0, 0, 0, 0)); g2.setColorAt(1, QColor(0, 0, 0, 160)); qp.fillRect(0, 0, w, h, g2)
        a = self.ui.svc.catalog[self.ids[self.i]]
        qp.drawPixmap(56, 52, pix(art(a["id"], "icon.png")).scaled(72, 72, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        qp.setPen(QColor(ACCENT)); f = QFont("Segoe UI", 9); f.setBold(True); f.setLetterSpacing(QFont.AbsoluteSpacing, 2); qp.setFont(f)
        qp.drawText(56, 148, ("FEATURED  ·  " + a["category"]).upper())
        qp.setPen(QColor(FG)); f = QFont("Segoe UI", 30); f.setWeight(QFont.Black); qp.setFont(f)
        qp.drawText(54, 196, a["name"])
        f = QFont("Segoe UI", 12); qp.setFont(f); qp.setPen(QColor("#d3d7d3"))
        qp.drawText(QRectF(56, 212, min(560, w - 120), 70), Qt.TextWordWrap, a["tagline"])
        st = self.ui.svc.status(a["id"])
        qp.setPen(QColor("#86d36a" if st in ("play", "playing") else MUTED)); f = QFont("Segoe UI", 10); f.setBold(True); qp.setFont(f)
        qp.drawText(56, 292, {"play": "IN YOUR LIBRARY", "playing": "PLAYING NOW", "update": "UPDATE AVAILABLE"}.get(st, "FREE  ·  v" + self.ui.svc.latest_version(a["id"])))
        n = len(self.ids); x0 = w / 2 - n * 11
        for k in (range(n) if n > 1 else []):
            qp.setBrush(QColor(ACCENT) if k == self.i else QColor(255, 255, 255, 90)); qp.setPen(Qt.NoPen)
            qp.drawRoundedRect(QRectF(x0 + k * 22, h - 18, 16 if k == self.i else 10, 6), 3, 3)


class Banner(QWidget):
    """Featured & Recommended card 1: EX Inc.'s promo banner, shown whole (3:2, letterboxed, no overlays)."""
    clicked = Signal()

    def __init__(self):
        super().__init__()
        self.img = QPixmap(res("assets", "featured_banner_user.jpg")); self.bg = QPixmap(res("assets", "featured_banner_bg.jpg"))
        self.setCursor(Qt.PointingHandCursor); self.setToolTip("Browse games")
        self.setMinimumHeight(220); self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed); self.hover = False

    def resizeEvent(self, e):
        h = int(min(400, max(300, self.width() * 0.28)))   # 3.9: large PS/MS Store-style hero banner
        if self.height() != h:
            self.setFixedHeight(h)

    def enterEvent(self, e):
        self.hover = True; self.update()

    def leaveEvent(self, e):
        self.hover = False; self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit()

    def paintEvent(self, e):
        qp = QPainter(self); qp.setRenderHint(QPainter.Antialiasing); qp.setRenderHint(QPainter.SmoothPixmapTransform)
        w, h = self.width(), self.height()
        path = QPainterPath(); path.addRoundedRect(QRectF(0, 0, w, h), 10, 10); qp.setClipPath(path)
        qp.drawPixmap(0, 0, cover_pix(self.bg, w, h))
        ih = h; iw = int(ih * self.img.width() / max(1, self.img.height()))
        if iw > w:
            iw = w; ih = int(iw * self.img.height() / self.img.width())
        x, y = (w - iw) // 2, (h - ih) // 2
        qp.drawPixmap(QRectF(x, y, iw, ih), self.img, QRectF(self.img.rect()))
        qp.setClipping(False)
        qp.setPen(QPen(QColor(ACCENT if self.hover else LINE), 2)); qp.setBrush(Qt.NoBrush)
        qp.drawRoundedRect(QRectF(1, 1, w - 2, h - 2), 10, 10)


class DreamVineCard(QFrame):
    """Featured game card (DREAM VINE, PIKNOTT CELESTIKA): store art, name, tagline, latest version and Install/Play/Update."""
    clicked = Signal(str)

    def __init__(self, ui, aid="dream-vine"):
        super().__init__()
        self.ui, self.aid = ui, aid; a = ui.svc.catalog[aid]
        self.img = pix(art(aid, "hero.jpg"))
        self.setCursor(Qt.PointingHandCursor); self.setToolTip("Open %s in the store" % a["name"]); self.hover = False
        modern_shadow(self, 30, 8, 150)   # 3.9 visual refresh
        v = QVBoxLayout(self); v.setContentsMargins(32, 14, 32, 14); v.setSpacing(4); v.addStretch(1)
        k = lbl("FEATURED  \u00b7  " + a["category"].upper()); k.setStyleSheet("background:transparent;color:%s;font-weight:800;letter-spacing:2px;font-size:11px" % ACCENT); v.addWidget(k)
        t = lbl(a["name"]); t.setStyleSheet("background:transparent;font-size:28px;font-weight:900;color:%s" % FG); v.addWidget(t)
        d = lbl(a["tagline"], None, True); d.setMaximumWidth(560); d.setStyleSheet("background:transparent;color:#e2e5e2;font-size:12px"); v.addWidget(d)
        self.ver = lbl(""); self.ver.setStyleSheet("background:transparent;color:%s;font-weight:700;font-size:10px" % MUTED); v.addWidget(self.ver)
        self.bar = ActionBar(ui, aid, uninstall=False); self.bar.setMaximumWidth(520); self.bar.setStyleSheet("QLabel{background:transparent}")  # keep the app-wide #primary (Library) button style
        v.addWidget(self.bar)
        self.refresh()

    def refresh(self):
        self.ver.setText("LATEST VERSION  v%s  \u00b7  %s" % (self.ui.svc.latest_version(self.aid), self.ui.svc.catalog[self.aid]["genre"]))
        self.bar.refresh()

    def enterEvent(self, e):
        self.hover = True; self.update()

    def leaveEvent(self, e):
        self.hover = False; self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit(self.aid)

    def paintEvent(self, e):
        qp = QPainter(self); qp.setRenderHint(QPainter.Antialiasing); qp.setRenderHint(QPainter.SmoothPixmapTransform)
        w, h = self.width(), self.height()
        path = QPainterPath(); path.addRoundedRect(QRectF(0, 0, w, h), 10, 10); qp.setClipPath(path)
        if self.hover:   # 3.9 visual refresh: subtle hover zoom
            zw, zh = int(w * 1.03), int(h * 1.03); qp.drawPixmap(int((w - zw) / 2), int((h - zh) / 2), hero_pix(self.aid, zw, zh))
        else:
            qp.drawPixmap(0, 0, hero_pix(self.aid, w, h))
        g = QLinearGradient(0, 0, w * 0.8, 0); g.setColorAt(0, QColor(14, 15, 14, 235)); g.setColorAt(0.6, QColor(14, 15, 14, 140)); g.setColorAt(1, QColor(14, 15, 14, 0))
        qp.fillRect(0, 0, w, h, g)
        qp.setClipping(False)
        qp.setPen(QPen(QColor(ACCENT if self.hover else LINE), 2)); qp.setBrush(Qt.NoBrush)
        qp.drawRoundedRect(QRectF(1, 1, w - 2, h - 2), 10, 10)


FEATURED_IDS = ("age-of-chics",)
LIBRARY_PINNED_IDS = ("age-of-chics",)  # offline/fallback Library pin; live order prefers catalog library_pinned via svc.library_pinned()
FEATURED_BANNER = False


class HalfFeaturedCard(QFrame):
    """One clickable half of a split Featured & Recommended card."""
    clicked = Signal(str)

    def __init__(self, ui, aid):
        super().__init__()
        self.ui, self.aid = ui, aid
        a = ui.svc.catalog.get(aid) or {}
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip("Open %s in the store" % a.get("name", aid))
        self.hover = False
        v = QVBoxLayout(self); v.setContentsMargins(18, 12, 16, 12); v.setSpacing(3); v.addStretch(1)
        k = lbl("FEATURED  \u00b7  " + (a.get("category") or "Games").upper())
        k.setStyleSheet("background:transparent;color:%s;font-weight:800;letter-spacing:2px;font-size:10px" % ACCENT); v.addWidget(k)
        t = lbl(a.get("name") or aid); t.setStyleSheet("background:transparent;font-size:20px;font-weight:900;color:%s" % FG); t.setWordWrap(True); v.addWidget(t)
        d = lbl(a.get("tagline") or "", None, True); d.setWordWrap(True)
        d.setStyleSheet("background:transparent;color:#e2e5e2;font-size:12px"); v.addWidget(d)
        self.ver = lbl(""); self.ver.setStyleSheet("background:transparent;color:%s;font-weight:700;font-size:10px" % MUTED); v.addWidget(self.ver)
        self.bar = ActionBar(ui, aid, uninstall=False)
        self.bar.setStyleSheet("QLabel{background:transparent}")
        v.addWidget(self.bar)
        self.refresh()

    def refresh(self):
        if self.aid not in self.ui.svc.catalog:
            return
        self.ver.setText("LATEST VERSION  v%s  \u00b7  %s" % (self.ui.svc.latest_version(self.aid), self.ui.svc.catalog[self.aid]["genre"]))
        self.bar.refresh()

    def enterEvent(self, e):
        self.hover = True; self.update()

    def leaveEvent(self, e):
        self.hover = False; self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit(self.aid)

    def paintEvent(self, e):
        qp = QPainter(self); qp.setRenderHint(QPainter.Antialiasing); qp.setRenderHint(QPainter.SmoothPixmapTransform)
        w, h = self.width(), self.height()
        qp.drawPixmap(0, 0, hero_pix(self.aid, w, h) if self.aid in self.ui.svc.catalog else QPixmap(w, h))
        g = QLinearGradient(0, 0, w * 0.85, 0)
        g.setColorAt(0, QColor(14, 15, 14, 235)); g.setColorAt(0.7, QColor(14, 15, 14, 140)); g.setColorAt(1, QColor(14, 15, 14, 0))
        qp.fillRect(0, 0, w, h, g)
        if self.hover:
            qp.fillRect(0, 0, w, h, QColor(255, 255, 255, 16))


class SplitFeaturedCard(QWidget):
    """Featured & Recommended as two side-by-side halves (each opens its own product page)."""
    clicked = Signal(str)

    def __init__(self, ui, left_id, right_id):
        super().__init__()
        self.ui = ui
        self.left = HalfFeaturedCard(ui, left_id)
        self.right = HalfFeaturedCard(ui, right_id)
        self.games = [self.left, self.right]
        for g in self.games:
            g.clicked.connect(self.clicked)
        row = QHBoxLayout(self); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(0)
        row.addWidget(self.left, 1)
        div = QFrame(); div.setFixedWidth(2); div.setStyleSheet("background:%s;" % ACCENT)
        row.addWidget(div)
        row.addWidget(self.right, 1)

    def refresh(self):
        self.left.refresh(); self.right.refresh()

    def paintEvent(self, e):
        qp = QPainter(self); qp.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        path = QPainterPath(); path.addRoundedRect(QRectF(0, 0, w, h), 10, 10)
        # clip children visually with a rounded outline
        qp.setPen(QPen(QColor(LINE), 2)); qp.setBrush(Qt.NoBrush)
        qp.drawRoundedRect(QRectF(1, 1, w - 2, h - 2), 10, 10)


class FeaturedCarousel(QWidget):
    """Featured & Recommended: a list of 2 titles renders as a split card (left / right, each clickable). A single id (or a legacy string) is one full-width card. 3+ ids keep the rotating carousel."""

    def __init__(self, ui, banner):
        super().__init__()
        self.ui = ui
        self.banner = banner
        ids = list(ui.svc.featured())
        self.split = None
        self.games = []
        self.stack = QStackedWidget()
        if len(ids) == 2:
            self.split = SplitFeaturedCard(ui, ids[0], ids[1])
            self.split.clicked.connect(ui.open_product)
            self.games = self.split.games
            self.stack.addWidget(self.split)
            self.dv = self.split.left
        else:
            self.games = [DreamVineCard(ui, aid) for aid in ids]
            self.dv = self.games[0] if self.games else None
            for g in self.games:
                g.clicked.connect(ui.open_product)
                self.stack.addWidget(g)
        if FEATURED_BANNER:
            self.stack.addWidget(banner)
        else:
            banner.setParent(self); banner.hide()
        self.stack.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(4); v.addWidget(self.stack)
        row = QHBoxLayout(); row.setSpacing(6); row.addStretch(1)
        self.l = QPushButton("\u2039"); self.r = QPushButton("\u203A"); self.dots = []
        for b, d in ((self.l, -1), (self.r, 1)):
            b.setFixedSize(30, 22); b.setCursor(Qt.PointingHandCursor)
            b.setStyleSheet("QPushButton{background:rgba(255,255,255,0.08);border:none;font-size:20px;border-radius:5px;padding:0} QPushButton:hover{background:rgba(80,175,50,0.60)}")
            b.clicked.connect(lambda _=False, d=d: self.go(self.stack.currentIndex() + d))
        row.addWidget(self.l)
        for k in range(self.stack.count()):
            dt = QPushButton(); dt.setCursor(Qt.PointingHandCursor); dt.clicked.connect(lambda _=False, k=k: self.go(k)); self.dots.append(dt); row.addWidget(dt)
        row.addWidget(self.r)
        self.paused = False; self.pp = QPushButton("\u23F8"); self.pp.setToolTip("Pause rotation"); self.pp.setFixedSize(22, 22); self.pp.setCursor(Qt.PointingHandCursor)
        self.pp.setStyleSheet("QPushButton{background:rgba(255,255,255,0.08);border:none;font-size:13px;border-radius:5px;padding:0} QPushButton:hover{background:rgba(80,175,50,0.60)}")
        self.pp.clicked.connect(self.toggle); row.addWidget(self.pp); row.addStretch(1); v.addLayout(row)
        self.timer = QTimer(self, interval=8000, timeout=lambda: self.go(self.stack.currentIndex() + 1)); self.timer.start()
        if self.stack.count() <= 1:      # a single card (including a split of two titles): no arrows, dots, pause or rotation
            self.paused = True; self.timer.stop()
            for w in [self.l, self.r, self.pp] + self.dots:
                w.hide()
        self.go(0)

    def resizeEvent(self, e):
        h = int(min(400, max(300, self.width() * 0.28)))   # 3.9: large PS/MS Store-style hero banner
        self.stack.setFixedHeight(h); self.banner.setFixedHeight(h)
        for g in self.games:
            g.setFixedHeight(h)
        if self.split:
            self.split.setFixedHeight(h)

    def go(self, n):
        if self.stack.count() == 0:
            return
        n %= self.stack.count(); self.stack.setCurrentIndex(n)
        if not getattr(self, "paused", False):
            self.timer.start()
        for k, dt in enumerate(self.dots):
            dt.setFixedSize(22 if k == n else 10, 8)
            dt.setStyleSheet("QPushButton{background:%s;border:none;border-radius:4px;padding:0}" % (ACCENT if k == n else "rgba(255,255,255,0.35)"))

    def toggle(self):
        self.paused = not self.paused
        if self.paused:
            self.timer.stop()
        else:
            self.timer.start()
        self.pp.setText("\u25B6" if self.paused else "\u23F8"); self.pp.setToolTip("Resume rotation" if self.paused else "Pause rotation")

    def refresh(self):
        for g in self.games:
            g.refresh()


# ---------------------------------------------------------------- upcoming games
def fit_pix(p, w, h, radius=0, bg=None):
    """scale pixmap to fit inside w x h (letterboxed, nothing cropped)"""
    out = QPixmap(w, h); out.fill(Qt.transparent)
    qp = QPainter(out); qp.setRenderHint(QPainter.Antialiasing); qp.setRenderHint(QPainter.SmoothPixmapTransform)
    path = QPainterPath(); path.addRoundedRect(QRectF(0, 0, w, h), radius, radius); qp.setClipPath(path)
    qp.fillRect(0, 0, w, h, QColor(bg or "#080908"))
    if not p.isNull():
        s = p.scaled(w, h, Qt.KeepAspectRatio, Qt.SmoothTransformation); qp.drawPixmap((w - s.width()) // 2, (h - s.height()) // 2, s)
    qp.end()
    return out


def soon_cover(aid):
    return pix(res("assets", SOON[aid]["cover"]))


def soon_tag(aid):
    t = lbl(SOON[aid].get("status", "COMING SOON")); t.setStyleSheet("background:%s;color:#0e0f0e;font-weight:900;font-size:10px;border-radius:3px;padding:2px 8px" % ORANGE)
    t.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed); t.ensurePolished(); t.setMinimumWidth(t.sizeHint().width() + 4)
    return t


class SoonCard(QFrame):
    """Store card for an upcoming (not installable) game."""
    clicked = Signal(str)

    def __init__(self, ui, aid, w=216):
        super().__init__()
        self.ui, self.aid = ui, aid; a = SOON[aid]
        self.setObjectName("card"); self.setCursor(Qt.PointingHandCursor); self.setFixedWidth(w)
        modern_shadow(self)   # 3.9 visual refresh
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 6); v.setSpacing(3)
        img = QLabel(); img.setPixmap(fit_pix(soon_cover(aid), w - 2, int((w - 2) * 0.5625), 7)); v.addWidget(img)
        col = QVBoxLayout(); col.setContentsMargins(8, 0, 8, 0); col.setSpacing(1)
        t = lbl(a["name"]); t.setStyleSheet("font-weight:800;font-size:12px;background:transparent"); col.addWidget(t)
        g = lbl(a["genre"], "small"); g.setStyleSheet("background:transparent"); col.addWidget(g)
        v.addLayout(col)
        row = QHBoxLayout(); row.setContentsMargins(8, 0, 8, 0); row.addWidget(soon_tag(aid)); row.addStretch(1); v.addLayout(row)

    def refresh(self):
        pass

    def mousePressEvent(self, e):
        self.clicked.emit(self.aid)


class SoonPage(QWidget):
    """Store page for an upcoming game: cover (uncropped), name, status tag, publisher, description."""
    def __init__(self, ui):
        super().__init__()
        self.ui = ui; self.aid = None
        self.inner = QWidget(); self.v = QVBoxLayout(self.inner); self.v.setContentsMargins(36, 20, 36, 30); self.v.setSpacing(14)
        lay = QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.addWidget(scroll(self.inner))

    def show_app(self, aid):
        self.aid = aid; clear_layout(self.v)
        back = QPushButton("\u2039  Store"); back.setObjectName("ghost"); back.setFixedWidth(110); back.clicked.connect(lambda: self.ui.go("store")); self.v.addWidget(back)
        soon_panel(self.ui, aid, self.v); self.v.addStretch(1)

    def refresh(self):
        pass


def soon_panel(ui, aid, v):
        """Store-page layout for an upcoming game (full uncropped cover + details)."""
        a = SOON[aid]
        row = QHBoxLayout(); row.setSpacing(28)
        cov = QLabel(); cov.setPixmap(fit_pix(soon_cover(aid), 460, 460, 10)); row.addWidget(cov, 0, Qt.AlignTop)
        col = QVBoxLayout(); col.setSpacing(10)
        col.addWidget(soon_tag(aid))
        t = lbl(a["name"], None, True); t.setStyleSheet("font-size:34px;font-weight:900"); col.addWidget(t)
        g = lbl(a["category"] + "  \u00b7  " + a["genre"], "small"); g.setStyleSheet("color:%s" % ACCENT); col.addWidget(g)
        col.addWidget(lbl("Publisher: %s\nDeveloper: %s\nRelease date: %s" % (a["publisher"], a["developer"], a.get("release", "To be announced")), "muted"))
        d = lbl(a["tagline"], None, True); d.setStyleSheet("font-size:15px;color:#e2e5e2"); col.addWidget(d)
        ab = lbl(a["about"], "muted", True); ab.setMaximumWidth(640); col.addWidget(ab)
        br = QHBoxLayout()
        br.addWidget(lbl("Not available to download yet.", "small")); br.addStretch(1); col.addLayout(br)
        col.addStretch(1); row.addLayout(col, 1); v.addLayout(row)




def modern_shadow(w, blur=22, dy=6, alpha=150):
    """3.9 visual refresh: soft drop shadow for cards and panels"""
    try:
        from PySide6.QtWidgets import QGraphicsDropShadowEffect
        eff = QGraphicsDropShadowEffect(w); eff.setBlurRadius(blur); eff.setOffset(0, dy); eff.setColor(QColor(0, 0, 0, alpha)); w.setGraphicsEffect(eff)
    except Exception:
        pass


class Card(QFrame):
    clicked = Signal(str)

    def __init__(self, ui, aid, w=216, square=False):
        super().__init__()
        self.ui, self.aid = ui, aid; a = ui.svc.catalog[aid]
        if square:
            w = 176
        self.setObjectName("card"); self.setCursor(Qt.PointingHandCursor); self.setFixedWidth(w)
        modern_shadow(self)   # 3.9 visual refresh
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 6); v.setSpacing(3)
        img = QLabel()
        if square:   # 3.9 store shelves: square tile, title + genre under it
            img.setPixmap(square_pix(aid, w - 2)); img.setAlignment(Qt.AlignCenter)
        else:
            img.setPixmap(capsule_pix(aid, w - 2, int((w - 2) * 0.5625), 7))
        v.addWidget(img)
        row = QHBoxLayout(); row.setContentsMargins(8, 0, 8, 0); row.setSpacing(6)
        ic = QLabel(); ic.setPixmap(pix(art(aid, "icon.png")).scaled(26, 26, Qt.KeepAspectRatio, Qt.SmoothTransformation)); row.addWidget(ic)
        col = QVBoxLayout(); col.setSpacing(0)
        t = lbl(a["name"]); t.setStyleSheet("font-weight:800;font-size:12px;background:transparent"); col.addWidget(t)
        g = lbl(a["genre"], "small"); g.setStyleSheet("background:transparent"); col.addWidget(g)
        row.addLayout(col, 1)
        if ui.svc.is_new(aid):
            nb = lbl("NEW"); nb.setStyleSheet("background:%s;color:#0e0f0e;font-weight:900;font-size:9px;border-radius:7px;padding:1px 7px" % GREEN); row.addWidget(nb, 0, Qt.AlignTop)
        v.addLayout(row)
        self.status = lbl("", "small"); self.status.setContentsMargins(8, 0, 8, 0); v.addWidget(self.status)
        self.refresh()

    def refresh(self):
        s = self.ui.svc.status(self.aid)
        txt = {"install": "Free  ·  %s" % self.ui.svc.size_text(self.aid), "play": "\u2714 In library  ·  v%s" % (self.ui.svc.installed.get(self.aid) or {}).get("version", ""),
               "update": "\u2B06 Update to v%s" % self.ui.svc.latest_version(self.aid), "playing": "\u25B6 Playing now"}.get(s)
        if not txt:
            j = self.ui.svc.job_for(self.aid); txt = "%s %d%%" % (s.capitalize(), int(j.fraction * 100)) if j else s
        col = {"play": "#86d36a", "playing": "#86d36a", "update": ACCENT}.get(s, MUTED if s == "install" else ORANGE)
        self.status.setText(txt); self.status.setStyleSheet("background:transparent;color:%s;font-weight:600" % col)

    def mousePressEvent(self, e):
        self.clicked.emit(self.aid)


def book_pix(aid, side, w, h, radius=6):
    """1.1.12: portrait book art (front/back cover) drawn whole in book proportions"""
    row = SVC.row_of(aid) if SVC else {}
    name = row.get(side) or ("book_%s.jpg" % side)
    p = art(aid, name)
    if not os.path.exists(p):
        return capsule_pix(aid, w, h, radius)
    return cover_pix(pix(p), w, h, radius)


class BookCard(QFrame):
    """1.1.12: store card in book proportions (front cover, 2:3) for portrait rows such as EBOOKS"""
    clicked = Signal(str)

    def __init__(self, ui, aid, w=148):
        super().__init__()
        self.ui, self.aid = ui, aid; a = ui.svc.catalog[aid]
        self.setObjectName("card"); self.setCursor(Qt.PointingHandCursor); self.setFixedWidth(w)
        modern_shadow(self)   # 3.9 visual refresh
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 6); v.setSpacing(3)
        img = QLabel(); img.setPixmap(book_pix(aid, "front", w - 2, int((w - 2) * 1.5), 7)); v.addWidget(img)
        col = QVBoxLayout(); col.setContentsMargins(8, 0, 8, 0); col.setSpacing(0)
        t = lbl(a["name"], None, True); t.setStyleSheet("font-weight:800;font-size:11px;background:transparent"); col.addWidget(t)
        g = lbl(a["genre"], "small", True); g.setStyleSheet("background:transparent"); col.addWidget(g)
        if ui.svc.is_new(aid):
            nb = lbl("NEW"); nb.setStyleSheet("background:%s;color:#0e0f0e;font-weight:900;font-size:9px;border-radius:7px;padding:1px 7px" % GREEN)
            nb.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed); col.addWidget(nb)
        v.addLayout(col)
        self.status = lbl("", "small"); self.status.setContentsMargins(8, 0, 8, 0); v.addWidget(self.status)
        self.refresh()

    def refresh(self):
        Card.refresh(self)

    def mousePressEvent(self, e):
        self.clicked.emit(self.aid)


class RecCard(QFrame):
    """Wide recommended card: cover art, screenshots, tagline and status."""
    clicked = Signal(str)

    def __init__(self, ui, aid):
        super().__init__()
        self.ui, self.aid = ui, aid; a = ui.svc.catalog[aid]
        self.setObjectName("card"); self.setCursor(Qt.PointingHandCursor); self.setMaximumWidth(1260)
        modern_shadow(self)   # 3.9 visual refresh
        h = QHBoxLayout(self); h.setContentsMargins(0, 0, 16, 0); h.setSpacing(18)
        img = QLabel(); img.setPixmap(cover_pix(pix(shots(aid)[0]), 300, 300, 7)); h.addWidget(img)
        col = QVBoxLayout(); col.setContentsMargins(0, 16, 0, 16); col.setSpacing(8)
        t = lbl(a["name"]); t.setStyleSheet("font-weight:900;font-size:22px;background:transparent"); col.addWidget(t)
        g = lbl(a["category"] + "  \u00b7  " + a["genre"], "small"); g.setStyleSheet("background:transparent;color:%s" % ACCENT); col.addWidget(g)
        d = lbl(a["tagline"], None, True); d.setStyleSheet("background:transparent;color:#d3d7d3;font-size:13px"); col.addWidget(d)
        strip = QHBoxLayout(); strip.setSpacing(8)
        for p in shots(aid)[1:5]:
            s = QLabel(); s.setPixmap(cover_pix(pix(p), 200, 113, 5)); s.setStyleSheet("background:transparent"); strip.addWidget(s)
        strip.addStretch(1); col.addLayout(strip)
        self.status = lbl("", "small"); col.addWidget(self.status); col.addStretch(1)
        h.addLayout(col, 1)
        self.refresh()

    def refresh(self):
        Card.refresh(self)

    def mousePressEvent(self, e):
        self.clicked.emit(self.aid)


# ---------------------------------------------------------------- pages
def scroll(widget):
    s = QScrollArea(); s.setWidgetResizable(True); s.setWidget(widget); s.setFrameShape(QFrame.NoFrame)
    s.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    return s


class SpotlightCard(QFrame):
    """Full-width Home spotlight (catalog "spotlight", default NOT TUBE) above Featured & Recommended.
    Hero art is fitted whole — key content is never cropped. Click opens the product page; ActionBar installs/opens."""
    clicked = Signal(str)

    def __init__(self, ui):
        super().__init__()
        self.ui = ui
        self.aid = None
        self.hover = False
        self.setCursor(Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.box = QVBoxLayout(self); self.box.setContentsMargins(28, 10, 28, 10); self.box.setSpacing(3)
        self.box.addStretch(1)
        self.kind = lbl("SPOTLIGHT")
        self.kind.setStyleSheet("background:transparent;color:%s;font-weight:800;letter-spacing:2px;font-size:11px" % ACCENT)
        self.box.addWidget(self.kind)
        self.bar = None
        self.refresh()

    def resizeEvent(self, e):
        # Match the 1600x600 hero so the wordmark and UI shot are not cropped; cap so the Featured heading stays on a 900px Home.
        h = int(min(280, max(200, round(self.width() * 0.19))))
        if self.height() != h:
            self.setFixedHeight(h)

    def refresh(self):
        aid = self.ui.svc.spotlight()
        if aid != self.aid:
            if self.bar is not None:
                self.box.removeWidget(self.bar); self.bar.deleteLater(); self.bar = None
            self.aid = aid
            if aid:
                a = self.ui.svc.catalog[aid]
                self.kind.setText("SPOTLIGHT  \u00b7  " + (a.get("category") or "Apps").upper())
                self.setToolTip("Open %s in the store" % a.get("name", aid))
                self.bar = ActionBar(self.ui, aid, uninstall=False)
                self.bar.setMaximumWidth(360)
                self.bar.setStyleSheet("QLabel{background:transparent}")
                self.box.addWidget(self.bar)
            else:
                self.setToolTip("")
        if self.bar is not None:
            self.bar.refresh()
        self.setVisible(bool(self.aid))
        self.update()

    def enterEvent(self, e):
        self.hover = True; self.update()

    def leaveEvent(self, e):
        self.hover = False; self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and self.aid:
            self.clicked.emit(self.aid)

    def paintEvent(self, e):
        qp = QPainter(self); qp.setRenderHint(QPainter.Antialiasing); qp.setRenderHint(QPainter.SmoothPixmapTransform)
        w, h = self.width(), self.height()
        path = QPainterPath(); path.addRoundedRect(QRectF(0, 0, w, h), 10, 10); qp.setClipPath(path)
        if self.aid:
            qp.drawPixmap(0, 0, spotlight_pix(self.aid, w, h))
        else:
            qp.fillRect(0, 0, w, h, QColor(PANEL))
        # Bottom fade only, so the Install button is readable without covering the left wordmark or the UI shot.
        g = QLinearGradient(0, h * 0.55, 0, h)
        g.setColorAt(0, QColor(0, 0, 0, 0)); g.setColorAt(1, QColor(14, 15, 14, 200))
        qp.fillRect(0, 0, w, h, g)
        qp.setClipping(False)
        qp.setPen(QPen(QColor(ACCENT if self.hover else LINE), 2)); qp.setBrush(Qt.NoBrush)
        qp.drawRoundedRect(QRectF(1, 1, w - 2, h - 2), 10, 10)


class AnnouncementCard(QFrame):
    """3.3: catalog "announcement" - a plain EX notice card on Home (no art, no download button)."""

    def __init__(self, text):
        super().__init__()
        self.setObjectName("annc")
        self.setStyleSheet("#annc{background:%s;border:2px solid %s;border-radius:10px}" % (PANEL, ACCENT))
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        v = QVBoxLayout(self); v.setContentsMargins(28, 14, 28, 14); v.setSpacing(3)
        t = lbl(text, None, True); t.setStyleSheet("background:transparent;font-size:24px;font-weight:900;color:%s" % FG); v.addWidget(t)


def console_backdrop(aid, w, h):
    key = (aid, w, h)
    hit = _BD_CACHE.get(key)
    if hit is not None:
        return hit
    out = _console_backdrop(aid, w, h)
    if len(_BD_CACHE) > 24:
        _BD_CACHE.clear()
    _BD_CACHE[key] = out
    return out


def _console_backdrop(aid, w, h):
    """3.9 console look: full-width hero backdrop from a title's existing art, blurred (downscale/upscale) and darkened."""
    pm = hero_pix(aid, max(w // 12, 8), max(h // 12, 8)).scaled(w, h, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
    out = QPixmap(w, h); out.fill(QColor(BG))
    qp = QPainter(out); qp.drawPixmap(0, 0, pm)
    g = QLinearGradient(0, 0, 0, h)
    g.setColorAt(0, QColor(10, 11, 10, 120)); g.setColorAt(0.55, QColor(12, 13, 12, 215)); g.setColorAt(1, QColor(11, 12, 11, 250))
    qp.fillRect(0, 0, w, h, g); qp.end()
    return out


class StorePage(QWidget):
    def __init__(self, ui):
        super().__init__()
        self.ui = ui
        self._hero = None; self._hero_key = None
        inner = QWidget(); v = QVBoxLayout(inner); v.setContentsMargins(20, 10, 20, 14); v.setSpacing(8)
        self.spotlight = SpotlightCard(ui)
        self.spotlight.clicked.connect(ui.open_product)
        an = ui.svc.announcement()
        self.announcement = AnnouncementCard(an["text"]) if an else None
        if self.announcement and an.get("above") and an["above"] == ui.svc.spotlight():
            v.addWidget(self.announcement)          # directly above the spotlight title's card
        v.addWidget(self.spotlight)
        v.addWidget(lbl("FEATURED & RECOMMENDED", "h2"))
        if self.announcement and self.announcement.parent() is None:
            v.addWidget(self.announcement)
        self.banner = Banner(); self.banner.clicked.connect(self.scroll_to_games)
        self.featured = FeaturedCarousel(ui, self.banner); v.addWidget(self.featured)
        self.cards = []
        self.grids = []
        self.sections = {}
        for row in ui.svc.rows():               # 1.1.12: sections come from catalog.json "rows"
            cat, title = row["label"], row["title"]
            ids = [a["id"] for a in ui.svc.catalog.values() if ui.svc.row_of(a["id"])["id"] == row["id"]] + [a["id"] for a in UPCOMING if a["category"] == cat]
            if not ids:
                continue
            ids.sort(key=lambda x: x not in ui.svc.featured())      # featured titles (COKA) come first
            hl = lbl("%s  ·  %d" % (title, len(ids)), "h2"); self.sections[cat] = hl; self.sections[row["id"]] = hl
            hdr = QHBoxLayout(); hdr.addWidget(hl)
            if row.get("subtitle"):
                hdr.addSpacing(10); sl = lbl(row["subtitle"], "small"); hdr.addWidget(sl)
            hdr.addStretch(1)
            v.addSpacing(2); v.addLayout(hdr)
            # 3.9 PS/MS Store style: each category is one horizontal shelf
            shelf = QHBoxLayout(); shelf.setSpacing(14); shelf.setContentsMargins(4, 6, 4, 10)
            for aid in ids:
                if aid in SOON:
                    c = SoonCard(ui, aid)
                elif row["card"] == "portrait":
                    c = BookCard(ui, aid)
                else:
                    c = Card(ui, aid, square=True)
                c.clicked.connect(ui.open_product); shelf.addWidget(c, 0, Qt.AlignTop); self.cards.append(c)
            shelf.addStretch(1)
            holder = QWidget(); holder.setLayout(shelf)
            sa = QScrollArea(); sa.setWidgetResizable(True); sa.setWidget(holder); sa.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            sa.setFixedHeight(holder.sizeHint().height() + 24); sa.setStyleSheet("QScrollArea{background:transparent;border:none}")
            v.addWidget(sa)
        v.addStretch(1)
        self.sc = scroll(inner)
        lay = QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.addWidget(self.sc)

    def resizeEvent(self, e):
        super().resizeEvent(e); self.reflow()

    def reflow(self):
        """3.2: as many tiles per row as the window fits (the old fixed 4 per row left a wide gap on the right)"""
        avail = self.width() - 40 - 10
        for g in self.grids:
            grid, cs, cur = g
            if not cs:
                continue
            per = max(2, (avail + 10) // (cs[0].width() + 10))
            if per == cur:
                continue
            for c in cs:
                grid.removeWidget(c)
            for k, c in enumerate(cs):
                grid.addWidget(c, k // per, k % per, Qt.AlignLeft | Qt.AlignTop)
            for col in range(max(cur, per) + 2):
                grid.setColumnStretch(col, 0)
            grid.setColumnStretch(per, 1); g[2] = per

    def scroll_to_games(self):
        self.ui.go("store")
        hl = self.sections.get(GAMES) or next(iter(self.sections.values()))
        y = hl.mapTo(self.sc.widget(), QPointF(0, 0).toPoint()).y()
        self.sc.verticalScrollBar().setValue(max(0, y - 12))

    def refresh(self):
        self.spotlight.refresh()
        self.featured.refresh()
        for c in self.cards:
            c.refresh()


    def paintEvent(self, e):
        qp = QPainter(self)
        ids = list(self.ui.svc.featured())
        aid = ids[0] if ids else None
        if aid and aid in self.ui.svc.catalog:
            w, h = self.width(), self.height()
            key = (aid, w, h)
            if key != self._hero_key:
                self._hero = console_backdrop(aid, w, max(h, 600)); self._hero_key = key
            qp.drawPixmap(0, 0, self._hero)
        qp.end()

class SearchPage(QWidget):
    def __init__(self, ui):
        super().__init__()
        self.ui = ui
        inner = QWidget(); self.v = QVBoxLayout(inner); self.v.setContentsMargins(20, 10, 20, 14); self.v.setSpacing(10)
        lay = QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.addWidget(scroll(inner))

    def set_query(self, q):
        while self.v.count():
            it = self.v.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
        ql = q.lower().strip()
        hits = [a for a in self.ui.svc.catalog.values() if ql in (a["name"] + " " + a["genre"] + " " + a["tagline"] + " " + a["category"]).lower()]
        self.v.addWidget(lbl('SEARCH RESULTS FOR "%s"  ·  %d' % (q, len(hits)), "h2"))
        for a in hits:
            row = QFrame(); row.setObjectName("card"); row.setCursor(Qt.PointingHandCursor)
            modern_shadow(row)   # 3.9 visual refresh
            h = QHBoxLayout(row); h.setContentsMargins(0, 0, 14, 0)
            im = QLabel(); im.setPixmap(capsule_pix(a["id"], 232, 108, 7)); h.addWidget(im)
            col = QVBoxLayout(); t = lbl(a["name"]); t.setStyleSheet("font-weight:800;font-size:16px;background:transparent"); col.addWidget(t)
            d = lbl(a["tagline"], "muted", True); d.setStyleSheet("background:transparent"); col.addWidget(d)
            g = lbl(a["category"] + "  ·  " + a["genre"], "small"); g.setStyleSheet("background:transparent"); col.addWidget(g)
            h.addLayout(col, 1)
            row.mousePressEvent = lambda e, aid=a["id"]: self.ui.open_product(aid)
            self.v.addWidget(row)
        if not hits:
            self.v.addWidget(lbl("Nothing found. Try another name.", "muted"))
        self.v.addStretch(1)


class UpcomingDlcPanel(QFrame):
    """3.7: upcoming expansion / DLC panel on a product page: artwork shown whole (square, uncropped), title, availability line and a
    WISHLIST NOW toggle saved locally in state.json ("dlc_wishlist"), so it survives restarts."""
    ART = 200

    def __init__(self, ui, aid, ud):
        super().__init__()
        self.ui, self.key = ui, "%s/%s" % (aid, ud["image"])
        self.setObjectName("panel"); self.setMaximumWidth(1160)
        modern_shadow(self, 26, 7, 120)   # 3.9 visual refresh
        h = QHBoxLayout(self); h.setContentsMargins(14, 12, 14, 12); h.setSpacing(18)
        img = QLabel(); pm = pix(art(aid, ud["image"]))
        if not pm.isNull():
            img.setPixmap(pm.scaled(self.ART, self.ART, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        img.setFixedSize(self.ART, self.ART); img.setAlignment(Qt.AlignCenter); img.setStyleSheet("background:#000;border-radius:6px")
        h.addWidget(img, 0, Qt.AlignTop)
        v = QVBoxLayout(); v.setSpacing(6); v.addStretch(1)
        k = lbl(ud.get("label") or "UPCOMING DLC", "small"); k.setStyleSheet("color:%s;font-weight:800;letter-spacing:2px;font-size:11px" % ACCENT); v.addWidget(k)
        t = lbl(ud["title"], None, True); t.setStyleSheet("font-size:22px;font-weight:900;color:%s" % FG); v.addWidget(t)
        if ud.get("available"):
            d = lbl(ud["available"], None, True); d.setStyleSheet("font-size:15px;font-weight:800;color:%s;letter-spacing:1px" % ORANGE); v.addWidget(d)
        v.addSpacing(6)
        self.btn = QPushButton(); self.btn.setCursor(Qt.PointingHandCursor); self.btn.setFixedHeight(36); self.btn.setMinimumWidth(190)
        self.btn.clicked.connect(self.toggle)
        br = QHBoxLayout(); br.addWidget(self.btn); br.addStretch(1); v.addLayout(br)
        v.addStretch(1)
        h.addLayout(v, 1)
        self.refresh()

    def wished(self):
        w = self.ui.svc.state.get("dlc_wishlist")
        return isinstance(w, list) and self.key in w

    def toggle(self):
        w = self.ui.svc.state.get("dlc_wishlist")
        w = list(w) if isinstance(w, list) else []
        if self.key in w:
            w.remove(self.key)
        else:
            w.append(self.key)
        self.ui.svc.state["dlc_wishlist"] = w; self.ui.svc.save(); self.refresh()

    def refresh(self):
        if self.wished():
            self.btn.setText("\u2713 WISHLISTED")
            self.btn.setStyleSheet("QPushButton{background:%s;border:1px solid %s;border-radius:16px;font-size:14px;font-weight:800;letter-spacing:1px;padding:6px 22px;color:%s}" % (PANEL2, ACCENT, ACCENT))
        else:
            self.btn.setText("WISHLIST NOW")
            self.btn.setStyleSheet("QPushButton{background:%s;border:none;border-radius:16px;font-size:14px;font-weight:800;letter-spacing:1px;padding:6px 22px;color:#0e0f0e} QPushButton:hover{background:#6cc94a}" % GREEN)
        self.btn.setToolTip("Remove from your wishlist" if self.wished() else "Add to your wishlist")


class ProductHero(QFrame):
    """3.9 console-style game page header: the title's existing hero art as a wide blurred, darkened backdrop with the title on it."""

    def __init__(self, aid, name, tagline=""):
        super().__init__()
        self.aid = aid; self.setFixedHeight(230)
        h = QHBoxLayout(self); h.setContentsMargins(22, 0, 22, 0)
        col = QVBoxLayout(); col.setSpacing(4); col.addStretch(1)
        t = lbl(name, "h1"); t.setStyleSheet("background:transparent;font-size:38px;font-weight:900;color:#ffffff;letter-spacing:0.5px"); col.addWidget(t)
        if tagline:
            tg = lbl(tagline, None, True); tg.setStyleSheet("background:transparent;color:#e2e5e2;font-size:12px"); tg.setMaximumWidth(760); col.addWidget(tg)
        col.addStretch(1); h.addLayout(col); h.addStretch(1)

    def paintEvent(self, e):
        qp = QPainter(self); qp.setRenderHint(QPainter.Antialiasing); qp.setRenderHint(QPainter.SmoothPixmapTransform)
        w, h = self.width(), self.height()
        path = QPainterPath(); path.addRoundedRect(QRectF(0, 0, w, h), 8, 8); qp.setClipPath(path)
        # 3.9.1: the shared console backdrop darkens almost to black towards the bottom, which hid the header art.
        # Product header: same blurred art, lighter darkening, plus a left shade so the title stays readable.
        pm = hero_pix(self.aid, max(w // 12, 8), max(h // 12, 8)).scaled(w, h, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
        qp.fillRect(0, 0, w, h, QColor(BG)); qp.drawPixmap(0, 0, pm)
        gd = QLinearGradient(0, 0, 0, h); gd.setColorAt(0, QColor(10, 11, 10, 50)); gd.setColorAt(1, QColor(11, 12, 11, 120))
        qp.fillRect(0, 0, w, h, gd)
        g = QLinearGradient(0, 0, w, 0); g.setColorAt(0, QColor(8, 9, 8, 200)); g.setColorAt(0.55, QColor(8, 9, 8, 70)); g.setColorAt(1, QColor(8, 9, 8, 0))
        qp.fillRect(0, 0, w, h, g)
        qp.setClipping(False); qp.setPen(QPen(QColor("#2a302a"), 1)); qp.setBrush(Qt.NoBrush); qp.drawRoundedRect(QRectF(0.5, 0.5, w - 1, h - 1), 8, 8)


class ProductPage(QWidget):
    def __init__(self, ui):
        super().__init__()
        self.ui = ui; self.aid = None; self.bar = None
        self.inner = QWidget(); self.v = QVBoxLayout(self.inner); self.v.setContentsMargins(20, 8, 20, 14); self.v.setSpacing(8)
        lay = QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); self.sc = scroll(self.inner); lay.addWidget(self.sc)

    def show_app(self, aid):
        self.aid = aid; svc = self.ui.svc; a = svc.catalog[aid]
        while self.v.count():
            it = self.v.takeAt(0)
            w = it.widget()
            if w:
                w.deleteLater()
            elif it.layout():
                clear_layout(it.layout())
        crumbs = QHBoxLayout()
        back = QPushButton("\u2190  Store"); back.setObjectName("link"); back.clicked.connect(lambda: self.ui.go("store")); crumbs.addWidget(back)
        crumbs.addWidget(lbl("  /  %s  /  %s" % ("All " + a["category"], a["name"]), "small")); crumbs.addStretch(1)
        self.v.addLayout(crumbs)
        hero = ProductHero(aid, a["name"], a.get("tagline", ""))   # 3.9 PS Store-style full-width art header with big title
        self.v.addWidget(hero)
        body = QHBoxLayout(); body.setSpacing(14)
        # gallery
        gal = QVBoxLayout(); gal.setSpacing(5)
        self.shots = shots(aid); self.si = 0
        self.big = ClickLabel(); self.big.setFixedSize(640, 360); self.big.setStyleSheet("background:#000;border-radius:6px"); gal.addWidget(self.big)
        thumbs = QHBoxLayout(); thumbs.setSpacing(4); self.thumbs = []
        for k, p in enumerate(self.shots):
            t = ClickLabel(); t.setPixmap(cover_pix(pix(p), 92, 52, 3)); t.setFixedSize(96, 56); t.setCursor(Qt.PointingHandCursor)
            t.clicked.connect(lambda k=k: self.pick(k)); thumbs.addWidget(t); self.thumbs.append(t)
        thumbs.addStretch(1); gal.addLayout(thumbs)
        self.big.clicked.connect(lambda: self.pick(self.si + 1))
        body.addLayout(gal)
        # side
        side = QVBoxLayout(); side.setSpacing(6)
        row = svc.row_of(aid)
        if row["card"] == "portrait":             # 1.1.12: books show the front and the back cover
            pair = QHBoxLayout(); pair.setSpacing(10)
            for sd, cap_t in (("front", "FRONT COVER"), ("back", "BACK COVER")):
                cc = QVBoxLayout(); cc.setSpacing(3)
                ci = QLabel(); ci.setPixmap(book_pix(aid, sd, 130, 195, 5)); cc.addWidget(ci); cc.addWidget(lbl(cap_t, "small")); pair.addLayout(cc)
            pair.addStretch(1); side.addLayout(pair)
        tl = lbl(a["tagline"], None, True); tl.setStyleSheet("font-size:12px;color:#d3d7d3"); tl.setFixedWidth(300); side.addWidget(tl)
        info = QFrame(); info.setObjectName("infobox"); g = QGridLayout(info); g.setContentsMargins(10, 6, 10, 6); g.setVerticalSpacing(2)
        modern_shadow(info, 20, 5, 110)   # 3.9 visual refresh
        inst = (svc.installed.get(aid) or {}).get("version")
        rows = [("CATEGORY", a["category"]), ("GENRE", a["genre"]), ("LATEST VERSION", svc.latest_version(aid)),
                ("INSTALLED", (inst + ("  \u2B06 UPDATE" if svc.outdated_copies(aid) else "  \u2714 up to date")) if inst else "Not installed"),
                ("DOWNLOAD SIZE", ("Desktop %s  ·  Portable %s" % (svc.size_text_kind(aid, "installer"), svc.size_text_kind(aid, "portable"))) if svc.has_portable(aid) else svc.size_text(aid)),
                ("DEVELOPER", a.get("developer", "EX Inc.")), ("PUBLISHER", a.get("publisher", PUBLISHER)), ("PLATFORM", "Windows 10/11 x64"), ("SOURCE", "github.com/Teobokki/" + a["repo"])]
        # Per-title LICENSE only from the catalog field. Hide a HYPERION license when the title sets its own developer/publisher (FIREOUT ONLINE must not show one).
        lic = (a.get("license") or "").strip() if isinstance(a.get("license"), str) else ""
        if lic and not ((a.get("developer") or a.get("publisher")) and "HYPERION" in lic.upper()):
            rows.insert(-2, ("LICENSE", lic))
        rd = a.get("release_date")
        if isinstance(rd, str) and rd.strip():   # 3.6: RELEASE DATE row right below PUBLISHER, only when the catalog entry has release_date
            rows.insert([k for k, _ in rows].index("PUBLISHER") + 1, ("RELEASE DATE", rd.strip()))
        for r, (k, val) in enumerate(rows):
            g.addWidget(lbl(k, "small"), r, 0); vv = lbl(val, None, True); vv.setStyleSheet("color:%s;font-size:11px" % ACCENT if k == "SOURCE" else "font-size:11px"); g.addWidget(vv, r, 1)
        info.setFixedWidth(440); g.setColumnStretch(1, 1); side.addWidget(info); side.addStretch(1)   # 3.5: wider info box so DEVELOPER / PUBLISHER (and LICENSE / SOURCE) fit on one line; values wrap instead of being cut
        body.addStretch(1)
        # 3.9 PS Store-style product page: header, prominent GET/INSTALL/PLAY box, info rows, UPCOMING DLC, About, then the gallery
        # buy box
        box = QFrame(); box.setObjectName("panel"); bl = QVBoxLayout(box); bl.setContentsMargins(14, 8, 14, 8); bl.setSpacing(4)
        modern_shadow(box, 26, 7, 120)   # 3.9 visual refresh
        verb = row.get("verb") or ("Play" if a["category"] == GAMES else "Get")
        bl.addWidget(lbl("%s %s" % (verb, a["name"]), None)); box.findChildren(QLabel)[0].setStyleSheet("font-size:14px;font-weight:800")
        self.bar = ActionBar(self.ui, aid, editions=True); bl.addWidget(self.bar); box.setMaximumWidth(1160)
        for pb in self.bar.findChildren(QPushButton):
            if pb.objectName() == "primary":
                pb.setMinimumHeight(44); pb.setMinimumWidth(240); f = pb.font(); f.setPointSize(12); pb.setFont(f)
        self.v.addWidget(box)
        side.addStretch(0)
        self.v.addLayout(side)
        ud = a.get("upcoming_dlc")      # 3.7: upcoming-content panel (catalog "upcoming_dlc"), only for titles that have it
        if isinstance(ud, dict) and ud.get("title") and ud.get("image"):
            self.v.addWidget(UpcomingDlcPanel(self.ui, aid, ud))
        # about
        about = QFrame(); about.setObjectName("panel"); al = QVBoxLayout(about); al.setContentsMargins(14, 10, 14, 10); al.setSpacing(4)
        modern_shadow(about, 26, 7, 120)   # 3.9 visual refresh
        al.addWidget(lbl("ABOUT THIS " + (row.get("noun") or ("GAME" if a["category"] == GAMES else "APP")), "h2"))
        d = lbl(a["about"], None, True); d.setStyleSheet("font-size:12px;color:#d3d7d3;line-height:130%"); al.addWidget(d)
        ar = a.get("age_rating")        # 3.2: optional catalog age rating (+ descriptor, + collapsible content notice), shown directly under the copyright line
        self.rating_box = None; self.notice_body = None
        if isinstance(ar, dict) and ar.get("label"):
            wrap = QWidget(); wv = QVBoxLayout(wrap); wv.setContentsMargins(0, 2, 0, 0); wv.setSpacing(4)
            rb = QWidget(); rh = QHBoxLayout(rb); rh.setContentsMargins(0, 0, 0, 0); rh.setSpacing(8)
            rp = pix(art(aid, ar["image"])) if ar.get("image") else QPixmap()
            if not rp.isNull():
                bi = QLabel(); bi.setPixmap(rp.scaled(56, 56, Qt.KeepAspectRatio, Qt.SmoothTransformation)); bi.setFixedSize(56, 56); bi.setStyleSheet("background:transparent"); rh.addWidget(bi, 0, Qt.AlignTop)
            rc = QVBoxLayout(); rc.setSpacing(0)
            rt = lbl(ar["label"]); rt.setStyleSheet("font-size:13px;font-weight:800;background:transparent"); rc.addWidget(rt)
            if ar.get("descriptor"):
                rd = lbl(ar["descriptor"], None, True); rd.setStyleSheet("font-size:12px;color:#d3d7d3;background:transparent"); rc.addWidget(rd)
            rs = lbl("Age rating", "small"); rs.setStyleSheet("background:transparent"); rc.addWidget(rs)
            rh.addLayout(rc, 1); wv.addWidget(rb)
            nt = ar.get("notice") if isinstance(ar.get("notice"), dict) else {}
            langs = [(k, nt[k]) for k in ("en", "ro") if isinstance(nt.get(k), str) and nt.get(k).strip()]
            if langs:
                self.notice_texts = dict(langs); self.notice_lang = langs[0][0]
                hdr = QHBoxLayout(); hdr.setContentsMargins(0, 0, 0, 0); hdr.setSpacing(6)
                self.notice_btn = QPushButton(); self.notice_btn.setObjectName("link"); self.notice_btn.setCursor(Qt.PointingHandCursor)
                hdr.addWidget(self.notice_btn)
                self.notice_langs = {}
                for k, _t in langs:
                    lb = QPushButton(k.upper()); lb.setCheckable(True); lb.setCursor(Qt.PointingHandCursor)
                    lb.setStyleSheet("QPushButton{background:%s;border:1px solid %s;border-radius:9px;padding:1px 8px;font-size:10px;color:#d3d7d3}"
                                     "QPushButton:checked{background:%s;color:#0e0f0e;font-weight:800;border-color:%s}" % (PANEL2, LINE, ACCENT, ACCENT))
                    lb.clicked.connect(lambda _=False, k=k: self.notice_state(True, k)); hdr.addWidget(lb); self.notice_langs[k] = lb
                hdr.addStretch(1); wv.addLayout(hdr)
                self.notice_body = QLabel(); self.notice_body.setWordWrap(True); self.notice_body.setTextFormat(Qt.PlainText)
                self.notice_body.setStyleSheet("font-size:12px;color:#d3d7d3;background:%s;border:1px solid %s;border-radius:6px;padding:8px 10px" % (BG, LINE))
                self.notice_body.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
                wv.addWidget(self.notice_body)
                self.notice_btn.clicked.connect(lambda: self.notice_state(not self.notice_body.isVisible()))
                self.notice_state(False)
            al.addWidget(wrap); self.rating_box = wrap
        al.addSpacing(3); al.addWidget(lbl("FEATURES", "h2"))
        for f in a["features"]:
            fl = lbl("\u2022  " + f, None, True); fl.setStyleSheet("font-size:12px;color:#d3d7d3"); al.addWidget(fl)
        n = svc.notes(aid)
        if n:
            al.addSpacing(3); al.addWidget(lbl("WHAT'S NEW IN %s" % svc.latest_version(aid), "h2")); nl = lbl(n, "muted", True); al.addWidget(nl)
        about.setMaximumWidth(1160); self.v.addWidget(about)
        gl = lbl("GALLERY", "h2"); self.v.addWidget(gl)
        self.v.addLayout(body)
        self.v.addStretch(1)
        self.pick(0); self.sc.verticalScrollBar().setValue(0)
        if xl.CURRENT != "en":
            xl_retranslate()

    def notice_state(self, open_, lang=None):
        """3.2: collapsed by default; EN/RO toggle (only the languages the catalog provides)"""
        if self.notice_body is None:
            return
        if lang:
            self.notice_lang = lang
        self.notice_body.setText(self.notice_texts[self.notice_lang]); self.notice_body.setVisible(bool(open_))
        for k, b in self.notice_langs.items():
            b.setChecked(k == self.notice_lang); b.setVisible(bool(open_) and len(self.notice_langs) > 1)
        self.notice_btn.setText("%s  CONTENT NOTICE" % ("\u25BC" if open_ else "\u25B6"))

    def pick(self, k):
        if not self.shots:
            return
        self.si = k % len(self.shots)
        p = pix(self.shots[self.si]).scaled(640, 360, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.big.setAlignment(Qt.AlignCenter); self.big.setPixmap(p)
        for i, t in enumerate(self.thumbs):
            t.setStyleSheet("border:2px solid %s;border-radius:5px" % (ACCENT if i == self.si else "transparent"))

    def refresh(self):
        if self.bar:
            self.bar.refresh()


def clear_layout(l):
    while l.count():
        it = l.takeAt(0)
        if it.widget():
            it.widget().deleteLater()
        elif it.layout():
            clear_layout(it.layout())


class LibraryPage(QWidget):
    def __init__(self, ui):
        super().__init__()
        self.ui = ui; self.aid = None; self.bar = None
        h = QHBoxLayout(self); h.setContentsMargins(0, 0, 0, 0); h.setSpacing(0)
        side = QWidget(); side.setObjectName("libside"); side.setFixedWidth(228); side.setStyleSheet("#libside{background:%s}" % BG2); sv = QVBoxLayout(side); sv.setContentsMargins(8, 8, 8, 8); sv.setSpacing(4)
        self.filter = QLineEdit(); self.filter.setPlaceholderText("Search your library"); self.filter.textChanged.connect(self.fill); sv.addWidget(self.filter)
        self.kind = "ALL"; self.chips = {}; self.chip_box = QHBoxLayout(); self.chip_box.setSpacing(4); sv.addLayout(self.chip_box)
        self.make_chips()
        self.list = QListWidget(); self.list.setIconSize(QSize(20, 20)); self.list.currentItemChanged.connect(self.on_pick); sv.addWidget(self.list, 1)
        h.addWidget(side)
        self.detail = QWidget(); self.dv = QVBoxLayout(self.detail); self.dv.setContentsMargins(0, 0, 0, 0); self.dv.setSpacing(0)
        h.addWidget(self.detail, 1)
        self.fill()

    def make_chips(self):
        """1.1.12: All / Games / Apps / Ebooks ... filters, one per catalog row"""
        clear_layout(self.chip_box); self.chips = {}
        rows = [r for r in self.ui.svc.rows() if any(self.ui.svc.row_of(a)["id"] == r["id"] for a in self.ui.svc.catalog)]
        if self.kind != "ALL" and self.kind not in [r["id"] for r in rows]:
            self.kind = "ALL"
        for rid, text in [("ALL", "All")] + [(r["id"], r["label"].split(" ")[0]) for r in rows]:
            b = QPushButton(text); b.setObjectName("chip"); b.setCheckable(True); b.setChecked(rid == self.kind); b.setCursor(Qt.PointingHandCursor)
            b.setStyleSheet("QPushButton#chip{background:%s;border:1px solid %s;border-radius:9px;padding:1px 7px;font-size:10px;color:#d3d7d3}"
                            "QPushButton#chip:checked{background:%s;color:#0e0f0e;font-weight:800}" % (PANEL, LINE, ACCENT))
            b.clicked.connect(lambda _=False, rid=rid: self.set_kind(rid)); self.chip_box.addWidget(b); self.chips[rid] = b
        self.chip_box.addStretch(1)

    def set_kind(self, rid):
        self.kind = rid
        for k, b in self.chips.items():
            b.setChecked(k == rid)
        self.fill()

    def fill(self):
        q = self.filter.text().lower(); cur = self.aid
        self.list.blockSignals(True); self.list.clear()
        for row in self.ui.svc.rows():
            if self.kind not in ("ALL", row["id"]):
                continue
            cat, title = row["label"], row["title"]
            ids = [a["id"] for a in self.ui.svc.catalog.values() if self.ui.svc.row_of(a["id"])["id"] == row["id"] and q in a["name"].lower()]
            if not ids and self.kind == "ALL" and row["id"] not in ("GAMES", "APPS"):
                continue
            pins = ["emblade-starheart"] + [x for x in self.ui.svc.library_pinned() if x != "emblade-starheart"]   # 3.9.1: Emblade Starheart™ always first in LIBRARY
            ids.sort(key=lambda x: (0 if x in pins else 1, pins.index(x) if x in pins else 0))
            hdr = QListWidgetItem("%s  (%d)" % (title, len(ids))); hdr.setFlags(Qt.NoItemFlags); f = hdr.font(); f.setBold(True); f.setPointSize(8); hdr.setFont(f)
            hdr.setForeground(QColor("#7d847d")); self.list.addItem(hdr)
            for aid in ids:
                a = self.ui.svc.catalog[aid]; st = self.ui.svc.status(aid)
                suffix = {"playing": "  \u2013 Playing", "update": "  \u2B06 UPDATE", "downloading": "  \u2013 Downloading", "paused": "  \u2013 Paused", "installing": "  \u2013 Installing", "queued": "  \u2013 Queued"}.get(st, "")
                it = QListWidgetItem(QIcon(art(aid, "icon.png")), a["name"] + ("  \u2022 NEW" if self.ui.svc.is_new(aid) else "") + suffix); it.setData(Qt.UserRole, aid)
                if st in ("play", "playing", "update"):
                    it.setForeground(QColor({"playing": "#86d36a", "update": ORANGE}.get(st, FG)))
                else:
                    it.setForeground(QColor("#7d847d"))
                self.list.addItem(it)
                if aid == cur:
                    self.list.setCurrentItem(it)
        self.list.blockSignals(False)

    def on_pick(self, it, _prev=None):
        if it and it.data(Qt.UserRole):
            self.show_app(it.data(Qt.UserRole))

    def select(self, aid):
        for i in range(self.list.count()):
            if self.list.item(i).data(Qt.UserRole) == aid:
                self.list.setCurrentRow(i); return
        self.show_app(aid)

    def show_app(self, aid):
        self.aid = aid; svc = self.ui.svc; a = svc.catalog[aid]
        clear_layout(self.dv)
        head = QLabel(); head.setFixedHeight(170); head.setScaledContents(False)
        self._head = head; head.resizeEvent = lambda e: self._paint_head()
        self.dv.addWidget(head)
        bar = QFrame(); bar.setObjectName("libbar"); bar.setStyleSheet("#libbar{background:%s;border-bottom:1px solid %s}" % (PANEL, LINE)); bl = QHBoxLayout(bar); bl.setContentsMargins(20, 8, 20, 8)
        self.bar = ActionBar(self.ui, aid); bl.addWidget(self.bar, 1)
        self.dv.addWidget(bar)
        stats = QHBoxLayout(); stats.setContentsMargins(20, 8, 20, 0); stats.setSpacing(26)
        self.stat_labels = {}
        book = svc.row_of(aid)["card"] == "portrait"
        for k in ("PLAY TIME", "LAST PLAYED", "INSTALLED", "LATEST", "LOCATION"):
            shown = {"PLAY TIME": "READING TIME", "LAST PLAYED": "LAST READ"}.get(k, k) if book else k
            col = QVBoxLayout(); col.setSpacing(2); col.addWidget(lbl(shown, "small")); vv = lbl(""); vv.setStyleSheet("font-weight:700"); col.addWidget(vv); self.stat_labels[k] = vv; stats.addLayout(col)
        stats.addStretch(1); self.dv.addLayout(stats)
        links = QHBoxLayout(); links.setContentsMargins(16, 4, 20, 0)
        sp = QPushButton("Store page"); sp.setObjectName("link"); sp.clicked.connect(lambda: self.ui.open_product(aid)); links.addWidget(sp)
        of = QPushButton("Open install folder"); of.setObjectName("link"); of.clicked.connect(self.open_folder); links.addWidget(of); links.addStretch(1)
        self.dv.addLayout(links)
        strip = QHBoxLayout(); strip.setContentsMargins(20, 8, 20, 0); strip.setSpacing(8)
        for p in shots(aid)[:5]:
            t = QLabel(); t.setPixmap(cover_pix(pix(p), 168, 95, 4)); strip.addWidget(t)
        strip.addStretch(1); self.dv.addLayout(strip)
        self.dv.addStretch(1)
        self.refresh_stats()
        QTimer.singleShot(0, self._paint_head)

    def _paint_head(self):
        if not self.aid:
            return
        head = self._head; w, h = max(head.width(), 400), head.height(); a = self.ui.svc.catalog[self.aid]
        out = hero_pix(self.aid, w, h)
        qp = QPainter(out); qp.setRenderHint(QPainter.Antialiasing)
        g = QLinearGradient(0, h * 0.35, 0, h); g.setColorAt(0, QColor(0, 0, 0, 0)); g.setColorAt(1, QColor(14, 15, 14, 235)); qp.fillRect(0, 0, w, h, g)
        qp.drawPixmap(20, h - 76, pix(art(self.aid, "icon.png")).scaled(56, 56, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        f = QFont("Segoe UI", 20); f.setWeight(QFont.Black); qp.setFont(f); qp.setPen(QColor(FG)); qp.drawText(88, h - 40, a["name"])
        f = QFont("Segoe UI", 10); qp.setFont(f); qp.setPen(QColor("#d3d7d3")); qp.drawText(90, h - 20, a["genre"])
        qp.end(); head.setPixmap(out)

    def refresh_stats(self):
        if not self.aid or not hasattr(self, "stat_labels"):
            return
        svc = self.ui.svc; inf = svc.installed.get(self.aid) or {}
        lp = svc.state["last_played"].get(self.aid)
        try:
            self.stat_labels["PLAY TIME"].setText(xc.human_time(svc.playtime(self.aid)) if svc.playtime(self.aid) else "—")
            self.stat_labels["LAST PLAYED"].setText(time.strftime("%d %b %Y %H:%M", time.localtime(lp)) if lp else "Never")
            self.stat_labels["INSTALLED"].setText(inf.get("version", "Not installed") if inf else "Not installed")
            self.stat_labels["LATEST"].setText(svc.latest_version(self.aid))
            self.stat_labels["LOCATION"].setText(inf.get("source", "—") if inf else "—")
        except RuntimeError:
            pass

    def open_folder(self):
        inf = self.ui.svc.installed.get(self.aid)
        if inf:
            QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.dirname(inf["exe"])))

    def refresh(self):
        self.fill()
        if self.bar:
            try:
                self.bar.refresh()
            except RuntimeError:
                pass
        self.refresh_stats()


class DownloadsPage(QWidget):
    def __init__(self, ui):
        super().__init__()
        self.ui = ui
        inner = QWidget(); self.v = QVBoxLayout(inner); self.v.setContentsMargins(20, 10, 20, 14); self.v.setSpacing(12)
        lay = QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.addWidget(scroll(inner))
        self.rows = {}; self.sig = None

    def refresh(self):
        svc = self.ui.svc
        jobs = [j for j in svc.jobs if j.state != "cancelled"]
        sig = tuple((j.app_id, j.state) for j in jobs)
        if sig != self.sig:
            self.sig = sig; clear_layout(self.v); self.rows = {}
            self.v.addWidget(lbl("DOWNLOADS  ·  EX CONNECT", "h2"))
            note = lbl("Downloads resume from where they stopped (HTTP Range), even after closing HYPERION DIGITAL EX or losing your connection. Every file is checked with SHA-256 before it is installed.", "muted", True)
            self.v.addWidget(note)
            active = [j for j in jobs if j.state != "done"]; done = [j for j in jobs if j.state == "done"]
            if not active:
                self.v.addWidget(lbl("No downloads in progress.", "muted"))
            for j in active + done:
                a = svc.catalog[j.app_id]
                row = QFrame(); row.setObjectName("panel"); h = QHBoxLayout(row); h.setContentsMargins(14, 12, 14, 12); h.setSpacing(14)
                modern_shadow(row, 26, 7, 120)   # 3.9 visual refresh
                im = QLabel(); im.setPixmap(capsule_pix(j.app_id, 178, 100, 5)); h.addWidget(im)
                col = QVBoxLayout(); t = lbl(a["name"]); t.setStyleSheet("font-weight:800;font-size:15px"); col.addWidget(t)
                bar = QProgressBar(); bar.setRange(0, 1000); bar.setTextVisible(False); bar.setFixedHeight(8); col.addWidget(bar)
                info = lbl("", "small", True); col.addWidget(info); h.addLayout(col, 1)
                if j.state != "done":
                    ab = ActionBar(self.ui, j.app_id, big=False); ab.bar.hide(); ab.info.hide(); ab.setFixedWidth(330); h.addWidget(ab)
                else:
                    ab = None; pb = QPushButton("\u25B6  PLAY"); pb.setObjectName("primary"); pb.clicked.connect(lambda _=False, aid=j.app_id: (svc.play(aid), self.ui.refresh_all())); h.addWidget(pb)
                self.rows[id(j)] = (j, bar, info, ab)
                self.v.addWidget(row)
            self.v.addStretch(1)
        for j, bar, info, ab in self.rows.values():
            bar.setValue(int(j.fraction * 1000) if j.state != "done" else 1000)
            info.setText(job_text(j) if j.state != "done" else "Installed v%s  ·  %s" % (j.version, getattr(j, "verified", "verified")))
            if ab:
                ab.refresh(); ab.bar.hide(); ab.info.hide(); ab.uninst.hide()


class UpdatesPage(QWidget):
    """1.1.10: UPDATES - every installed game/app with a newer release, installed vs latest, UPDATE / Update all,
    CHECK FOR UPDATES, when it was checked and any title that could not be checked."""
    def __init__(self, ui):
        super().__init__()
        self.ui = ui
        inner = QWidget(); self.v = QVBoxLayout(inner); self.v.setContentsMargins(20, 10, 20, 14); self.v.setSpacing(12)
        lay = QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.addWidget(scroll(inner)); self.sig = None

    def refresh(self):
        svc = self.ui.svc; ups = svc.updates()
        sig = (tuple((a, svc.latest_version(a), (svc.installed.get(a) or {}).get("version"), svc.status(a)) for a in svc.catalog),
               tuple(sorted(svc.check_errors.items())), getattr(svc, "last_check", 0), self.ui.gu_busy, svc.cat_source, getattr(self.ui, "catalog_msg", None), self.ui.store_busy)
        if sig == self.sig:
            return
        self.sig = sig; clear_layout(self.v)
        head = QHBoxLayout(); head.addWidget(lbl("UPDATES", "h2")); head.addStretch(1)
        ck = QPushButton("CHECKING\u2026" if self.ui.gu_busy else "\u21BB  CHECK FOR UPDATES"); ck.setObjectName("ghost"); ck.setEnabled(not self.ui.gu_busy)
        ck.clicked.connect(self.ui.game_updates); head.addWidget(ck)
        sb = self.ui.store_busy
        cs = QPushButton("CHECKING STORE\u2026" if sb else "CHECK FOR STORE UPDATES"); cs.setObjectName("ghost"); cs.setEnabled(not sb)
        cs.setToolTip("Fetch the store catalog (titles, descriptions, art) fresh - new games and apps appear without updating the store")
        cs.clicked.connect(self.ui.check_store); head.addWidget(cs)
        if ups:
            ua = QPushButton("\u2B06  UPDATE ALL (%d)" % len(ups)); ua.setObjectName("primary"); ua.setProperty("mode", "update")
            ua.clicked.connect(lambda: ([svc.install(x, update=True) for x in svc.updates() if not svc.job_for(x)], self.ui.refresh_all())); head.addWidget(ua)
        self.v.addLayout(head)
        lc = getattr(svc, "last_check", 0)
        st = ("Last checked %s  \u00b7  latest.json read live from each game's GitHub repo" % time.strftime("%H:%M:%S", time.localtime(lc))) if lc else "Checking\u2026"
        if svc.online is False:
            st = "Offline: could not reach GitHub. Installed versions are still read from this PC."
        self.v.addWidget(lbl(st, "muted", True))
        cm = getattr(self.ui, "catalog_msg", None)
        cat = "Store catalog: %s  \u00b7  version %s  \u00b7  %d titles" % (svc.cat_source, svc.cat_meta.get("catalog_version"), len(svc.catalog))
        if svc.catalog_error:
            cat += "  \u00b7  could not refresh (%s), using the last saved catalog" % svc.catalog_error
        cl = lbl(cat, "small", True); self.v.addWidget(cl)
        if cm and time.time() - cm[1] < 600:
            ok = lbl("\u2714  " + cm[0], None, True); ok.setStyleSheet("color:#86d36a;font-weight:800"); self.v.addWidget(ok)
        for aid, err in sorted(svc.check_errors.items()):
            w = lbl("\u26A0  Could not check %s (%s). It is NOT shown as up to date." % (svc.catalog[aid]["name"], err), "small", True)
            w.setStyleSheet("color:%s" % ORANGE); self.v.addWidget(w)
        t = lbl(("%d update%s available" % (len(ups), "" if len(ups) == 1 else "s")) if ups else "\u2714  Everything installed is up to date")
        t.setStyleSheet("font-size:15px;font-weight:800;color:%s" % (ORANGE if ups else "#86d36a")); self.v.addWidget(t)
        others = [a for a in svc.catalog if a in svc.installed and a not in ups]
        for aid in ups + others:
            a = svc.catalog[aid]; inf = svc.installed.get(aid) or {}
            row = QFrame(); row.setObjectName("panel"); h = QHBoxLayout(row); h.setContentsMargins(14, 10, 14, 10); h.setSpacing(14)
            modern_shadow(row, 26, 7, 120)   # 3.9 visual refresh
            im = QLabel(); im.setPixmap(capsule_pix(aid, 142, 80, 5)); h.addWidget(im)
            col = QVBoxLayout(); col.setSpacing(2); n = lbl(a["name"]); n.setStyleSheet("font-weight:800;font-size:15px"); col.addWidget(n)
            old = ", ".join("%s %s" % ("Portable" if k == "portable" else "Installed", v_ or "?") for k, _e, v_ in svc.outdated_copies(aid))
            vl = lbl("%s  \u2192  Latest %s" % (old or ("Installed " + str(inf.get("version", "?"))), svc.latest_version(aid)), "small")
            if aid in ups:
                vl.setStyleSheet("color:%s;font-weight:700" % ORANGE)
            col.addWidget(vl)
            if svc.status(aid) == "playing" and aid in ups:
                col.addWidget(lbl("Running now - the update closes it, installs and you can start it again.", "small", True))
            h.addLayout(col, 1)
            if aid in ups:
                ab = ActionBar(self.ui, aid, big=False, uninstall=False); ab.setFixedWidth(330)
                if svc.status(aid) == "playing":
                    b = QPushButton("\u2B06  UPDATE TO %s" % svc.latest_version(aid)); b.setObjectName("primary"); b.setProperty("mode", "update")
                    b.clicked.connect(lambda _=False, x=aid: (svc.install(x, update=True), self.ui.refresh_all())); h.addWidget(b)
                else:
                    h.addWidget(ab)
            else:
                ok = lbl("\u2714 Up to date", "small"); ok.setStyleSheet("color:#86d36a;font-weight:700"); h.addWidget(ok)
            self.v.addWidget(row)
        self.v.addStretch(1)


class ConnectPage(QWidget):
    def __init__(self, ui):
        super().__init__()
        self.ui = ui
        inner = QWidget(); v = QVBoxLayout(inner); v.setContentsMargins(20, 10, 20, 14); v.setSpacing(14)
        top = QFrame(); top.setObjectName("panel"); top.setStyleSheet("#panel{background:#161816;border:1px solid #2c302c;border-radius:10px}")
        th = QHBoxLayout(top); th.setContentsMargins(18, 12, 18, 12)
        col = QVBoxLayout()
        t = lbl("EX CONNECT"); t.setStyleSheet("font-size:22px;font-weight:900;letter-spacing:2px;background:transparent"); col.addWidget(t)
        s = lbl("The service inside HYPERION DIGITAL EX that installs, updates and launches every EX app and game, right here.", "muted", True); s.setStyleSheet("background:transparent;color:%s" % MUTED); col.addWidget(s)
        self.state = lbl(""); self.state.setStyleSheet("font-size:16px;font-weight:800;background:transparent"); col.addWidget(self.state)
        th.addLayout(col, 1)
        self.stats = {}
        for k in ("CONNECTED APPS", "AVAILABLE", "DOWNLOADS", "PLAYING"):
            c = QVBoxLayout(); n = lbl("0"); n.setStyleSheet("font-size:26px;font-weight:900;color:%s;background:transparent" % ACCENT); n.setAlignment(Qt.AlignCenter)
            c.addWidget(n); kk = lbl(k, "small"); kk.setAlignment(Qt.AlignCenter); kk.setStyleSheet("background:transparent;color:%s" % MUTED); c.addWidget(kk); th.addSpacing(18); th.addLayout(c); self.stats[k] = n
        v.addWidget(top)
        btns = QHBoxLayout()
        rb = QPushButton("Sync catalog && scan for installed apps"); rb.clicked.connect(lambda: (ui.svc.refresh(), ui.svc.scan(), ui.refresh_all())); btns.addWidget(rb)
        btns.addStretch(1); v.addLayout(btns)
        self.table = QGridLayout(); self.table.setHorizontalSpacing(18); self.table.setVerticalSpacing(8)
        tb = QFrame(); tb.setObjectName("panel"); tbl = QVBoxLayout(tb); tbl.setContentsMargins(18, 14, 18, 14); tbl.addLayout(self.table)
        modern_shadow(tb, 26, 7, 120)   # 3.9 visual refresh
        v.addWidget(tb)
        self.details = lbl("", "small", True); v.addWidget(self.details)
        v.addStretch(1)
        lay = QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.addWidget(scroll(inner))

    def refresh(self):
        svc = self.ui.svc
        on = svc.online
        self.state.setText({True: "\u25CF  Online  ·  connected to the Teobokki release channel", False: "\u25CF  Offline  ·  installed apps still play; downloads resume when you are back", None: "\u25CF  Connecting…"}[on])
        self.state.setStyleSheet("font-size:15px;font-weight:800;background:transparent;color:%s" % {True: "#86d36a", False: "#f29a9a", None: ORANGE}[on])
        self.stats["CONNECTED APPS"].setText(str(svc.connected_count())); self.stats["AVAILABLE"].setText(str(len(svc.catalog)))
        self.stats["DOWNLOADS"].setText(str(len([j for j in svc.jobs if j.state not in ("done", "cancelled")]))); self.stats["PLAYING"].setText(str(len(svc.running)))
        clear_layout(self.table)
        for c, h in enumerate(("", "APP", "INSTALLED", "LATEST", "SOURCE", "STATUS")):
            self.table.addWidget(lbl(h, "small"), 0, c)
        for r, a in enumerate(svc.catalog.values(), 1):
            ic = QLabel(); ic.setPixmap(pix(art(a["id"], "icon.png")).scaled(22, 22, Qt.KeepAspectRatio, Qt.SmoothTransformation)); self.table.addWidget(ic, r, 0)
            n = lbl(a["name"]); n.setStyleSheet("font-weight:700"); self.table.addWidget(n, r, 1)
            inf = svc.installed.get(a["id"]) or {}
            self.table.addWidget(lbl(inf.get("version", "—")), r, 2); self.table.addWidget(lbl(svc.latest_version(a["id"])), r, 3)
            self.table.addWidget(lbl(inf.get("source", "Not installed"), "muted"), r, 4)
            st = svc.status(a["id"]); s = lbl({"play": "\u25CF Connected", "playing": "\u25B6 Playing", "update": "\u2B06 Update available", "install": "Available"}.get(st, st.capitalize()))
            s.setStyleSheet("font-weight:700;color:%s" % {"play": "#86d36a", "playing": "#86d36a", "update": ACCENT, "install": MUTED}.get(st, ORANGE)); self.table.addWidget(s, r, 5)
        self.table.setColumnStretch(4, 1)
        syn = time.strftime("%d %b %Y %H:%M", time.localtime(svc.synced_at)) if svc.synced_at else "never"
        self.details.setText("Catalog synced: %s  ·  Library folder: %s  ·  Install method: %s  ·  Downloads: %s" % (
            syn, svc.library_dir(), "Setup (silent)" if svc.settings.get("method", "setup") == "setup" else "Portable zip into library", os.path.join(svc.dir, "downloads")))


class SettingsPage(QWidget):
    def __init__(self, ui):
        super().__init__()
        self.ui = ui; svc = ui.svc
        inner = QWidget(); v = QVBoxLayout(inner); v.setContentsMargins(20, 10, 20, 14); v.setSpacing(12)
        v.addWidget(lbl("SETTINGS", "h2"))
        lp = QFrame(); lp.setObjectName("panel"); ll = QHBoxLayout(lp); ll.setContentsMargins(20, 12, 20, 12); ll.setSpacing(12)
        ll.addWidget(lbl("LANGUAGE", None)); self.langbox = QComboBox()
        for _c, _n in xl.LANGS:
            self.langbox.addItem(_n, _c)
        self.langbox.setCurrentIndex(max(0, [c for c, _n in xl.LANGS].index(xl.CURRENT)))
        self.langbox.currentIndexChanged.connect(lambda i: self.ui.set_language(self.langbox.itemData(i)))
        ll.addWidget(self.langbox); ll.addStretch(1); v.addWidget(lp)   # 3.9 LANGUAGE switch
        p = QFrame(); p.setObjectName("panel"); pl = QVBoxLayout(p); pl.setContentsMargins(20, 16, 20, 16); pl.setSpacing(10)
        modern_shadow(p, 26, 7, 120)   # 3.9 visual refresh
        pl.addWidget(lbl("Library folder (EX CONNECT zip installs)", None))
        r = QHBoxLayout(); self.lib = QLineEdit(svc.library_dir()); r.addWidget(self.lib, 1)
        b = QPushButton("Browse…"); b.clicked.connect(self.browse); r.addWidget(b); pl.addLayout(r)
        pl.addWidget(lbl("Install method", None))
        self.method = QComboBox(); self.method.addItems(["Setup installer, silent (recommended)", "Portable zip into the library folder"])
        self.method.setCurrentIndex(0 if svc.settings.get("method", "setup") == "setup" else 1); pl.addWidget(self.method)
        self.startup = QCheckBox("Launch HYPERION DIGITAL EX when Windows starts"); self.startup.setChecked(bool(svc.settings.get("startup"))); pl.addWidget(self.startup)
        sv = QPushButton("Save settings"); sv.setObjectName("primary"); sv.clicked.connect(self.save); sv.setFixedWidth(200); pl.addWidget(sv)
        v.addWidget(p)
        u = QFrame(); u.setObjectName("panel"); ul = QVBoxLayout(u); ul.setContentsMargins(20, 16, 20, 16)
        modern_shadow(u, 26, 7, 120)   # 3.9 visual refresh
        ul.addWidget(lbl("HYPERION DIGITAL EX  v%s" % APP_VERSION, None))
        self.ust = lbl("", "muted", True); ul.addWidget(self.ust)
        ub = QPushButton("Check for updates"); ub.clicked.connect(ui.check_self_update); ub.setFixedWidth(200); ul.addWidget(ub)
        ul.addWidget(lbl(COPYRIGHT, "small"))
        v.addWidget(u); v.addStretch(1)
        lay = QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.addWidget(scroll(inner))

    def browse(self):
        d = QFileDialog.getExistingDirectory(self, "Library folder", self.lib.text())
        if d:
            self.lib.setText(os.path.normpath(d))

    def save(self):
        s = self.ui.svc.settings
        s["library"] = self.lib.text().strip() or os.path.join(self.ui.svc.dir, "library")
        s["method"] = "setup" if self.method.currentIndex() == 0 else "zip"
        s["startup"] = self.startup.isChecked(); set_startup(s["startup"])
        self.ui.svc.save(); self.ui.svc.scan(); self.ui.refresh_all()
        QMessageBox.information(self, APP_NAME, "Settings saved.")


def set_startup(on):
    if not xc.WIN or not getattr(sys, "frozen", False):
        return
    import winreg
    k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE)
    if on:
        winreg.SetValueEx(k, APP_NAME, 0, winreg.REG_SZ, '"%s" --minimized' % sys.executable)
    else:
        try:
            winreg.DeleteValue(k, APP_NAME)
        except OSError:
            pass


# ---------------------------------------------------------------- EX PROFILE
def known_downloads():
    """The user's Downloads folder (Windows Known Folder, falling back to %USERPROFILE%\\Downloads)."""
    if sys.platform == "win32":
        try:
            import ctypes, uuid
            from ctypes import wintypes
            class GUID(ctypes.Structure):
                _fields_ = [("Data1", wintypes.DWORD), ("Data2", wintypes.WORD), ("Data3", wintypes.WORD), ("Data4", ctypes.c_ubyte * 8)]
            u = uuid.UUID("{374DE290-123F-4565-9164-39C4925E467B}"); g = GUID(); ctypes.memmove(ctypes.byref(g), u.bytes_le, 16)
            p = ctypes.c_wchar_p()
            if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(g), 0, None, ctypes.byref(p)) == 0 and p.value:
                return p.value
        except Exception:
            pass
        up = os.environ.get("USERPROFILE")
        if up:
            return os.path.join(up, "Downloads")
    return xc.downloads_folder()


class Profile:
    """EX PROFILE data: profile.json + avatar.png in HDEX's app-data folder (survives the original image being moved)."""
    MAXBIO = 200

    def __init__(self, svc):
        self.dir = os.path.join(svc.dir, "profile"); os.makedirs(self.dir, exist_ok=True)
        self.path = os.path.join(self.dir, "profile.json"); self.avatar_path = os.path.join(self.dir, "avatar.png")
        try:
            with open(self.path, encoding="utf-8") as f:
                self.data = json.load(f)
        except Exception:
            self.data = {}
        if not isinstance(self.data, dict):
            self.data = {}
        self.data.setdefault("name", os.environ.get("USERNAME") or os.environ.get("USER") or "Player")
        self.data.setdefault("bio", "")
        self.data.setdefault("member_since", time.strftime("%Y-%m-%d"))
        self.data.setdefault("saved", False)
        if not os.path.exists(self.path):
            self.save()

    def save(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=1, ensure_ascii=False)
        os.replace(tmp, self.path)

    def has_avatar(self):
        return os.path.exists(self.avatar_path)

    def avatar(self, size):
        p = QPixmap(self.avatar_path) if self.has_avatar() else QPixmap()
        if p.isNull():
            p = default_avatar(self.data.get("name", "?"))
        return circle_pix(p, size)


def default_avatar(name, s=256):
    out = QPixmap(s, s); out.fill(Qt.transparent)
    qp = QPainter(out); qp.setRenderHint(QPainter.Antialiasing)
    g = QLinearGradient(0, 0, s, s); g.setColorAt(0, QColor("#2b6a1a")); g.setColorAt(1, QColor("#50af32")); qp.fillRect(0, 0, s, s, g)
    f = QFont("Segoe UI", int(s * 0.36)); f.setWeight(QFont.Black); qp.setFont(f); qp.setPen(QColor("#ffffff"))
    ini = "".join(w[0] for w in (name or "?").split()[:2]).upper() or "?"
    qp.drawText(QRectF(0, 0, s, s), Qt.AlignCenter, ini); qp.end()
    return out


def circle_pix(p, size):
    s = p.scaled(size, size, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
    s = s.copy((s.width() - size) // 2, (s.height() - size) // 2, size, size)
    out = QPixmap(size, size); out.fill(Qt.transparent)
    qp = QPainter(out); qp.setRenderHint(QPainter.Antialiasing)
    path = QPainterPath(); path.addEllipse(QRectF(0, 0, size, size)); qp.setClipPath(path); qp.drawPixmap(0, 0, s)
    qp.setClipping(False); qp.setPen(QPen(QColor(ACCENT), max(2, size // 40))); qp.setBrush(Qt.NoBrush)
    qp.drawEllipse(QRectF(1, 1, size - 2, size - 2)); qp.end()
    return out


def load_square_image(path, size=256, max_bytes=60 * 1024 * 1024):
    """Load an image file safely (size cap, decode check, huge images scaled while reading), centre-crop square, resize."""
    from PySide6.QtGui import QImageReader, QImage
    if not os.path.isfile(path):
        raise ValueError("The file could not be found.")
    if os.path.getsize(path) > max_bytes:
        raise ValueError("That image is too large (over 60 MB).")
    r = QImageReader(path); r.setAutoTransform(True)
    sz = r.size()
    if not sz.isValid() or sz.width() <= 0 or sz.height() <= 0:
        raise ValueError("That file is not a picture HYPERION DIGITAL EX can read.")
    if max(sz.width(), sz.height()) > 4096:            # huge images: let the decoder scale them down
        k = 4096.0 / max(sz.width(), sz.height()); r.setScaledSize(QSize(max(1, int(sz.width() * k)), max(1, int(sz.height() * k))))
    img = r.read()
    if img.isNull():
        raise ValueError("That picture could not be opened (%s)." % (r.errorString() or "unknown error"))
    s = min(img.width(), img.height())
    img = img.copy((img.width() - s) // 2, (img.height() - s) // 2, s, s).scaled(size, size, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
    return img.convertToFormat(QImage.Format_ARGB32)


class EditProfileDialog(QDialog):
    PIC_FILTER = "Pictures (*.png *.jpg *.jpeg *.webp *.gif *.bmp)"

    def __init__(self, main):
        super().__init__(main)
        self.main = main; self.pr = main.profile; self.new_img = None
        self.setWindowTitle("Edit EX ACCOUNT"); self.setModal(True); self.setFixedWidth(560)
        self.setStyleSheet("QDialog{background:%s;border:1px solid %s} QPlainTextEdit{background:%s;border:1px solid %s;border-radius:6px;padding:6px;color:%s}" % (PANEL, LINE, PANEL2, LINE, FG))
        v = QVBoxLayout(self); v.setContentsMargins(26, 22, 26, 20); v.setSpacing(12)
        v.addWidget(lbl("EDIT EX ACCOUNT", "h2"))
        top = QHBoxLayout(); top.setSpacing(18)
        self.pic = QLabel(); self.pic.setFixedSize(128, 128); top.addWidget(self.pic, 0, Qt.AlignTop)
        pc = QVBoxLayout(); pc.setSpacing(6)
        self.choose = QPushButton("Choose picture"); self.choose.setObjectName("primary"); self.choose.setCursor(Qt.PointingHandCursor); self.choose.clicked.connect(self.pick)
        pc.addWidget(self.choose)
        self.picinfo = lbl("PNG, JPG, WEBP, GIF or BMP from your Downloads folder. It is cropped to a square.", "small", True); pc.addWidget(self.picinfo)
        pc.addStretch(1); top.addLayout(pc, 1); v.addLayout(top)
        v.addWidget(lbl("DISPLAY NAME", "small"))
        self.name = QLineEdit(self.pr.data.get("name", "")); self.name.setMaxLength(32); self.name.textChanged.connect(self.validate); v.addWidget(self.name)
        self.name_err = lbl("A display name is required.", "small"); self.name_err.setStyleSheet("color:%s" % RED); v.addWidget(self.name_err)
        v.addWidget(lbl("BIO (OPTIONAL)", "small"))
        from PySide6.QtWidgets import QPlainTextEdit
        self.bio = QPlainTextEdit(self.pr.data.get("bio", "")); self.bio.setFixedHeight(90); self.bio.textChanged.connect(self.on_bio); v.addWidget(self.bio)
        self.count = lbl("", "small"); self.count.setAlignment(Qt.AlignRight); v.addWidget(self.count)
        br = QHBoxLayout(); br.addStretch(1)
        cancel = QPushButton("Cancel"); cancel.setObjectName("ghost"); cancel.setCursor(Qt.PointingHandCursor); cancel.clicked.connect(self.reject); br.addWidget(cancel)
        self.savebtn = QPushButton("SAVE"); self.savebtn.setObjectName("primary"); self.savebtn.setCursor(Qt.PointingHandCursor); self.savebtn.clicked.connect(self.do_save); br.addWidget(self.savebtn)
        v.addLayout(br)
        self.show_pic(); self.on_bio(); self.validate()

    def show_pic(self):
        if self.new_img is not None:
            self.pic.setPixmap(circle_pix(QPixmap.fromImage(self.new_img), 128))
        else:
            self.pic.setPixmap(self.pr.avatar(128))

    def pick(self):
        path, _ = QFileDialog.getOpenFileName(self, "Choose a profile picture", known_downloads(), self.PIC_FILTER)
        if path:
            self.use_file(path)

    def use_file(self, path):
        try:
            self.new_img = load_square_image(path)
            self.picinfo.setText("Selected: %s" % os.path.basename(path)); self.picinfo.setStyleSheet("")
        except Exception as e:
            self.new_img = None
            self.picinfo.setText(str(e) if isinstance(e, ValueError) else "That picture could not be opened."); self.picinfo.setStyleSheet("color:%s" % RED)
        self.show_pic()

    def on_bio(self):
        t = self.bio.toPlainText()
        if len(t) > Profile.MAXBIO:
            self.bio.blockSignals(True); self.bio.setPlainText(t[:Profile.MAXBIO]); self.bio.blockSignals(False)
            c = self.bio.textCursor(); c.movePosition(c.MoveOperation.End); self.bio.setTextCursor(c); t = t[:Profile.MAXBIO]
        self.count.setText("%d / %d" % (len(t), Profile.MAXBIO))

    def validate(self):
        ok = bool(self.name.text().strip()); self.name_err.setVisible(not ok); self.savebtn.setEnabled(ok)
        return ok

    def do_save(self):
        if not self.validate():
            return
        if self.new_img is not None:
            tmp = self.pr.avatar_path + ".tmp.png"
            if not self.new_img.save(tmp, "PNG"):
                QMessageBox.warning(self, APP_NAME, "The picture could not be saved."); return
            os.replace(tmp, self.pr.avatar_path)
        self.pr.data["name"] = self.name.text().strip(); self.pr.data["bio"] = self.bio.toPlainText().strip()[:Profile.MAXBIO]
        self.pr.data["saved"] = True; self.pr.save()
        self.accept(); self.main.on_profile_saved()


class ProfilePage(QWidget):
    def __init__(self, ui):
        super().__init__()
        self.ui = ui
        self.inner = QWidget(); self.v = QVBoxLayout(self.inner); self.v.setContentsMargins(20, 10, 20, 14); self.v.setSpacing(18)
        lay = QVBoxLayout(self); lay.setContentsMargins(0, 0, 0, 0); lay.addWidget(scroll(self.inner))
        self._sig = None

    def refresh(self):
        svc = self.ui.svc; pr = self.ui.profile
        recent = sorted([(t, aid) for aid, t in svc.state.get("last_played", {}).items() if aid in svc.catalog], reverse=True)
        pins = svc.library_pinned(); rec_ids = [aid for _t, aid in recent][:4] or [aid for aid in sorted(svc.installed, key=lambda x: (0 if x in pins else 1, pins.index(x) if x in pins else 0)) if aid in svc.catalog][:4]
        sig = (json.dumps(pr.data, sort_keys=True), pr.has_avatar() and os.path.getmtime(pr.avatar_path), tuple(sorted(svc.installed)), tuple(rec_ids), svc.online,
               int(sum(svc.state.get("playtime", {}).values()) // 60))
        if sig == self._sig:
            return
        self._sig = sig; clear_layout(self.v)
        head = QFrame(); head.setObjectName("card"); hl = QHBoxLayout(head); hl.setContentsMargins(18, 14, 18, 14); hl.setSpacing(28)
        modern_shadow(head)   # 3.9 visual refresh
        av = QLabel(); av.setPixmap(pr.avatar(176)); hl.addWidget(av, 0, Qt.AlignTop)
        col = QVBoxLayout(); col.setSpacing(6)
        k = lbl("EX ACCOUNT"); k.setStyleSheet("background:transparent;color:%s;font-weight:800;letter-spacing:2px;font-size:12px" % ACCENT); col.addWidget(k)
        n = lbl(pr.data.get("name", "")); n.setStyleSheet("background:transparent;font-size:26px;font-weight:900"); col.addWidget(n)
        on = svc.online
        b = lbl("\u25CF  EX CONNECT  \u00b7  %s" % {True: "Online", False: "Offline", None: "Connecting"}[on])
        b.setStyleSheet("background:%s;color:#0e0f0e;font-weight:800;font-size:11px;border-radius:10px;padding:3px 12px" % ("#50af32" if on else (ORANGE if on is None else MUTED)))
        b.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed); br = QHBoxLayout(); br.addWidget(b); br.addStretch(1); col.addLayout(br)
        col.addWidget(lbl("Member since %s" % pr.data.get("member_since", ""), "muted"))
        bio = pr.data.get("bio", "").strip()
        if bio:
            bl = lbl(bio, None, True); bl.setStyleSheet("background:transparent;font-size:14px;color:#e2e5e2"); bl.setMaximumWidth(640); col.addWidget(bl)
        col.addStretch(1)
        eb = QPushButton("EDIT EX ACCOUNT"); eb.setObjectName("primary"); eb.setCursor(Qt.PointingHandCursor); eb.clicked.connect(self.ui.edit_profile)
        er = QHBoxLayout(); er.addWidget(eb); er.addStretch(1); col.addLayout(er)
        hl.addLayout(col, 1); self.v.addWidget(head)
        # stats
        games = [a for a in svc.installed if a in svc.catalog and svc.catalog[a]["category"] == GAMES]
        total = sum(svc.state.get("playtime", {}).values())
        st = QHBoxLayout(); st.setSpacing(16)
        for title, val in (("GAMES INSTALLED", str(len(games))), ("APPS & GAMES INSTALLED", str(len([a for a in svc.installed if a in svc.catalog]))),
                           ("TOTAL PLAY TIME", xc.human_time(total) if total else "\u2014")):
            c = QFrame(); c.setObjectName("card"); cl = QVBoxLayout(c); cl.setContentsMargins(20, 14, 20, 14)
            modern_shadow(c)   # 3.9 visual refresh
            t = lbl(title, "small"); t.setStyleSheet("background:transparent"); cl.addWidget(t)
            vv = lbl(val); vv.setStyleSheet("background:transparent;font-size:26px;font-weight:900"); cl.addWidget(vv); st.addWidget(c)
        st.addStretch(1); self.v.addLayout(st)
        self.v.addWidget(lbl("RECENTLY PLAYED" if recent else "YOUR GAMES & APPS", "h2"))
        row = QHBoxLayout(); row.setSpacing(16)
        if not rec_ids:
            row.addWidget(lbl("Nothing installed yet. Install a game from the store to see it here.", "muted"))
        for aid in rec_ids:
            a = svc.catalog[aid]; c = QFrame(); c.setObjectName("card"); c.setCursor(Qt.PointingHandCursor); c.setFixedWidth(260)
            modern_shadow(c)   # 3.9 visual refresh
            cl = QVBoxLayout(c); cl.setContentsMargins(0, 0, 0, 10); cl.setSpacing(4)
            im = QLabel(); im.setPixmap(capsule_pix(aid, 258, 145, 7)); cl.addWidget(im)
            t = lbl(a["name"]); t.setStyleSheet("background:transparent;font-weight:800;padding:0 12px"); cl.addWidget(t)
            lp = svc.state.get("last_played", {}).get(aid)
            s = lbl(("Last played %s" % time.strftime("%d %b %Y", time.localtime(lp))) if lp else ("Play time %s" % xc.human_time(svc.playtime(aid)) if svc.playtime(aid) else "Installed"), "small")
            s.setStyleSheet("background:transparent;padding:0 12px"); cl.addWidget(s)
            c.mousePressEvent = lambda e, aid=aid: self.ui.open_library(aid)
            row.addWidget(c)
        row.addStretch(1); self.v.addLayout(row); self.v.addStretch(1)


class GameUpdateDialog(QDialog):
    """'Update available' popup for installed games/apps with a newer release: Update (one click) or Later."""

    def __init__(self, main, ups):
        super().__init__(main)
        self.main = main; svc = main.svc
        self.setWindowTitle("Update available"); self.setModal(False); self.setFixedWidth(560)
        self.setStyleSheet("QDialog{background:%s;border:1px solid %s}" % (PANEL, LINE))
        v = QVBoxLayout(self); v.setContentsMargins(26, 24, 26, 22); v.setSpacing(12)
        k = lbl("UPDATE AVAILABLE", "h2"); k.setStyleSheet("color:%s;font-size:12px;font-weight:800;letter-spacing:2px" % ORANGE); v.addWidget(k)
        for aid in ups:
            a = svc.catalog[aid]; row = QHBoxLayout(); row.setSpacing(14)
            ic = QLabel(); ic.setPixmap(pix(art(aid, "icon.png")).scaled(64, 64, Qt.KeepAspectRatio, Qt.SmoothTransformation)); row.addWidget(ic, 0, Qt.AlignTop)
            col = QVBoxLayout(); col.setSpacing(2)
            t = lbl("%s v%s" % (a["name"], svc.latest_version(aid)), None, True); t.setStyleSheet("font-size:19px;font-weight:900"); col.addWidget(t)
            old = ", ".join(v_ or "?" for _k, _e, v_ in svc.outdated_copies(aid)) or (svc.installed.get(aid) or {}).get("version", "?")
            col.addWidget(lbl("You have v%s. EX CONNECT downloads and installs the update in the background." % old, "muted", True))
            row.addLayout(col, 1); v.addLayout(row)
        br = QHBoxLayout(); br.addStretch(1)
        later = QPushButton("Later"); later.setObjectName("ghost"); later.setCursor(Qt.PointingHandCursor); later.clicked.connect(self.close); br.addWidget(later)
        up = QPushButton("\u2B06  Update" if len(ups) == 1 else "\u2B06  Update all"); up.setObjectName("primary"); up.setProperty("mode", "update"); up.setCursor(Qt.PointingHandCursor)
        up.clicked.connect(lambda: ([svc.install(x, update=True) for x in ups], self.close(), main.refresh_all()))
        br.addWidget(up); v.addLayout(br)


class UpdateIcon(QWidget):
    """3.9: Xbox-style download icon drawn in code: white downward arrow over a short tray line, inside a circle with an
    Xbox-green ring. While downloading the ring fills clockwise as a progress ring; when done it shows a checkmark."""

    def __init__(self, size=64, parent=None):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self.frac = 0.0; self.state = "idle"   # idle | downloading | done

    def set_progress(self, f):
        self.frac = max(0.0, min(1.0, f)); self.state = "downloading"; self.update()

    def set_done(self):
        self.state = "done"; self.frac = 1.0; self.update()

    def set_idle(self):
        self.state = "idle"; self.frac = 0.0; self.update()

    def paintEvent(self, e):
        qp = QPainter(self); qp.setRenderHint(QPainter.Antialiasing)
        s = min(self.width(), self.height()); m = max(2.0, s * 0.07)
        rect = QRectF(m, m, s - 2 * m, s - 2 * m)
        qp.setPen(Qt.NoPen); qp.setBrush(QColor("#0b1a0b")); qp.drawEllipse(rect)
        ring = QColor("#3fbf3f")
        pw = max(2.0, s * 0.07)
        qp.setBrush(Qt.NoBrush)
        qp.setPen(QPen(QColor("#244024"), pw, Qt.SolidLine, Qt.RoundCap)); qp.drawEllipse(rect)
        if self.state == "idle":
            qp.setPen(QPen(ring, pw, Qt.SolidLine, Qt.RoundCap)); qp.drawEllipse(rect)
        elif self.frac > 0:
            qp.setPen(QPen(ring, pw, Qt.SolidLine, Qt.RoundCap))
            qp.drawArc(rect, 90 * 16, -int(360 * 16 * self.frac))
        qp.setPen(QPen(QColor("#ffffff"), max(2.0, s * 0.075), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        cx, cy = s / 2, s / 2
        if self.state == "done":
            path = QPainterPath(); path.moveTo(cx - s * 0.17, cy + s * 0.01); path.lineTo(cx - s * 0.04, cy + s * 0.14); path.lineTo(cx + s * 0.19, cy - s * 0.13)
            qp.drawPath(path)
        else:
            qp.drawLine(QPointF(cx, cy - s * 0.20), QPointF(cx, cy + s * 0.08))
            path = QPainterPath(); path.moveTo(cx - s * 0.12, cy - s * 0.03); path.lineTo(cx, cy + s * 0.10); path.lineTo(cx + s * 0.12, cy - s * 0.03)
            qp.drawPath(path)
            qp.drawLine(QPointF(cx - s * 0.17, cy + s * 0.21), QPointF(cx + s * 0.17, cy + s * 0.21))


class UpdateDialog(QDialog):
    """3.9: Xbox-style 'Update available' panel for HYPERION DIGITAL EX itself. Update now downloads in the background
    (delta update for the installed copy when possible, otherwise the full Setup / portable exe, resumable and parallel),
    shows progress (MB done / total, speed), then offers 'Restart to update'. Later hides it; the download continues."""
    prog = Signal(float, str)
    failed = Signal(str)
    ready = Signal(str)
    sized = Signal(str)

    def __init__(self, main, lj):
        super().__init__(main)
        self.main, self.lj = main, lj
        self.setWindowTitle("HYPERION UPDATER"); self.setModal(False); self.setFixedWidth(600)
        self.setStyleSheet("QDialog{background:#101210;border:1px solid #2a3a26;border-top:4px solid #3fbf3f;}"
                           "QPushButton#xboxprimary{background:#107c10;border:none;border-radius:4px;color:#ffffff;font-size:14px;font-weight:800;padding:9px 26px}"
                           "QPushButton#xboxprimary:hover{background:#1a9a1a} QPushButton#xboxprimary:disabled{background:#2a3a2a;color:#9a9f9a}"
                           "QPushButton#xboxghost{background:#1f231f;border:1px solid #3a403a;border-radius:4px;color:#eceeec;font-size:14px;font-weight:700;padding:9px 26px}"
                           "QPushButton#xboxghost:hover{background:#2a302a}"
                           "QProgressBar#xboxbar{background:#1c201c;border:none;border-radius:3px;} QProgressBar#xboxbar::chunk{background:#3fbf3f;border-radius:3px}")
        v = QVBoxLayout(self); v.setContentsMargins(30, 26, 30, 24); v.setSpacing(12)
        top = QHBoxLayout(); top.setSpacing(18)
        self.icon = UpdateIcon(72); top.addWidget(self.icon, 0, Qt.AlignTop)
        col = QVBoxLayout(); col.setSpacing(4)
        k = lbl("HYPERION UPDATER  \u00b7  UPDATE AVAILABLE", "h2"); k.setStyleSheet("color:#3fbf3f;font-size:12px;font-weight:800;letter-spacing:2px;background:transparent"); col.addWidget(k)
        t = lbl("HYPERION DIGITAL EX v%s" % lj.get("version"), None, True); t.setStyleSheet("font-size:24px;font-weight:900;color:#ffffff;background:transparent"); col.addWidget(t)
        self.sub = lbl("You have v%s." % APP_VERSION, "muted", True); self.sub.setStyleSheet("color:#b9beb9;font-size:12px;background:transparent"); col.addWidget(self.sub)
        top.addLayout(col, 1); v.addLayout(top)
        nb = QFrame(); nb.setStyleSheet("QFrame{background:#171a17;border:1px solid #262b26;border-radius:6px}")
        nl = QVBoxLayout(nb); nl.setContentsMargins(16, 10, 16, 12); nl.setSpacing(3)
        w = lbl("WHAT'S NEW", "small"); w.setStyleSheet("background:transparent"); nl.addWidget(w)
        notes = lj.get("notes_list") if isinstance(lj.get("notes_list"), list) else None
        if not notes:
            txt = (lj.get("notes") or "").strip()
            notes = [x.strip(" -\u2022\t") for x in re.split(r"\r?\n+", txt) if x.strip()] if txt else []
        for line in (notes or ["Improvements and fixes."])[:8]:
            n = lbl("\u2022  " + str(line), None, True); n.setStyleSheet("font-size:13px;color:#d3d7d3;background:transparent"); nl.addWidget(n)
        v.addWidget(nb)
        self.bar = QProgressBar(); self.bar.setObjectName("xboxbar"); self.bar.setRange(0, 1000); self.bar.setTextVisible(False); self.bar.setFixedHeight(6); self.bar.hide(); v.addWidget(self.bar)
        self.info = lbl("", "small", True); self.info.setStyleSheet("color:#b9beb9;font-size:12px"); self.info.hide(); v.addWidget(self.info)
        row = QHBoxLayout(); row.setSpacing(10); row.addStretch(1)
        self.later = QPushButton("Later"); self.later.setObjectName("xboxghost"); self.later.setCursor(Qt.PointingHandCursor); self.later.setMinimumWidth(120); self.later.clicked.connect(self.on_later); row.addWidget(self.later)
        self.go = QPushButton("Update now"); self.go.setObjectName("xboxprimary"); self.go.setCursor(Qt.PointingHandCursor); self.go.setMinimumWidth(190); self.go.clicked.connect(self.on_go); row.addWidget(self.go)
        v.addLayout(row)
        self.prog.connect(self.on_prog); self.failed.connect(self.on_fail); self.ready.connect(self.on_ready); self.sized.connect(self.on_sized)
        self.cancel_flag = False; self.state = "idle"; self.result = None
        import threading
        threading.Thread(target=self.probe_size, daemon=True).start()
        if main.upd_ready and main.upd_ready.get("version") == lj.get("version"):
            self.result = main.upd_ready; QTimer.singleShot(0, lambda: self.on_ready(main.upd_ready["text"]))

    def is_portable(self):
        return getattr(sys, "frozen", False) and not xd.install_dir()

    def probe_size(self):
        lj = self.lj
        try:
            if xd.install_dir() and lj.get("manifest_url"):
                man = xd.fetch_manifest(lj["manifest_url"])
                changed, _extra = xd.local_state(xd.install_dir(), man["files"])
                size = sum(f["size"] for f in changed)
                self.sized.emit("HYPERION UPDATER  \u00b7  %s to download (%d of %d files changed)" % (xc.human(size), len(changed), len(man["files"])))
                return
            url = (lj.get("portable_url") if self.is_portable() else None) or lj.get("installer_url") or lj.get("url")
            size, _r = xd.remote_size(url) if url else (None, False)
            self.sized.emit("Full download  \u00b7  %s%s" % (xc.human(size) if size else "size unknown", "  \u00b7  portable" if self.is_portable() else ""))
        except Exception:
            pass

    def on_sized(self, text):
        if self.state == "idle":
            self.sub.setText("You have v%s.   %s" % (APP_VERSION, text))

    def on_later(self):
        self.main.update_dismissed = True; self.hide()

    def closeEvent(self, e):
        self.main.update_dismissed = True; e.accept()

    def on_prog(self, f, text):
        self.bar.setValue(int(f * 1000)); self.info.setText(text)
        self.icon.set_progress(f); self.main.update_badge_progress(f)

    def on_fail(self, msg):
        self.state = "idle"; self.icon.set_idle(); self.main.update_badge_progress(None)
        self.info.setText(msg); self.info.show(); self.go.setEnabled(True); self.go.setText("Try again"); self.later.setEnabled(True)

    def on_ready(self, text):
        self.state = "ready"; self.icon.set_done()
        self.bar.setValue(1000); self.bar.show(); self.info.setText(text); self.info.show()
        self.go.setEnabled(True); self.go.setText("Restart to update"); self.later.setText("Later")
        self.main.update_badge_ready()

    def on_go(self):
        if self.state == "ready":
            return self.apply_now()
        if self.state == "downloading":
            return
        self.start()

    def start(self):
        self.state = "downloading"
        self.go.setEnabled(False); self.go.setText("Downloading\u2026"); self.bar.show(); self.info.show(); self.cancel_flag = False
        self.icon.set_progress(0)
        import threading
        threading.Thread(target=self.run, daemon=True).start()

    def run(self):
        lj = self.lj; ver = lj.get("version")
        root = xd.install_dir()
        if root and lj.get("manifest_url") and lj.get("files_url") and not os.environ.get("HDX_NO_DELTA"):
            try:
                def pr(done, total, speed, nfiles):
                    self.prog.emit(done / total if total else 1.0, "HYPERION UPDATER  \u00b7  downloading  \u00b7  %s of %s  \u00b7  %s/s  \u00b7  %d file%s" % (
                        xc.human(done), xc.human(total), xc.human(speed), nfiles, "" if nfiles == 1 else "s"))
                r = xd.prepare(root, self.main.svc.dir, lj["manifest_url"], lj["files_url"], ver, progress=pr, cancel=lambda: self.cancel_flag)
                self.result = {"kind": "delta", "version": ver, "stage": r["stage"],
                               "text": "HYPERION UPDATER  \u00b7  ready to install  \u00b7  %s downloaded in %.1f s  \u00b7  %d file%s" % (
                                   xc.human(r["bytes"]), r["seconds"], len(r["changed"]), "" if len(r["changed"]) == 1 else "s")}
                self.main.upd_ready = self.result
                return self.ready.emit(self.result["text"])
            except InterruptedError:
                return
            except Exception as e:
                self.prog.emit(0, "HYPERION UPDATER  \u00b7  small update not possible (%s). Downloading the full update\u2026" % (str(e)[:80] or type(e).__name__))
        return self.run_full()

    def run_full(self):
        lj = self.lj
        portable = self.is_portable()
        url = (lj.get("portable_url") if portable else None) or lj.get("installer_url") or lj.get("url")
        if not url:
            return self.failed.emit("No download is listed for this update.")
        name = url.rsplit("/", 1)[-1]
        dl = os.path.join(self.main.svc.dir, "downloads"); os.makedirs(dl, exist_ok=True)
        part = os.path.join(dl, name + ".part"); final = part[:-5]
        sha = size = None
        try:
            m = re.search(r"/releases/download/([^/]+)/", url)
            rel = xc.fetch_json("https://api.github.com/repos/Teobokki/%s/releases/tags/%s" % (xc.SELF_REPO, m.group(1)))
            for a in rel.get("assets", []):
                if a["name"] == name:
                    sha = (a.get("digest") or "").replace("sha256:", "") or None; size = a.get("size")
        except Exception:
            pass
        is_port_dl = portable and url == lj.get("portable_url")
        label = "HYPERION UPDATER  \u00b7  downloading portable update" if is_port_dl else "HYPERION UPDATER  \u00b7  downloading full update"

        def pr(done, total, speed):
            left = ("  \u00b7  %s left" % xc.human(max((total or 0) - done, 0))) if total else ""
            self.prog.emit(done / total if total else 0, "%s  \u00b7  %s of %s%s  \u00b7  %s/s" % (label, xc.human(done), xc.human(total), left, xc.human(speed)))
        try:
            if not size:
                size, _r = xd.remote_size(url)
            try:
                xd.parallel_download(url, part, size, progress=pr, cancel=lambda: self.cancel_flag)
            except InterruptedError:
                return
            except Exception:
                xd.single_download(url, part, size, progress=pr, cancel=lambda: self.cancel_flag)
        except InterruptedError:
            return
        except Exception as e:
            return self.failed.emit("Download failed (%s). Press Try again." % type(e).__name__)
        self.prog.emit(1, "Verifying SHA-256\u2026")
        if (sha and xd.sha256_file(part) != sha.lower()) or (size and os.path.getsize(part) != size):
            os.remove(part); return self.failed.emit("Verification failed (the download was corrupted). Press Try again.")
        os.replace(part, final)
        self.result = {"kind": "portable" if is_port_dl else "setup", "version": lj.get("version"),
                       "file": final, "text": "HYPERION UPDATER  \u00b7  ready to install  \u00b7  %s downloaded and verified" % xc.human(os.path.getsize(final))}
        self.main.upd_ready = self.result
        self.ready.emit(self.result["text"])

    def apply_now(self):
        r = self.result or self.main.upd_ready
        if not r:
            return
        exe = sys.executable
        try:
            if r["kind"] == "delta":
                xd.launch_helper(xd.helper_script(r["stage"], exe, os.getpid()), r["stage"])
            else:
                bat = os.path.join(self.main.svc.dir, "self_update.cmd")
                if r["kind"] == "portable":
                    body = 'ping 127.0.0.1 -n 3 >nul\r\nmove /y "%s" "%s" >nul\r\nstart "" "%s"\r\n' % (r["file"], exe, exe)
                else:
                    inst = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "HYPERION DIGITAL EX", "HYPERION DIGITAL EX.exe")
                    relaunch = exe if xd.install_dir() else inst
                    body = ('ping 127.0.0.1 -n 3 >nul\r\n"%s" /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /CLOSEAPPLICATIONS\r\n'
                            'start "" "%s"\r\n' % (r["file"], relaunch))
                with open(bat, "w") as f:
                    f.write("@echo off\r\n" + body)
                if os.environ.get("HDX_UPDATE_DRYRUN"):
                    return self.info.setText("Dry run: verified, would run %s" % bat)
                subprocess.Popen(["cmd", "/c", bat], creationflags=xc.CREATE_NO_WINDOW | 0x00000008 | 0x00000200, close_fds=True,
                                 env=xc.clean_env(), cwd=xc.safe_cwd())
            if os.environ.get("HDX_UPDATE_DRYRUN"):
                return self.info.setText("Dry run: would apply %s" % r["kind"])
            self.main.svc.save()
            os._exit(0)
        except Exception as e:
            self.failed.emit("Could not start the update: %s" % e)


class GameOverlay(QWidget):
    """3.9 in-game overlay (Esc toggles it while an HDE-launched game is focused). Recording is done by EX CREATOR STUDIO."""

    def __init__(self, ui):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.ui = ui; self.aid = None
        self.setAttribute(Qt.WA_TranslucentBackground); self.setFixedSize(460, 330)
        outer = QVBoxLayout(self); outer.setContentsMargins(0, 0, 0, 0)
        panel = QFrame(); panel.setObjectName("ovpanel")
        panel.setStyleSheet("QFrame#ovpanel{background:rgba(14,16,14,0.94);border:1px solid rgba(80,175,50,0.75);border-radius:10px}")
        outer.addWidget(panel)
        v = QVBoxLayout(panel); v.setContentsMargins(22, 16, 22, 18); v.setSpacing(8)
        top = QHBoxLayout(); k = lbl("IN-GAME OVERLAY", "small"); k.setStyleSheet("background:transparent;color:%s;font-weight:800;letter-spacing:2px" % ACCENT)
        top.addWidget(k); top.addStretch(1)
        self.clock = lbl("", None); self.clock.setStyleSheet("background:transparent;color:#d3d7d3;font-weight:700"); top.addWidget(self.clock); v.addLayout(top)
        self.title = lbl("", None, True); self.title.setStyleSheet("background:transparent;color:#ffffff;font-size:24px;font-weight:900"); v.addWidget(self.title)
        self.rec = QPushButton(); self.rec.setObjectName("primary"); self.rec.setCursor(Qt.PointingHandCursor); self.rec.setMinimumHeight(52)
        f = self.rec.font(); f.setPointSize(13); self.rec.setFont(f); self.rec.clicked.connect(self.record); v.addWidget(self.rec)
        self.note = lbl("", "muted", True); self.note.setStyleSheet("background:transparent;color:#b9beb9;font-size:11px"); v.addWidget(self.note)
        row = QHBoxLayout()
        self.openb = QPushButton("Open recordings"); self.openb.setCursor(Qt.PointingHandCursor); self.openb.clicked.connect(self.open_recordings); row.addWidget(self.openb)
        row.addStretch(1)
        cb = QPushButton("Close"); cb.setCursor(Qt.PointingHandCursor); cb.clicked.connect(self.hide); row.addWidget(cb)
        v.addStretch(1); v.addLayout(row)
        hint = lbl("Esc opens and closes this overlay", "small"); hint.setStyleSheet("background:transparent"); v.addWidget(hint)
        self.timer = QTimer(self, interval=1000, timeout=self.tick)

    def tick(self):
        self.clock.setText(time.strftime("%H:%M"))

    def show_for(self, aid):
        self.aid = aid
        self.title.setText((self.ui.svc.catalog.get(aid) or {}).get("name", ""))
        self.refresh(); self.tick(); self.timer.start()
        scr = QApplication.primaryScreen().availableGeometry()
        self.move(scr.center().x() - self.width() // 2, scr.center().y() - self.height() // 2)
        if xl.CURRENT != "en":
            xl_retranslate()
        self.show(); self.raise_()

    def state(self):
        exe = xov.ecs_exe()
        if not exe:
            return "missing", None
        if not xov.ecs_supports_overlay(exe):
            return "old", exe
        return "ok", exe

    def refresh(self):
        st, _exe = self.state()
        rst = xov.read_status() or {}
        if st == "ok":
            self.rec.setText("STOP RECORDING" if rst.get("recording") else "RECORD")
            self.rec.setEnabled(True)
            self.note.setText("Recording with EX CREATOR STUDIO" if rst.get("recording") else "Screen recording with EX CREATOR STUDIO")
        elif st == "old":
            self.rec.setText("Update EX CREATOR STUDIO"); self.note.setText("Recording from this overlay needs EX CREATOR STUDIO 1.6.4 or newer.")
        else:
            self.rec.setText("Get EX CREATOR STUDIO"); self.note.setText("EX CREATOR STUDIO is not installed.")

    def record(self):
        st, exe = self.state()
        if st != "ok":
            self.hide(); self.ui.showNormal(); self.ui.raise_(); self.ui.activateWindow(); self.ui.open_product("ex-creator-studio"); return
        rst = xov.read_status() or {}
        try:
            if rst.get("recording"):
                xov.ecs_command(exe, "--record-stop")
            else:
                xov.ecs_command(exe, "--record-start")
        except Exception:
            pass
        QTimer.singleShot(800, self.ui.overlay_status_tick)

    def open_recordings(self):
        rst = xov.read_status() or {}
        f = rst.get("file")
        d = os.path.dirname(f) if isinstance(f, str) and f else ""
        if not d or not os.path.isdir(d):
            d = xov.recordings_dir()
        try:
            os.makedirs(d, exist_ok=True)
        except Exception:
            pass
        QDesktopServices.openUrl(QUrl.fromLocalFile(d))


class RecordingBadge(QWidget):
    """3.9: small red dot + recording timer in the top-right corner while EX CREATOR STUDIO records."""

    def __init__(self):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground); self.setAttribute(Qt.WA_ShowWithoutActivating); self.setFixedSize(118, 34)
        self.text = "00:00"

    def set_seconds(self, n):
        self.text = "%02d:%02d" % (n // 60, n % 60) if n < 3600 else "%d:%02d:%02d" % (n // 3600, (n // 60) % 60, n % 60)
        self.update()

    def show_corner(self):
        scr = QApplication.primaryScreen().geometry()
        self.move(scr.right() - self.width() - 18, scr.top() + 18)
        if not self.isVisible():
            self.show()
        self.raise_()

    def paintEvent(self, e):
        qp = QPainter(self); qp.setRenderHint(QPainter.Antialiasing)
        qp.setPen(Qt.NoPen); qp.setBrush(QColor(10, 11, 10, 215)); qp.drawRoundedRect(QRectF(0, 0, self.width(), self.height()), 8, 8)
        qp.setBrush(QColor("#e53935")); qp.drawEllipse(QRectF(12, 11, 12, 12))
        qp.setPen(QColor("#ffffff")); f = qp.font(); f.setBold(True); f.setPointSize(11); qp.setFont(f)
        qp.drawText(QRectF(32, 0, self.width() - 38, self.height()), Qt.AlignVCenter | Qt.AlignLeft, self.text)


class FriendsPage(QWidget):
    """3.9: FRIENDS - friend code (from the EX PROFILE identity key), friends list with online status, and 1:1 HYPERION CHAT.
    Messages vanish 24 hours after they were sent."""
    updated = Signal()

    def __init__(self, ui):
        super().__init__()
        self.ui = ui
        self.chat = ui.chat
        self.sel = None
        root = QHBoxLayout(self); root.setContentsMargins(20, 12, 20, 12); root.setSpacing(14)
        left = QFrame(); left.setObjectName("panel"); left.setFixedWidth(330); modern_shadow(left, 26, 7, 120)
        lv = QVBoxLayout(left); lv.setContentsMargins(14, 12, 14, 12); lv.setSpacing(8)
        lv.addWidget(lbl("FRIENDS", "h2"))
        me = QHBoxLayout(); me.setSpacing(10)
        av = QLabel(); av.setPixmap(ui.profile.avatar(40)); me.addWidget(av)
        mc = QVBoxLayout(); mc.setSpacing(0)
        nm = lbl(ui.profile.data.get("name", "Player")); nm.setStyleSheet("font-weight:800;font-size:14px"); mc.addWidget(nm)
        mc.addWidget(lbl("YOUR FRIEND CODE", "small")); me.addLayout(mc, 1); lv.addLayout(me)
        self.code = QLineEdit(self.chat.code); self.code.setReadOnly(True); self.code.setStyleSheet("font-size:10px"); lv.addWidget(self.code)
        cp = QPushButton("Copy friend code"); cp.setCursor(Qt.PointingHandCursor)
        cp.clicked.connect(lambda: (QApplication.clipboard().setText(self.chat.code), cp.setText("Copied"))); lv.addWidget(cp)
        add = QHBoxLayout(); add.setSpacing(6)
        self.inp = QLineEdit(); self.inp.setPlaceholderText("Enter a friend's code"); add.addWidget(self.inp, 1)
        ab = QPushButton("Add"); ab.setObjectName("primary"); ab.setCursor(Qt.PointingHandCursor); ab.clicked.connect(self.add_friend); add.addWidget(ab)
        lv.addLayout(add)
        self.addmsg = lbl("", "small", True); lv.addWidget(self.addmsg)
        self.list = QListWidget(); self.list.itemClicked.connect(self.pick); lv.addWidget(self.list, 1)
        root.addWidget(left)
        right = QFrame(); right.setObjectName("panel"); modern_shadow(right, 26, 7, 120)
        rv = QVBoxLayout(right); rv.setContentsMargins(16, 12, 16, 12); rv.setSpacing(8)
        hd = QHBoxLayout()
        self.title = lbl("HYPERION CHAT", "h2"); hd.addWidget(self.title); hd.addStretch(1)
        note = lbl("Messages vanish after 24h", "small"); note.setStyleSheet("color:%s;background:transparent" % ORANGE); hd.addWidget(note)
        rv.addLayout(hd)
        self.scroll_area = QScrollArea(); self.scroll_area.setWidgetResizable(True)
        self.msgs = QWidget(); self.mv = QVBoxLayout(self.msgs); self.mv.setContentsMargins(4, 4, 4, 4); self.mv.setSpacing(6); self.mv.addStretch(1)
        self.scroll_area.setWidget(self.msgs); rv.addWidget(self.scroll_area, 1)
        sr = QHBoxLayout(); sr.setSpacing(6)
        self.text = QLineEdit(); self.text.setPlaceholderText("Write a message"); self.text.returnPressed.connect(self.send); sr.addWidget(self.text, 1)
        sb = QPushButton("Send"); sb.setObjectName("primary"); sb.setCursor(Qt.PointingHandCursor); sb.clicked.connect(self.send); sr.addWidget(sb)
        rv.addLayout(sr)
        root.addWidget(right, 1)
        self.updated.connect(self.refresh)
        self.refresh()

    def add_friend(self):
        code = self.inp.text().strip()
        if not code:
            return
        self.addmsg.setText("Adding\u2026")
        import threading
        def run():
            try:
                self.chat.add_friend(code); self.ui.bridge.event.emit("chat_added", "ok")
            except Exception as e:
                self.ui.bridge.event.emit("chat_added", "Could not add: %s" % (str(e)[:80] or type(e).__name__))
        threading.Thread(target=run, daemon=True).start()

    def on_added(self, msg):
        self.addmsg.setText("Friend added." if msg == "ok" else msg)
        if msg == "ok":
            self.inp.clear()
        self.refresh()

    def pick(self, item):
        self.sel = item.data(Qt.UserRole); self.refresh()

    def refresh(self):
        cur = self.sel
        self.list.clear()
        for h, f in sorted(self.chat.data["friends"].items(), key=lambda kv: (not self.chat.online(kv[0]), kv[1].get("name", ""))):
            on = self.chat.online(h)
            it = QListWidgetItem("%s  %s%s" % ("\u25CF" if on else "\u25CB", f.get("name") or "Friend", "   (new)" if f.get("pending") else ""))
            it.setData(Qt.UserRole, h); it.setForeground(QColor("#86d36a" if on else MUTED)); self.list.addItem(it)
            if h == cur:
                self.list.setCurrentItem(it)
        if self.sel is None and self.chat.data["friends"]:
            self.sel = next(iter(self.chat.data["friends"]))
        while self.mv.count() > 1:
            it = self.mv.takeAt(0); w = it.widget()
            if w:
                w.deleteLater()
        if not self.sel:
            self.title.setText("HYPERION CHAT")
            self.mv.insertWidget(0, lbl("Add a friend with their friend code, then pick them to chat.", "muted", True))
            return
        f = self.chat.data["friends"].get(self.sel, {})
        self.title.setText("HYPERION CHAT  \u00b7  %s  \u00b7  %s" % (f.get("name") or "Friend", "ONLINE" if self.chat.online(self.sel) else "OFFLINE"))
        now = time.time()
        for m in self.chat.messages(self.sel):
            left = max(0, 24 * 3600 - (now - m["ts"]))
            hint = "%s  \u00b7  vanishes in %dh %02dm" % (time.strftime("%H:%M", time.localtime(m["ts"])), left // 3600, (left % 3600) // 60)
            bub = QFrame()
            bub.setStyleSheet("QFrame{background:%s;border:1px solid %s;border-radius:8px}" % ("#1d3a17" if m["from_me"] else "#1f221f", "#2f5a26" if m["from_me"] else LINE))
            bl = QVBoxLayout(bub); bl.setContentsMargins(10, 6, 10, 6); bl.setSpacing(1)
            t = lbl(m["text"], None, True); t.setStyleSheet("background:transparent;font-size:13px"); bl.addWidget(t)
            s = lbl(hint, "small"); s.setStyleSheet("background:transparent"); bl.addWidget(s)
            row = QHBoxLayout(); row.setContentsMargins(0, 0, 0, 0)
            if m["from_me"]:
                row.addStretch(1); row.addWidget(bub)
            else:
                row.addWidget(bub); row.addStretch(1)
            wrap = QWidget(); wrap.setLayout(row)
            self.mv.insertWidget(self.mv.count() - 1, wrap)
        QTimer.singleShot(50, lambda: self.scroll_area.verticalScrollBar().setValue(self.scroll_area.verticalScrollBar().maximum()))

    def send(self):
        if not self.sel or not self.text.text().strip():
            return
        txt = self.text.text(); self.text.clear()
        import threading
        h = self.sel
        def run():
            try:
                self.chat.send(h, txt)
            except Exception as e:
                self.ui.bridge.event.emit("chat_added", "Message not sent (%s)" % type(e).__name__)
            self.updated.emit()
        threading.Thread(target=run, daemon=True).start()
        self.refresh()


_SQ_CACHE = {}
_BD_CACHE = {}


def square_pix(aid, s, radius=6):
    key = (aid, s, art(aid, "cover.jpg"))
    hit = _SQ_CACHE.get(key)
    if hit is not None:
        return hit
    out = _square_pix(aid, s, radius)
    if len(_SQ_CACHE) > 400:
        _SQ_CACHE.clear()
    _SQ_CACHE[key] = out
    return out


def _square_pix(aid, s, radius=6):
    """square tile art from the title's existing art: cover.jpg if present, else capsule/hero, fitted whole over a blurred fill."""
    for n in ("cover.jpg", "capsule.jpg", "hero.jpg", "icon.png"):
        p = art(aid, n)
        if os.path.exists(p):
            src = pix(p)
            if not src.isNull():
                out = QPixmap(s, s); out.fill(QColor(PANEL))
                qp = QPainter(out); qp.setRenderHint(QPainter.SmoothPixmapTransform)
                bg = cover_pix(src, s, s).scaled(max(s // 10, 4), max(s // 10, 4), Qt.IgnoreAspectRatio, Qt.SmoothTransformation).scaled(s, s, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
                qp.drawPixmap(0, 0, bg); qp.fillRect(0, 0, s, s, QColor(0, 0, 0, 70))
                fg = src.scaled(s, s, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                qp.drawPixmap((s - fg.width()) // 2, (s - fg.height()) // 2, fg); qp.end()
                return out
    out = QPixmap(s, s); out.fill(QColor(PANEL)); return out


class DashTile(QFrame):
    """3.9 HOME dashboard tile: square art, title, QUICK RESUME-style recent-play label, one-click PLAY / INSTALL."""
    focused = Signal(str)
    SMALL, BIG = 150, 196

    def __init__(self, dash, ui, aid, recent=False):
        super().__init__()
        self.dash, self.ui, self.aid, self.recent = dash, ui, aid, recent
        self.setObjectName("dashtile")
        self.setStyleSheet("QFrame#dashtile{background:transparent;border:3px solid transparent;border-radius:8px}"
                           "QFrame#dashtile[focus=\"true\"]{border:3px solid #ffffff}")
        self.setCursor(Qt.PointingHandCursor)
        v = QVBoxLayout(self); v.setContentsMargins(5, 5, 5, 5); v.setSpacing(4)
        self.img = QLabel(); self.img.setAlignment(Qt.AlignCenter); v.addWidget(self.img, 0, Qt.AlignHCenter)
        self.name = lbl(ui.svc.catalog[aid]["name"], None, True); self.name.setAlignment(Qt.AlignCenter)
        self.name.setStyleSheet("background:transparent;font-weight:800;font-size:12px;color:#ffffff"); v.addWidget(self.name)
        self.badge = lbl("QUICK RESUME  \u00b7  RECENTLY PLAYED", "small"); self.badge.setAlignment(Qt.AlignCenter)
        self.badge.setStyleSheet("background:%s;color:#0e0f0e;font-weight:900;font-size:9px;border-radius:7px;padding:1px 7px" % GREEN)
        self.badge.setVisible(recent); v.addWidget(self.badge, 0, Qt.AlignHCenter)
        self.btn = QPushButton(); self.btn.setObjectName("primary"); self.btn.setCursor(Qt.PointingHandCursor); self.btn.clicked.connect(self.action)
        v.addWidget(self.btn, 0, Qt.AlignHCenter)
        self.set_focus(False); self.refresh()

    def set_focus(self, on):
        s = self.BIG if on else self.SMALL
        self.img.setPixmap(square_pix(self.aid, s))
        self.img.setFixedSize(s, s)
        self.setFixedWidth(s + 16)
        self.name.setVisible(on)
        self.setProperty("focus", "true" if on else "false"); self.style().unpolish(self); self.style().polish(self)

    def refresh(self):
        st = self.ui.svc.status(self.aid)
        txt = {"play": "\u25B6  PLAY", "playing": "PLAYING", "update": "\u25B6  PLAY", "install": "INSTALL"}.get(st, st.upper())
        self.btn.setText(txt); self.btn.setEnabled(st != "playing")

    def action(self):
        st = self.ui.svc.status(self.aid)
        if st in ("play", "update"):
            self.ui.svc.play(self.aid)
        elif st == "install":
            self.ui.svc.install(self.aid)
        self.ui.refresh_all()

    def enterEvent(self, e):
        self.dash.focus(self.aid)

    def mousePressEvent(self, e):
        self.dash.focus(self.aid)


class FeaturedCard(QFrame):
    """3.9.1 HOME: prominent FEATURED / RECOMMENDED square card for the catalog's featured title (Emblade Starheart™).
    Clicking the card opens its product page; the button does GET / INSTALL / PLAY depending on state."""
    S = 210

    def __init__(self, dash, ui, aid):
        super().__init__()
        self.dash, self.ui, self.aid = dash, ui, aid
        self.setObjectName("featcard"); self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet("QFrame#featcard{background:rgba(10,12,10,170);border:1px solid #3a4a36;border-radius:8px}"
                           "QFrame#featcard:hover{border:1px solid #ffffff}")
        h = QHBoxLayout(self); h.setContentsMargins(12, 12, 22, 12); h.setSpacing(18)
        self.img = QLabel(); self.img.setPixmap(square_pix(aid, self.S)); self.img.setFixedSize(self.S, self.S); h.addWidget(self.img, 0, Qt.AlignVCenter)
        col = QVBoxLayout(); col.setSpacing(6); col.addStretch(1)
        self.kicker = lbl("FEATURED / RECOMMENDED"); self.kicker.setStyleSheet("background:transparent;color:%s;font-weight:900;font-size:12px;letter-spacing:2px" % GREEN); col.addWidget(self.kicker)
        a = ui.svc.catalog[aid]
        nm = lbl(a["name"], None, True); nm.setStyleSheet("background:transparent;color:#ffffff;font-weight:900;font-size:28px"); col.addWidget(nm)
        if a.get("tagline"):
            tg = lbl(a["tagline"], None, True); tg.setStyleSheet("background:transparent;color:#e2e5e2;font-size:12px"); tg.setMaximumWidth(520); col.addWidget(tg)
        self.btn = QPushButton(); self.btn.setObjectName("primary"); self.btn.setCursor(Qt.PointingHandCursor)
        self.btn.setMinimumWidth(180); self.btn.setMinimumHeight(38); self.btn.clicked.connect(self.action)
        col.addSpacing(6); col.addWidget(self.btn, 0, Qt.AlignLeft); col.addStretch(1)
        h.addLayout(col, 1)
        self.setMaximumWidth(860)
        self.refresh()

    def refresh(self):
        st = self.ui.svc.status(self.aid)
        txt = {"install": "GET", "play": "\u25B6  PLAY", "update": "\u25B2  UPDATE", "playing": "PLAYING"}.get(st, st.upper())
        self.btn.setText(txt); self.btn.setEnabled(st not in ("playing", "queued", "downloading", "verifying", "installing"))

    def action(self):
        st = self.ui.svc.status(self.aid)
        if st in ("play", "update"):
            self.ui.svc.play(self.aid)
        elif st == "install":
            self.ui.svc.install(self.aid)
        self.refresh()
        for t in self.dash.tiles.values():
            t.refresh()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.ui.open_product(self.aid)


class HomeDashboard(QWidget):
    """3.9: Xbox Series-style HOME dashboard - top row of large square tiles (most recent first), focused tile bigger,
    hero background follows the focused tile, one-click PLAY/INSTALL, QUICK RESUME-style recent label, rows below, FRIENDS column."""

    def __init__(self, ui):
        super().__init__()
        self.ui = ui
        self._hero = None; self._hero_key = None
        self.tiles = {}
        outer = QHBoxLayout(self); outer.setContentsMargins(0, 0, 0, 0); outer.setSpacing(0)
        inner = QWidget(); v = QVBoxLayout(inner); v.setContentsMargins(20, 12, 14, 14); v.setSpacing(8)
        recent = self.recent_ids()
        feat = [a for a in ui.svc.featured() if a in ui.svc.catalog]
        top = list(recent)
        for a in feat + self.installed_ids() + list(ui.svc.catalog):
            if a not in top:
                top.append(a)
        if "emblade-starheart" in ui.svc.catalog:   # 3.9.1: Emblade Starheart™ always the first HOME tile, above recently played
            top = ["emblade-starheart"] + [a for a in top if a != "emblade-starheart"]
        self.recent_set = set(recent)
        v.addWidget(lbl("HOME", "h2"))
        rowl = QHBoxLayout(); rowl.setSpacing(12); rowl.setContentsMargins(4, 8, 4, 8)
        for aid in top:
            t = DashTile(self, ui, aid, recent=aid in self.recent_set and aid in (ui.svc.state.get("last_played") or {}))
            self.tiles[aid] = t; rowl.addWidget(t, 0, Qt.AlignBottom)
        rowl.addStretch(1)
        holder = QWidget(); holder.setLayout(rowl)
        sa = QScrollArea(); sa.setWidgetResizable(True); sa.setWidget(holder); sa.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        sa.setFixedHeight(self.tiles[top[0]].sizeHint().height() + 90 if top else 10); sa.setStyleSheet("QScrollArea{background:transparent;border:none}")
        v.addWidget(sa)
        self.focus_id = top[0] if top else (feat[0] if feat else None)
        self.caption = lbl("", None, True); self.caption.setStyleSheet("background:transparent;color:#e2e5e2;font-size:12px"); v.addWidget(self.caption)
        # 3.9.1: FEATURED / RECOMMENDED card (catalog featured entry, Emblade Starheart™)
        self.featured_card = None
        fid = feat[0] if feat else ("emblade-starheart" if "emblade-starheart" in ui.svc.catalog else None)
        if fid:
            self.featured_card = FeaturedCard(self, ui, fid)
            v.addWidget(self.featured_card, 0, Qt.AlignLeft)
        for row in ui.svc.rows():
            rids = [a["id"] for a in ui.svc.catalog.values() if ui.svc.row_of(a["id"])["id"] == row["id"]]
            if not rids:
                continue
            rids.sort(key=lambda x: x not in ui.svc.featured())
            v.addWidget(lbl("%s  \u00b7  %d" % (row["title"], len(rids)), "h2"))
            v.addLayout(self._tile_row(rids, portrait=row.get("card") == "portrait"))
        v.addStretch(1)
        outer.addWidget(scroll(inner), 1)
        side = QFrame(); side.setObjectName("panel"); side.setFixedWidth(270); modern_shadow(side, 26, 7, 120)
        sv = QVBoxLayout(side); sv.setContentsMargins(14, 12, 14, 12); sv.setSpacing(6)
        hd = QHBoxLayout(); hd.addWidget(lbl("FRIENDS", "h2")); hd.addStretch(1)
        ob = QPushButton("Open HYPERION CHAT"); ob.setObjectName("link"); ob.setCursor(Qt.PointingHandCursor); ob.clicked.connect(lambda: ui.go("friends")); hd.addWidget(ob)
        sv.addLayout(hd)
        ch = ui.chat
        if not ch.data["friends"]:
            sv.addWidget(lbl("No friends yet. Open HYPERION CHAT and share your friend code.", "muted", True))
        for h, f in list(ch.data["friends"].items())[:12]:
            on = ch.online(h)
            r = lbl("%s  %s  \u00b7  %s" % ("\u25CF" if on else "\u25CB", f.get("name") or "Friend", "Online" if on else "Offline"), None, True)
            r.setStyleSheet("color:%s;font-size:12px;background:transparent" % ("#86d36a" if on else MUTED)); sv.addWidget(r)
        sv.addStretch(1)
        wrap = QVBoxLayout(); wrap.setContentsMargins(0, 12, 20, 14); wrap.addWidget(side)
        outer.addLayout(wrap)
        if self.focus_id:
            self.focus(self.focus_id)

    def focus(self, aid):
        self.focus_id = aid
        for k, t in self.tiles.items():
            t.set_focus(k == aid)
        a = self.ui.svc.catalog.get(aid) or {}
        self.caption.setText("%s   \u00b7   %s" % (a.get("name", ""), a.get("tagline", "")))
        self.update()

    def _tile_row(self, ids, portrait=False):
        rowl = QHBoxLayout(); rowl.setSpacing(14); rowl.setContentsMargins(4, 6, 4, 8)
        for aid in ids:
            c = BookCard(self.ui, aid) if portrait else Card(self.ui, aid, square=True)
            c.clicked.connect(self.ui.open_product); rowl.addWidget(c, 0, Qt.AlignTop)
        rowl.addStretch(1)
        holder = QWidget(); holder.setLayout(rowl)
        sa = QScrollArea(); sa.setWidgetResizable(True); sa.setWidget(holder); sa.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        sa.setFixedHeight(holder.sizeHint().height() + 22); sa.setStyleSheet("QScrollArea{background:transparent;border:none}")
        out = QVBoxLayout(); out.setContentsMargins(0, 0, 0, 0); out.addWidget(sa)
        return out

    def recent_ids(self):
        svc = self.ui.svc
        lp = svc.state.get("last_played", {}) or {}
        ids = [a for a, _t in sorted(lp.items(), key=lambda kv: -float(kv[1] or 0)) if a in svc.catalog]
        return ids

    def installed_ids(self):
        return [a for a in self.ui.svc.installed if a in self.ui.svc.catalog]

    def refresh(self):
        for t in self.tiles.values():
            t.refresh()
        if getattr(self, "featured_card", None) is not None:
            self.featured_card.refresh()

    def paintEvent(self, e):
        qp = QPainter(self)
        if self.focus_id:
            w, h = self.width(), self.height(); key = (self.focus_id, w, h)
            if key != self._hero_key:
                self._hero = console_backdrop(self.focus_id, w, max(h, 600)); self._hero_key = key
            qp.drawPixmap(0, 0, self._hero)
        qp.end()


PAGE_CLASSES = {"home": HomeDashboard, "friends": FriendsPage, "store": StorePage, "library": LibraryPage, "product": ProductPage, "downloads": DownloadsPage, "connect": ConnectPage,
                "settings": SettingsPage, "search": SearchPage, "soon": SoonPage, "profile": ProfilePage, "updates": UpdatesPage}


# ---------------------------------------------------------------- main window
class Main(QMainWindow):
    def __init__(self):
        super().__init__()
        self.bridge = Bridge(); self.bridge.event.connect(self.on_event)
        global SVC
        self.svc = SVC = xc.ExConnect(notify=lambda ev, aid: self.bridge.event.emit(ev, aid))
        self.setWindowTitle(APP_NAME); self.setWindowIcon(QIcon(res("assets", "icon.ico"))); self.resize(1440, 900); self.setMinimumSize(1180, 720)
        root = QWidget(); root.setObjectName("root"); self.setCentralWidget(root)
        v = QVBoxLayout(root); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(0)
        # top bar
        top = QFrame(); top.setObjectName("topbar"); top.setFixedHeight(42); th = QHBoxLayout(top); th.setContentsMargins(8, 0, 8, 0); th.setSpacing(1)
        logo = QLabel(); logo.setPixmap(QPixmap(res("assets", "icon256.png")).scaled(30, 30, Qt.KeepAspectRatio, Qt.SmoothTransformation)); th.addWidget(logo)
        th.addSpacing(4); self.brand_a = lbl("HYPERION", "brand"); th.addWidget(self.brand_a); self.brand_b = lbl("DIGITAL EX", "brandsub"); th.addWidget(self.brand_b); th.addSpacing(10)
        self.navs = {}
        for key, t in (("home", "HOME"), ("store", "STORE"), ("library", "LIBRARY"), ("downloads", "DOWNLOADS"), ("connect", "EX CONNECT")):
            b = QPushButton(t); b.setObjectName("nav"); b.setCursor(Qt.PointingHandCursor); b.clicked.connect(lambda _=False, k=key: self.go(k)); th.addWidget(b); self.navs[key] = b
        self.sectabs = {}
        for rid, t in (("GAMES", "GAMES"), ("APPS", "APPS & TOOLS"), ("EBOOKS", "EBOOKS")):   # 3.9 console look: tabs for the existing store rows only
            b = QPushButton(t); b.setObjectName("nav"); b.setCursor(Qt.PointingHandCursor); b.clicked.connect(lambda _=False, r=rid: self.jump_section(r)); th.addWidget(b); self.sectabs[rid] = b
        th.addStretch(1)
        self.search = QLineEdit(); self.search.setPlaceholderText("Search the store"); self.search.setMinimumWidth(70); self.search.setMaximumWidth(120); self.search.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed); self.search.textChanged.connect(self.on_search); th.addWidget(self.search)
        self.selfupd = QPushButton(""); self.selfupd.setObjectName("update"); self.selfupd.hide(); self.selfupd.clicked.connect(self.do_self_update); th.addWidget(self.selfupd)
        self.updicon = UpdateIcon(24); self.updicon.hide(); self.updicon.setToolTip("Store update"); th.addWidget(self.updicon)   # 3.9: small download ring in the top bar while a store update downloads
        self.gu = QPushButton("UPDATES"); self.gu.setObjectName("nav"); self.gu.setCursor(Qt.PointingHandCursor); self.gu.setToolTip("Updates for your games and apps (checks now)")
        self.gu.clicked.connect(lambda: (self.go("updates"), self.game_updates())); th.addWidget(self.gu)
        self.profile = Profile(self.svc)
        self.chat = xchat.Chat(self.svc.dir, self.profile)   # 3.9: FRIENDS / HYPERION CHAT
        self.prof = QPushButton("EX ACCOUNT"); self.prof.setObjectName("nav"); self.prof.setCursor(Qt.PointingHandCursor); self.prof.setToolTip("Your EX ACCOUNT")
        self.prof.clicked.connect(lambda: self.go("profile")); th.addWidget(self.prof); self.navs["profile"] = self.prof
        self.gu_busy = False; self.store_busy = False; self.gu_dots = 0; self.gu_timer = QTimer(self, interval=250, timeout=self._gu_spin); self.gu_panel = None
        self.badge = QPushButton("\u25CF EX CONNECT"); self.badge.setObjectName("badge"); self.badge.setCursor(Qt.PointingHandCursor); self.badge.clicked.connect(lambda: self.go("connect")); th.addWidget(self.badge)
        gear = QPushButton("SETTINGS"); gear.setObjectName("nav"); gear.setToolTip("Settings"); gear.clicked.connect(lambda: self.go("settings")); th.addWidget(gear)
        self.navs["settings"] = gear
        self.fsbtn = QPushButton("FULLSCREEN"); self.fsbtn.setObjectName("nav"); self.fsbtn.setCursor(Qt.PointingHandCursor)
        self.fsbtn.setToolTip("Fullscreen (F11)"); self.fsbtn.clicked.connect(self.toggle_fullscreen)
        _fsi = QPixmap(res("assets", "fullscreen_icon.jpg"))   # 3.9: user's teal flag image, whole and uncropped, as the FULLSCREEN / EXIT FULLSCREEN icon
        if not _fsi.isNull():
            self.fsbtn.setIcon(QIcon(_fsi)); self.fsbtn.setIconSize(QSize(18, 18))
        th.addWidget(self.fsbtn)   # 3.9 Big Picture-style fullscreen
        self._fs = False; self._fs_geom = None; self._fs_max = False
        self.langbtn = QPushButton("\u6587A"); self.langbtn.setObjectName("nav"); self.langbtn.setCursor(Qt.PointingHandCursor)
        self.langbtn.setToolTip("Language"); self.langbtn.clicked.connect(self.language_menu); th.addWidget(self.langbtn)   # 3.9 LANGUAGE switch
        self.clock = lbl("", "clock"); th.addWidget(self.clock)   # 3.9 console look: clock at the right of the slim top bar
        self.update_clock(); self.clock_timer = QTimer(self, interval=15000, timeout=self.update_clock); self.clock_timer.start()
        self.avbtn = QToolButton(); self.avbtn.setCursor(Qt.PointingHandCursor); self.avbtn.setToolTip("Open EX ACCOUNT"); self.avbtn.setAutoRaise(True)
        self.avbtn.setIconSize(QSize(24, 24)); self.avbtn.setStyleSheet("QToolButton{border:none;background:transparent;padding:0 2px}")
        self.avbtn.clicked.connect(lambda: self.go("profile")); th.addWidget(self.avbtn); self.update_avatar_btn()
        for b in list(self.navs.values()) + [self.gu, self.fsbtn]:
            fit(b)
        v.addWidget(top)
        self.stack = QStackedWidget(); v.addWidget(self.stack, 1)
        self.pages = {k: c(self) for k, c in PAGE_CLASSES.items()}
        for p in self.pages.values():
            self.stack.addWidget(p)
        # footer
        foot = QFrame(); foot.setObjectName("footer"); foot.setFixedHeight(24); fh = QHBoxLayout(foot); fh.setContentsMargins(16, 0, 16, 0)
        self.footl = lbl("", "small"); fh.addWidget(self.footl, 1); fh.addWidget(lbl(COPYRIGHT + " · v" + APP_VERSION, "small"))
        v.addWidget(foot)
        self.go("home")
        try:
            _lg = self.svc.state.get("language")
            if isinstance(_lg, str) and _lg != "en":
                self.set_language(_lg, remember=False)
        except Exception:
            pass
        QShortcut(QKeySequence("F11"), self, activated=self.toggle_fullscreen)
        QShortcut(QKeySequence("Esc"), self, activated=lambda: self.exit_fullscreen() if self._fs else None)
        if self.svc.state.get("fullscreen") is True:   # 3.9: remember last mode; any problem -> stay windowed
            QTimer.singleShot(0, lambda: self.enter_fullscreen(remember=False))
        self.overlay_setup()
        self.tick = QTimer(self, interval=1000, timeout=self.on_tick); self.tick.start()
        self._last_prog = 0
        self.svc.refresh()
        self.refresh_all()
        self.update_dismissed = False; self.update_dialog = None; self.upd_ready = None
        QTimer.singleShot(int(os.environ.get("HDX_FIRST_CHECK_MS", "5000")), self.auto_check)
        self._default_tries = 0; QTimer.singleShot(3000, self.default_install)
        # 1.1.10: checks on startup (above), on window focus, with CHECK FOR UPDATES, and every 10 minutes; installed
        # versions are re-read from the registry / exe files every 15 s, so a game that updated itself shows up at once
        self.update_timer = QTimer(self, interval=10 * 60 * 1000, timeout=lambda: (self.auto_check(), self.svc.refresh())); self.update_timer.start()
        self.local_timer = QTimer(self, interval=15 * 1000, timeout=self.local_rescan); self.local_timer.start()
        self._last_focus_check = time.time()

    def check_store(self):
        if self.store_busy:
            return
        self.store_busy = True; self.pages["updates"].refresh(); self.svc.check_store()

    def on_store_checked(self):
        self.store_busy = False
        st = getattr(self.svc, "store_check", None) or ("error", "?", 0)
        if st[0] == "error":
            msg = "Could not check the store (%s). Using the last saved catalog." % st[1]
        else:
            new, changed = st[1]
            if new or changed:
                self.rebuild_pages()
                parts = []
                if new:
                    parts.append("%d new title%s (%s)" % (len(new), "" if len(new) == 1 else "s", ", ".join(self.svc.catalog[x]["name"] for x in new if x in self.svc.catalog)))
                if changed and not getattr(self.svc, "layout_only_change", False):
                    parts.append("%d updated listing%s" % (len(changed), "" if len(changed) == 1 else "s"))
                msg = "Store updated: " + ", ".join(parts) if parts else "Store updated"
            else:
                msg = "Store is up to date"
        self.catalog_msg = (msg, time.time()); self.show_toast(msg, 5000); self.pages["updates"].refresh()

    def rebuild_pages(self):
        """1.1.11: the remote catalog changed - rebuild every page that lists titles, live, keeping where the user is"""
        cur = getattr(self, "current", "store"); prod = self.pages["product"].aid; lib = self.pages["library"].aid
        q = self.search.text()
        for k, c in PAGE_CLASSES.items():
            if k == "settings":
                continue
            old = self.pages[k]; i = self.stack.indexOf(old); new = c(self)
            self.stack.insertWidget(i, new); self.stack.removeWidget(old); old.deleteLater(); self.pages[k] = new
        if prod in self.svc.catalog:
            self.pages["product"].show_app(prod)
        elif cur == "product":
            cur = "store"
        if lib in self.svc.catalog:
            self.pages["library"].select(lib)
        self.go(cur)
        if cur == "search" and q:
            self.pages["search"].set_query(q)
        self.update_gu_badge()
        if xl.CURRENT != "en":
            xl_retranslate()

    def on_catalog_changed(self):
        new, changed = self.svc.last_catalog_diff
        self.rebuild_pages()
        names = lambda ids: ", ".join(self.svc.catalog[x]["name"] for x in ids if x in self.svc.catalog)
        if getattr(self.svc, "layout_only_change", False):
            self.catalog_msg = ("Store updated", time.time()); self.show_toast("Store updated", 5000); return
        msg = "Store updated"
        if new:
            msg += "  \u00b7  NEW: " + names(new)
        if changed:
            msg += "  \u00b7  updated: %d title%s" % (len(changed), "" if len(changed) == 1 else "s")
        self.catalog_msg = (msg, time.time()); self.show_toast(msg, 5000)

    def local_rescan(self):
        try:
            if self.svc.rescan_changed():
                self.update_gu_badge(); self.refresh_all(); self.maybe_game_update_popup()
        except Exception:
            pass

    def changeEvent(self, e):
        super().changeEvent(e)
        from PySide6.QtCore import QEvent
        if e.type() == QEvent.ActivationChange and self.isActiveWindow():
            self.local_rescan()
            if time.time() - self._last_focus_check > 60:          # on focus: fresh latest.json (at most once a minute)
                self._last_focus_check = time.time(); self.svc.refresh()

    def default_install(self):
        """FIREOUT SHINE comes installed by default: one background install the first time HDEX 1.1.5+ runs.
        Done once only - if the user uninstalls it later it is never forced back."""
        svc = self.svc; aid = "fireout-shine"
        if svc.state.get("default_install_done") or aid not in svc.catalog:
            return
        try:
            svc.scan()
        except Exception:
            pass
        if svc.status(aid) != "install":          # already installed / queued / playing: nothing to do
            svc.state["default_install_done"] = True; svc.save(); return
        k, a = svc.install_choice(aid)
        if not a:                                 # catalog not synced yet (offline / first launch): retry for a while
            self._default_tries += 1
            if self._default_tries < 40:
                QTimer.singleShot(15000, self.default_install)
            return
        svc.install(aid); svc.state["default_install_done"] = True; svc.save()
        self.refresh_all()

    # ---- 3.9 fullscreen (Big Picture-style) ----
    def toggle_fullscreen(self):
        self.exit_fullscreen() if self._fs else self.enter_fullscreen()

    def enter_fullscreen(self, remember=True):
        if self._fs:
            return
        try:
            self._fs_geom = self.normalGeometry() if self.isMaximized() else self.geometry()
            self._fs_max = self.isMaximized()
            self._fs = True
            self.showFullScreen()
            self.fsbtn.setText("EXIT FULLSCREEN"); self.fsbtn.setToolTip("Exit fullscreen (F11 or Esc)")
            self.fsbtn.setStyleSheet("QPushButton{color:#0e0f0e;background:%s;border-radius:11px;padding:3px 10px;font-weight:800}" % ACCENT)
        except Exception:
            self._fs = False
            try:
                self.showNormal()
            except Exception:
                pass
            return
        if remember:
            self._remember_fs(True)

    def exit_fullscreen(self, remember=True):
        if not self._fs:
            return
        self._fs = False
        self.showNormal()
        if self._fs_max:
            self.showMaximized()
        elif self._fs_geom is not None and self._fs_geom.isValid():
            self.setGeometry(self._fs_geom)
        self.fsbtn.setText("FULLSCREEN"); self.fsbtn.setToolTip("Fullscreen (F11)"); self.fsbtn.setStyleSheet("")
        if remember:
            self._remember_fs(False)

    def _remember_fs(self, on):
        try:
            self.svc.state["fullscreen"] = bool(on); self.svc.save()
        except Exception:
            pass

    # ---- 3.9 LANGUAGE ----
    def language_menu(self):
        m = QMenu(self)
        for c, n in xl.LANGS:
            a = m.addAction(n); a.setCheckable(True); a.setChecked(c == xl.CURRENT)
            a.triggered.connect(lambda _=False, c=c: self.set_language(c))
        m.exec(self.langbtn.mapToGlobal(self.langbtn.rect().bottomLeft()))

    def set_language(self, code, remember=True):
        xl.set_language(code)
        QApplication.instance().setStyleSheet(QSS.replace(xl.DEFAULT_FONTS, xl.font_stack()))
        xl_retranslate()
        for b in list(self.navs.values()) + [self.gu, self.fsbtn, self.langbtn] + list(self.sectabs.values()):
            b.setMinimumWidth(0); fit(b)
        QTimer.singleShot(0, self.fit_topbar)
        box = getattr(self.pages.get("settings"), "langbox", None)
        if box is not None:
            box.blockSignals(True); box.setCurrentIndex(max(0, [c for c, _n in xl.LANGS].index(xl.CURRENT))); box.blockSignals(False)
        if remember:
            try:
                self.svc.state["language"] = xl.CURRENT; self.svc.save()
            except Exception:
                pass

    def fit_topbar(self):
        """3.9: keep every top-bar label readable - drop the brand text first, then the section tabs, when the bar is too narrow"""
        try:
            tb = self.fsbtn.parentWidget(); lay = tb.layout()
            for w in (self.brand_a, self.brand_b):
                w.setVisible(True)
            for b in self.sectabs.values():
                b.setVisible(True)
            lay.activate()
            if lay.minimumSize().width() > tb.width():
                for w in (self.brand_a, self.brand_b):
                    w.setVisible(False)
                lay.activate()
            if lay.minimumSize().width() > tb.width():
                for b in self.sectabs.values():
                    b.setVisible(False)
                lay.activate()
        except Exception:
            pass

    def resizeEvent(self, e):
        super().resizeEvent(e)
        QTimer.singleShot(0, self.fit_topbar)

    def go(self, key):
        self.current = key
        if key != "search" and self.search.text():
            self.search.blockSignals(True); self.search.clear(); self.search.blockSignals(False)
        self.stack.setCurrentWidget(self.pages[key])
        for k, b in self.navs.items():
            on = k == key or (key in ("product", "soon") and k == "store")
            b.setProperty("active", "true" if on else "false"); b.style().unpolish(b); b.style().polish(b)
        self.gu.setProperty("active", "true" if key == "updates" else "false"); self.gu.style().unpolish(self.gu); self.gu.style().polish(self.gu)
        if key == "library" and not self.pages["library"].aid:
            first = next(iter(self.svc.installed), None) or next(iter(self.svc.catalog))
            self.pages["library"].select(first)
        self.refresh_all()

    def open_product(self, aid):
        if aid in SOON:
            self.pages["soon"].show_app(aid); self.go("soon"); return
        self.pages["product"].show_app(aid); self.go("product")

    def open_library(self, aid):
        self.go("library"); self.pages["library"].select(aid)

    def on_search(self, t):
        if t.strip():
            self.pages["search"].set_query(t); self.stack.setCurrentWidget(self.pages["search"])
        else:
            self.go("store")

    def on_event(self, ev, aid):
        if ev == "overlay_esc":
            self.overlay_toggle(); return
        if ev == "progress":
            now = time.time()
            if now - self._last_prog < 0.2:
                return
            self._last_prog = now
            self.refresh_light(); return
        if ev == "catalog_changed":
            self.on_catalog_changed(); return
        if ev == "store_checked":
            self.on_store_checked(); return
        if ev == "catalog":
            self.update_self_badge(); self.update_gu_badge()
            self.maybe_game_update_popup()
        if ev == "gu_done":
            self.gu_busy = False; self.gu_timer.stop(); self.update_gu_badge(); self.refresh_all()
            if self.stack.currentWidget() is not self.pages["updates"]:
                self.show_gu_panel()
            return
        if ev == "chat":
            fp = self.pages.get("friends")
            if fp is not None and self.stack.currentWidget() is fp:
                fp.refresh()
            return
        if ev == "chat_added":
            fp = self.pages.get("friends")
            if fp is not None:
                fp.on_added(aid)
            return
        if ev == "selfcheck":
            self.on_self_checked(); return
        if ev == "portable_ready":
            self.refresh_all(); self.offer_portable(aid); return
        if ev == "error":
            QMessageBox.warning(self, APP_NAME, "EX CONNECT could not find a download for %s. Check your connection and try again." % self.svc.catalog[aid]["name"])
        self.refresh_all()

    def offer_portable(self, aid):
        path = (self.svc.last_portable or {}).get(aid)
        if not path or not os.path.isfile(path):
            return
        a = self.svc.catalog.get(aid) or {}
        box = QMessageBox(self)
        box.setWindowTitle(APP_NAME)
        box.setText("%s v%s portable is ready." % (a.get("name", aid), self.svc.latest_version(aid)))
        box.setInformativeText("Saved to:\n%s" % path)
        open_btn = box.addButton("Open folder", QMessageBox.AcceptRole)
        run_btn = box.addButton("Run", QMessageBox.ActionRole)
        box.addButton("Close", QMessageBox.RejectRole)
        box.exec()
        clicked = box.clickedButton()
        if clicked is open_btn:
            QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.dirname(path)))
        elif clicked is run_btn:
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    def refresh_light(self):
        cur = self.stack.currentWidget()
        if cur in (self.pages["downloads"], self.pages["product"], self.pages["library"]):
            if cur is self.pages["library"]:
                cur.bar and cur.bar.refresh()
            else:
                cur.refresh()
        self.update_footer()

    def refresh_all(self):
        for k in ("home", "store", "product", "library", "downloads", "connect", "soon", "profile", "updates"):
            try:
                self.pages[k].refresh()
            except RuntimeError:
                pass
        self.update_footer()

    def update_footer(self):
        svc = self.svc; on = svc.online
        self.badge.setText(("\u25CF  EX CONNECT  ·  %d" % svc.connected_count()) if (self.selfupd.isVisible() or on) else ("\u25CF  EX CONNECT  ·  %s" % ({True: "Online", False: "Offline", None: "Connecting"}[on])))
        self.badge.setToolTip("EX CONNECT %s · %d apps connected" % ({True: "online", False: "offline", None: "connecting"}[on], svc.connected_count()))
        self.badge.setMinimumWidth(self.badge.sizeHint().width())
        self.badge.setProperty("off", "true" if on is False else "false"); self.badge.style().unpolish(self.badge); self.badge.style().polish(self.badge)
        act = [j for j in svc.jobs if j.state in ("downloading", "verifying", "installing", "queued")]
        if act:
            j = act[0]; a = svc.catalog[j.app_id]["name"]
            t = "%s %s  %d%%" % ({"downloading": "Downloading", "verifying": "Verifying", "installing": "Installing", "queued": "Queued"}[j.state], a, int(j.fraction * 100))
            if j.state == "downloading" and j.speed:
                t += "  ·  %s/s" % xc.human(j.speed)
            if len(act) > 1:
                t += "  ·  +%d queued" % (len(act) - 1)
            self.navs["downloads"].setText("DOWNLOADS (%d)" % len(act))
        else:
            t = ("Playing " + ", ".join(svc.catalog[x]["name"] for x in svc.running)) if svc.running else "EX CONNECT ready"
            self.navs["downloads"].setText("DOWNLOADS")
        self.footl.setText(t)

    def chat_tick(self):
        """3.9: poll HYPERION CHAT inbox every 5 s and send presence every 60 s, in a background thread"""
        now = time.time()
        if getattr(self, "_chat_busy", False) or now - getattr(self, "_chat_last", 0) < 5:
            return
        self._chat_last = now; self._chat_busy = True
        pres = now - getattr(self, "_chat_pres", 0) > 60
        if pres:
            self._chat_pres = now
        import threading
        def run():
            try:
                if pres:
                    self.chat.presence()
                self.chat.poll()
            except Exception:
                pass
            self._chat_busy = False
            self.bridge.event.emit("chat", "")
        threading.Thread(target=run, daemon=True).start()

    def update_clock(self):
        self.clock.setText(time.strftime("%H:%M"))

    def jump_section(self, row_id):
        self.go("store")
        st = self.pages["store"]; hl = st.sections.get(row_id)
        if hl is not None:
            y = hl.mapTo(st.sc.widget(), QPointF(0, 0).toPoint()).y()
            st.sc.verticalScrollBar().setValue(max(0, y - 12))

    # ---- 3.9 in-game overlay ----
    def overlay_setup(self):
        self.overlay = GameOverlay(self)
        self.rec_badge = RecordingBadge()
        self.overlay_esc = xov.EscWatcher(lambda: self.bridge.event.emit("overlay_esc", ""))
        self.overlay_esc.start()
        self._ov_pids = {}; self._ov_last = 0

    def overlay_tick(self):
        run = self.svc.running
        pids = set()
        for aid, (p, _t) in list(run.items()):
            if aid == "ex-creator-studio":
                continue
            try:
                pids |= xov.process_tree(p.pid)
            except Exception:
                pass
        self.overlay_esc.pids = pids
        if not pids and self.overlay.isVisible():
            self.overlay.hide()
        self.overlay_status_tick()

    def overlay_status_tick(self):
        rst = xov.read_status() or {}
        rec = bool(rst.get("recording"))
        if rec:
            self.rec_badge.set_seconds(xov.recording_seconds(rst)); self.rec_badge.show_corner()
        elif self.rec_badge.isVisible():
            self.rec_badge.hide()
        if self.overlay.isVisible():
            self.overlay.tick(); self.overlay.refresh()
            if xl.CURRENT != "en":
                xl_retranslate()

    def overlay_toggle(self):
        if self.overlay.isVisible():
            self.overlay.hide(); return
        run = [(t, aid) for aid, (p, t) in self.svc.running.items() if aid != "ex-creator-studio"]
        if run:
            self.overlay.show_for(max(run)[1])

    def on_tick(self):
        self.overlay_tick()
        self.chat_tick()
        self.update_gu_badge()          # 3.2: keep the Updates (n) count current (it only refreshed on a few events before and could stay blank)
        if self.svc.running:
            self.refresh_light()
            if self.stack.currentWidget() is self.pages["library"]:
                self.pages["library"].refresh_stats()
            if self.stack.currentWidget() is self.pages["connect"]:
                self.pages["connect"].refresh()

    # ----- self update -----
    # ----- GAME UPDATES (instant check of every library app) -----
    def update_avatar_btn(self):
        self.avbtn.setIcon(QIcon(self.profile.avatar(60)))

    def edit_profile(self):
        self.profile_dialog = EditProfileDialog(self)
        self.profile_dialog.open()

    def on_profile_saved(self):
        self.update_avatar_btn(); self.pages["profile"].refresh(); self.show_toast("EX ACCOUNT saved")

    def show_toast(self, text, ms=2600):
        t = getattr(self, "_toast", None)
        if t is None:
            t = self._toast = QLabel(self); t.setAlignment(Qt.AlignCenter)
            t.setStyleSheet("background:#2a6a1a;color:#ffffff;font-weight:800;font-size:14px;border:1px solid #50af32;border-radius:8px;padding:10px 22px")
        t.setText("\u2714  " + text); t.adjustSize()
        t.move((self.width() - t.width()) // 2, self.height() - t.height() - 56); t.show(); t.raise_()
        QTimer.singleShot(ms, t.hide)

    def maybe_game_update_popup(self):
        """Pop up 'Update available' once per session for each installed game/app that has a newer version."""
        seen = getattr(self, "_gup_seen", set()); self._gup_seen = seen
        ups = [x for x in self.updates_list() if (x, self.svc.latest_version(x)) not in seen and not self.svc.job_for(x)]
        if not ups or (getattr(self, "gup_dialog", None) and self.gup_dialog.isVisible()):
            return
        for x in ups:
            seen.add((x, self.svc.latest_version(x)))
        self.gup_dialog = GameUpdateDialog(self, ups); self.gup_dialog.show(); self.gup_dialog.raise_()

    def updates_list(self):
        return self.svc.updates()

    def update_gu_badge(self):
        if self.gu_busy:
            return
        n = len(self.updates_list()); txt = "UPDATES (%d)" % n if n else "UPDATES"
        if self.gu.text() == txt:
            return
        self.gu.setText(txt); fit(self.gu)
        self.gu.setStyleSheet("QPushButton{color:%s}" % ORANGE if n else "")

    def _gu_spin(self):
        self.gu_dots = (self.gu_dots + 1) % 4
        self.gu.setText("CHECKING" + "." * self.gu_dots + " " * (3 - self.gu_dots)); fit(self.gu)

    def game_updates(self):
        if self.gu_busy:
            return
        if self.gu_panel and self.gu_panel.isVisible():
            self.gu_panel.close()
        self.gu_busy = True; self._gu_spin(); self.gu_timer.start(); self.pages["updates"].refresh()
        self.svc.refresh(on_done=lambda: self.bridge.event.emit("gu_done", ""))

    def show_gu_panel(self):
        svc = self.svc; ups = self.updates_list()
        p = QFrame(self, Qt.Popup); p.setObjectName("gupanel")
        p.setStyleSheet("#gupanel{background:%s;border:1px solid %s;border-radius:8px}" % (PANEL, ACCENT))
        v = QVBoxLayout(p); v.setContentsMargins(16, 14, 16, 14); v.setSpacing(10)
        took = getattr(svc, "last_check_secs", 0)
        head = lbl("GAME UPDATES", "h2"); v.addWidget(head)
        if svc.online is False:
            v.addWidget(lbl("Offline: could not reach the release channel. Try again when you are connected.", "muted", True))
        elif not ups:
            ok = lbl("\u2714  All games and apps are up to date"); ok.setStyleSheet("font-size:15px;font-weight:800;color:#86d36a"); v.addWidget(ok)
        else:
            t = lbl("%d update%s available" % (len(ups), "" if len(ups) == 1 else "s")); t.setStyleSheet("font-size:15px;font-weight:800;color:%s" % ORANGE); v.addWidget(t)
            for aid in ups:
                a = svc.catalog[aid]; inf = svc.installed.get(aid) or {}
                row = QHBoxLayout(); row.setSpacing(10)
                ic = QLabel(); ic.setPixmap(pix(art(aid, "icon.png")).scaled(32, 32, Qt.KeepAspectRatio, Qt.SmoothTransformation)); row.addWidget(ic)
                col = QVBoxLayout(); col.setSpacing(0); n = lbl(a["name"]); n.setStyleSheet("font-weight:800"); col.addWidget(n)
                old = ", ".join(v_ or "?" for _k, _e, v_ in svc.outdated_copies(aid))
                col.addWidget(lbl("installed %s  \u2192  %s" % (old or inf.get("version", "?"), svc.latest_version(aid)), "small")); row.addLayout(col, 1)
                b = QPushButton("\u2B06  UPDATE TO %s" % svc.latest_version(aid)); b.setObjectName("primary"); b.setProperty("mode", "update")
                b.clicked.connect(lambda _=False, aid=aid, b=b: (svc.install(aid, update=True), b.setEnabled(False), b.setText("QUEUED"), self.refresh_all()))
                row.addWidget(b); v.addLayout(row)
            ua = QPushButton("Update all"); ua.setObjectName("ghost")
            ua.clicked.connect(lambda: ([svc.install(x, update=True) for x in self.updates_list()], p.close(), self.go("downloads")))
            v.addWidget(ua, 0, Qt.AlignRight)
        v.addWidget(lbl("Checked %d apps in %.1f s  \u00b7  %s" % (len(svc.catalog), took, time.strftime("%H:%M:%S")), "small"))
        p.setFixedWidth(470); p.adjustSize()
        g = self.gu.mapToGlobal(self.gu.rect().bottomLeft())
        p.move(min(g.x(), self.mapToGlobal(self.rect().topRight()).x() - p.width() - 10), g.y() + 6)
        p.show(); self.gu_panel = p

    def update_badge_progress(self, f):
        """3.9: top-bar download ring while the store update downloads in the background (None hides it)"""
        if f is None:
            return self.updicon.hide()
        self.updicon.show(); self.updicon.set_progress(f)

    def update_badge_ready(self):
        self.updicon.show(); self.updicon.set_done()
        if self.upd_ready:
            self.selfupd.setText("Restart to update"); self.selfupd.show()

    def update_self_badge(self):
        lj = self.svc.self_latest
        if self.upd_ready:
            return self.update_badge_ready()
        if lj and xc.vtuple(lj.get("version")) > xc.vtuple(APP_VERSION):
            self.selfupd.setText("\u2B06  Update to %s" % lj["version"]); self.selfupd.show()
            self.pages["settings"].ust.setText("HYPERION UPDATER: version %s is available. %s" % (lj["version"], lj.get("notes", "")))
        else:
            self.selfupd.hide()
            if lj:
                self.pages["settings"].ust.setText("You have the latest version.")

    def auto_check(self):
        """Background self-update check: a few seconds after launch, then every 30 minutes."""
        import threading

        def run():
            try:
                self.svc.self_latest = xc.fetch_json(xc.SELF_LATEST_URL)
            except Exception:
                return
            self.bridge.event.emit("selfcheck", "")
        threading.Thread(target=run, daemon=True).start()

    def on_self_checked(self, manual=False):
        self.update_self_badge(); self.update_footer()
        lj = self.svc.self_latest or {}
        newer = xc.vtuple(lj.get("version")) > xc.vtuple(APP_VERSION)
        if newer and (manual or not self.update_dismissed) and not (self.update_dialog and self.update_dialog.isVisible()):
            self.update_dialog = UpdateDialog(self, lj)
            self.update_dialog.show(); self.update_dialog.raise_(); self.update_dialog.activateWindow()

    def check_self_update(self):
        try:
            self.svc.self_latest = xc.fetch_json(xc.SELF_LATEST_URL)
        except Exception as e:
            self.pages["settings"].ust.setText("Could not check for updates (%s)." % xc.describe_error(e)); return
        self.on_self_checked(manual=True)

    def do_self_update(self):
        if self.upd_ready and self.update_dialog:      # 3.9: update already downloaded -> show the panel with "Restart to update"
            self.update_dialog.show(); self.update_dialog.raise_(); self.update_dialog.activateWindow(); return
        self.on_self_checked(manual=True)

    def closeEvent(self, e):
        self.svc.save()
        r = self.upd_ready
        if r and r.get("kind") == "delta" and xd.install_dir() and not os.environ.get("HDX_UPDATE_DRYRUN"):
            try:   # 3.9: a downloaded delta update is applied when the store closes (the helper relaunches it only if asked; here just apply)
                cmd = xd.helper_script(r["stage"], sys.executable, os.getpid(), relaunch=False)
                xd.launch_helper(cmd, r["stage"])
            except Exception:
                pass
        e.accept()


def smoke(win, out_dir, phase):
    """Automated walkthrough used for the release screenshots/tests (HDX_SMOKE=1)."""
    log = open(os.path.join(out_dir, "smoke_%s.log" % phase), "a", encoding="utf-8")
    def L(*a):
        log.write(time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a) + "\n"); log.flush()
    def shot(name):
        win.grab().save(os.path.join(out_dir, name)); L("shot", name)
    target = os.environ.get("HDX_SMOKE_APP", "ex-network")
    steps = []
    def at(t, f):
        steps.append((t, f))
    if phase == "compact":
        # layout comparison shots: Home top / scrolled / bottom, Library, one app page (HDX_SMOKE=compact)
        pre = os.environ.get("HDX_SHOT_PREFIX", "")
        at(1000, lambda: (win.resize(1440, 900), win.go("store")))
        def sc(y):
            win.pages["store"].sc.verticalScrollBar().setValue(y)
        def info():
            st = win.pages["store"]; sp = st.spotlight; fc = st.featured
            L("home content h", st.sc.widget().height(), "spotlight h", sp.height(), "featured h", fc.height(), "viewport h", st.sc.viewport().height(),
              "cards", len(st.cards), "first card size", st.cards[0].width(), st.cards[0].height() if st.cards else 0, "topbar h", win.findChild(QFrame, "topbar").height())
        at(10000, lambda: (info(), shot(pre + "home_top.png")))
        at(10600, lambda: (sc(620), shot(pre + "home_scrolled.png")))
        at(11200, lambda: (sc(99999), shot(pre + "home_bottom.png")))
        at(11800, lambda: win.open_library(os.environ.get("HDX_SMOKE_APP", "age-of-chics")))
        at(13000, lambda: shot(pre + "library.png"))
        at(13600, lambda: win.open_product(os.environ.get("HDX_SMOKE_APP", "age-of-chics")))
        at(15000, lambda: (L("product content h", win.pages["product"].sc.widget().height()), shot(pre + "app_page.png")))
        def rating():
            aid = os.environ.get("HDX_SMOKE_APP", "age-of-chics"); t = win.svc.catalog[aid]
            L("live catalog has age_rating:", bool(t.get("age_rating")))
            if os.environ.get("HDX_SMOKE_CATALOG_JSON"):     # use the local (unpushed) catalog entry for this title
                import json as _j
                for tt in _j.load(open(os.environ["HDX_SMOKE_CATALOG_JSON"], encoding="utf-8"))["titles"]:
                    if tt["id"] == aid and tt.get("age_rating"):
                        t["age_rating"] = None; t["_local_rating"] = tt["age_rating"]
            if t.get("_local_rating"):
                import shutil
                d = os.path.join(win.svc.cat_dir, "art", aid); os.makedirs(d, exist_ok=True)
                shutil.copy(res("assets", "apps", aid, t["_local_rating"]["image"]), os.path.join(d, t["_local_rating"]["image"]))
                t["age_rating"] = t["_local_rating"]; L("using local catalog age_rating for", aid)
            if not t.get("age_rating"):       # live catalog doesn't carry the field yet: inject the same entry locally for the screenshot
                import shutil
                d = os.path.join(win.svc.cat_dir, "art", aid); os.makedirs(d, exist_ok=True)
                shutil.copy(res("assets", "apps", aid, "rating_pear18.png"), os.path.join(d, "rating_pear18.png"))
                t["age_rating"] = {"label": "PEAR 18", "image": "rating_pear18.png"}
                L("injected age_rating locally")
            win.pages["product"].show_app(aid)
            rb = win.pages["product"].rating_box
            pg = win.pages["product"]
            def view(name, open_=None, lang=None):
                if open_ is not None:
                    pg.notice_state(open_, lang)
                QTimer.singleShot(300, lambda: (pg.sc.ensureWidgetVisible(rb, 0, 330), QTimer.singleShot(300, lambda: shot(pre + name))))
            QTimer.singleShot(500, lambda: view("app_page_rating.png"))
            if pg.notice_body is not None:
                QTimer.singleShot(1800, lambda: view("app_page_notice_en.png", True, "en"))
                QTimer.singleShot(3100, lambda: view("app_page_notice_ro.png", True, "ro"))
        def updates_shot():
            win.go("store"); win.pages["store"].sc.verticalScrollBar().setValue(0)
            QTimer.singleShot(500, lambda: (L("updates button text:", win.gu.text(), "n=", len(win.updates_list())), shot(pre + "home_updates_count.png")))
        at(16200, rating)
        at(21200, updates_shot)
        at(22500, lambda: win.close())
    elif phase == "gu":
        def comp(name):
            base = win.grab(); p = win.gu_panel
            if p and p.isVisible():
                qp = QPainter(base); pos = win.mapFromGlobal(p.pos()); qp.drawPixmap(pos, p.grab()); qp.end()
            base.save(os.path.join(out_dir, name)); L("shot", name)
        at(7000, lambda: (L("click GAME UPDATES"), setattr(win, "_t0", time.time()), win.game_updates()))
        at(7300, lambda: comp("screenshot_game_updates_checking.png"))
        def wait():
            if win.gu_busy:
                return QTimer.singleShot(100, wait)
            L("check finished in %.2f s (svc %.2f s), updates: %s" % (time.time() - win._t0, win.svc.last_check_secs, win.updates_list()))
            QTimer.singleShot(800, lambda: comp("screenshot_game_updates.png"))
            QTimer.singleShot(1500, lambda: win.close())
        at(7400, wait)
    elif phase == "dvupdate":
        at(7000, lambda: (L("dv", win.svc.installed.get("dream-vine"), "latest", win.svc.latest_version("dream-vine"), "status", win.svc.status("dream-vine"), "outdated", win.svc.outdated_copies("dream-vine")), win.open_library("dream-vine")))
        at(8500, lambda: shot("screenshot_dv_update_button.png"))
        at(9000, lambda: win.open_product("dream-vine"))
        at(10000, lambda: shot("screenshot_dv_update_product.png"))
        at(10500, lambda: win.close())
    elif phase == "aocbuilds":
        at(1000, lambda: win.resize(1440, 900))
        t0 = {"t": time.time()}
        def go():
            app = win.svc.catalog.get("age-of-chics") or {}
            lj = app.get("latest") or {}
            if not (lj.get("portable_url") and lj.get("installer_url")) and time.time() - t0["t"] < 25:
                return QTimer.singleShot(400, go)
            L("latest", lj.get("version"), "installer", bool(lj.get("installer_url")), "portable", bool(lj.get("portable_url")),
              "has_portable", win.svc.has_portable("age-of-chics"))
            win.open_product("age-of-chics")
            def snap():
                page = win.pages["product"]
                if page.bar:
                    page.sc.ensureWidgetVisible(page.bar, 24, 24)
                win.grab().save(os.path.join(out_dir, "hde_aoc_both_builds.png")); L("shot", "hde_aoc_both_builds.png")
                if page.bar:
                    L("main", page.bar.main.text(), "port", page.bar.port.text(), "port_visible", page.bar.port.isVisible())
                win.close()
            QTimer.singleShot(900, snap)
        at(2500, go)
    elif phase == "banner":
        at(6000, lambda: shot("screenshot_store_banner.png"))
        at(7000, lambda: win.pages["store"].banner.clicked.emit())
        at(8500, lambda: (L("scroll after click", win.pages["store"].sc.verticalScrollBar().value()), shot("screenshot_banner_click_games.png")))
        at(9500, lambda: win.close())
    elif phase == "v115":
        at(1000, lambda: (win.resize(1440, 900), win.go("store")))
        def popup_shot():
            d = getattr(win, "gup_dialog", None); L("game update popup", bool(d and d.isVisible()), win.updates_list())
            base = win.grab()
            if d and d.isVisible():
                qp = QPainter(base); dp = d.grab(); qp.fillRect(base.rect(), QColor(0, 0, 0, 110))
                qp.drawPixmap((base.width() - dp.width()) // 2, (base.height() - dp.height()) // 2, dp); qp.end()
            base.save(os.path.join(out_dir, "update_popup.png")); L("shot", "update_popup.png")
            if d: d.close()
        at(6000, popup_shot)
        at(7000, lambda: (win.pages["store"].featured.go(0), shot("home_featured.png")))
        at(8000, lambda: win.pages["store"].scroll_to_games())
        at(9000, lambda: shot("home_games.png"))
        at(10000, lambda: win.open_product("fireout-shine"))
        at(11500, lambda: (L("status", win.svc.status("fireout-shine")), shot("store_page.png")))
        at(12500, lambda: win.open_library("fireout-shine"))
        at(14000, lambda: (shot("library.png"), L("default_install_done", win.svc.state.get("default_install_done"))))
        at(15000, lambda: win.close())
    elif phase == "announce":              # 3.3: catalog announcement card above the spotlight title (QA screenshots)
        local = os.environ.get("HDX_SMOKE_CATALOG")
        def load_local():
            if local:
                import ex_remote as rmod
                meta, titles, _sk = rmod.parse(json.load(open(local, encoding="utf-8")))
                win.svc.cat_meta = meta; win.svc.last_catalog_diff = win.svc._apply_titles(titles); win.rebuild_pages()
            st = win.pages["store"]
            L("catalog_version", win.svc.cat_meta.get("catalog_version"), "announcement", win.svc.announcement(), "spotlight", win.svc.spotlight(),
              "emblade status", win.svc.status("emblade-starheart"), "spotlight button", st.spotlight.bar.main.text() if st.spotlight.bar else None,
              "enabled", st.spotlight.bar.main.isEnabled() if st.spotlight.bar else None)
        at(1000, lambda: win.resize(1440, 900))
        at(9000, load_local)
        at(11000, lambda: (win.go("store"), win.pages["store"].sc.verticalScrollBar().setValue(0)))
        at(12500, lambda: shot("home_announcement.png"))
        at(13500, lambda: win.open_product("emblade-starheart"))
        at(15000, lambda: shot("emblade_product.png"))
        at(16000, lambda: (win.search.setText("Emblade")))
        at(17500, lambda: shot("emblade_search.png"))
        at(18500, lambda: win.close())
    elif phase == "storecheck":            # 1.1.11: CHECK FOR STORE UPDATES picks up a pushed catalog.json change live
        flag = os.environ.get("HDX_SMOKE_FLAG", "")
        def info(tag):
            svc = win.svc
            L(tag, "source", svc.cat_source, "version", svc.cat_meta.get("catalog_version"), "titles", len(svc.catalog), sorted(svc.catalog),
              "new", [a for a in svc.catalog if svc.is_new(a)], "anulment tagline", svc.catalog.get("the-anulment", {}).get("tagline", "")[:90],
              "store cards", len(win.pages["store"].cards), "error", svc.catalog_error)
        at(9000, lambda: (info("start"), win.go("updates")))
        at(10000, lambda: shot("store_before.png"))
        def wait_flag():
            if flag and not os.path.exists(flag):
                QTimer.singleShot(1000, wait_flag); return
            L("flag seen - pressing CHECK FOR STORE UPDATES"); win.go("updates"); win.check_store(); QTimer.singleShot(500, wait_done)
        def wait_done():
            if win.store_busy:
                QTimer.singleShot(500, wait_done); return
            L("result:", win.catalog_msg[0]); info("after"); shot("updates_after_storecheck.png")
            steps = [lambda: win.go("store"), lambda: shot("store_after.png"), lambda: win.go("library"), lambda: shot("library_after.png"),
                     lambda: win.open_product("the-anulment"), lambda: shot("product_after.png"), win.close]
            for k, f in enumerate(steps):
                QTimer.singleShot(800 * (k + 1), f)
        at(11000, wait_flag)
    elif phase == "ebooks":                # 1.1.12: data-driven rows - EBOOKS row, portrait cards, Ebooks filter, normal Install
        aid = os.environ.get("HDX_SMOKE_APP", "learn-japanese-easy"); local = os.environ.get("HDX_SMOKE_CATALOG")
        def load_local():
            if local:                       # QA only: apply a not-yet-pushed catalog.json exactly as a sync would
                import ex_remote as rmod
                doc = json.load(open(local, encoding="utf-8")); meta, titles, skipped = rmod.parse(doc)
                win.svc.cat_meta = meta; win.svc.last_catalog_diff = win.svc._apply_titles(titles); win.rebuild_pages()
            L("aid", aid, "rows", [r["id"] for r in win.svc.rows()], "book row", win.svc.row_of(aid) if aid in win.svc.catalog else None)
        def wait_cat(n=0):
            if not local and aid not in win.svc.catalog and n < 90:     # live: wait for the catalog sync to bring the book in
                if n % 10 == 0:
                    L("waiting for catalog", win.svc.cat_source, win.svc.cat_meta.get("catalog_version"))
                QTimer.singleShot(1000, lambda: wait_cat(n + 1)); return
            load_local(); L("source", win.svc.cat_source, "catalog_version", win.svc.cat_meta.get("catalog_version"))
            for k, f in enumerate((to_ebooks, lambda: shot("eb_store_row.png"), lambda: win.open_product(aid), lambda: shot("eb_product.png"),
                                   lib, lambda: shot("eb_library_filter.png"), install if os.environ.get("HDX_SMOKE_INSTALL") else win.close)):
                QTimer.singleShot(1200 * (k + 1), f)
        at(6000, wait_cat)
        def to_ebooks():
            win.go("store"); sp = win.pages["store"]; hl = sp.sections.get("EBOOKS")
            if hl:
                y = hl.mapTo(sp.sc.widget(), QPointF(0, 0).toPoint()).y(); sp.sc.verticalScrollBar().setValue(max(0, y - 40))
            L("EBOOKS section", bool(hl), "cards", [type(c).__name__ for c in sp.cards if c.aid == aid])
        def lib():
            win.go("library"); lp = win.pages["library"]; lp.set_kind("EBOOKS"); lp.select(aid)
            L("library filter EBOOKS items", [lp.list.item(i).text() for i in range(lp.list.count())])
        def install():
            L("status before", win.svc.status(aid)); win.open_product(aid); win.pages["product"].bar.on_main(); win._t0 = time.time()
            QTimer.singleShot(1500, wait)
        def wait():
            st = win.svc.status(aid) if aid in win.svc.catalog else "missing"
            if st in ("play",) or time.time() - win._t0 > 240:
                L("status after", st, "installed", win.svc.installed.get(aid), "%.0fs" % (time.time() - win._t0))
                win.open_product(aid); QTimer.singleShot(800, lambda: shot("eb_installed.png"))
                QTimer.singleShot(1500, lambda: (win.go("library"), win.pages["library"].select(aid)))
                QTimer.singleShot(2600, lambda: shot("eb_library_installed.png")); QTimer.singleShot(3500, win.close); return
            QTimer.singleShot(1000, wait)
    elif phase == "updates":               # 1.1.10: UPDATES page, outside change detection, UPDATE from the page
        aid = os.environ.get("HDX_SMOKE_APP", "the-anulment"); t0 = time.time()
        def st(tag):
            inf = win.svc.installed.get(aid) or {}
            L(tag, aid, "installed", inf.get("version"), "reg", inf.get("reg_version"), "file", inf.get("file_version"), "latest", win.svc.latest_version(aid),
              "src", win.svc.sources.get(aid), "status", win.svc.status(aid), "updates", win.svc.updates(), "errors", win.svc.check_errors)
        at(6000, lambda: (win.go("updates"), st("start")))
        at(7500, lambda: shot("updates_start.png"))
        def poll():
            if aid in win.svc.updates():
                st("detected outside change after %.0f s" % (time.time() - t0)); win.go("updates")
                QTimer.singleShot(1500, lambda: (shot("updates_detected.png"), L("click UPDATE"), win.svc.install(aid, update=True), QTimer.singleShot(1000, wait)))
                return
            if time.time() - t0 > 150:
                st("TIMEOUT no change seen"); win.close(); return
            QTimer.singleShot(2000, poll)
        def wait():
            j = win.svc.job_for(aid)
            if j:
                QTimer.singleShot(2000, wait); return
            win.local_rescan(); st("after update"); win.go("updates")
            QTimer.singleShot(1500, lambda: (shot("updates_after.png"), win.close()))
        at(8000, poll)
    elif phase == "fsupdate":              # 1.1.8: installed-version detection (4-part) + UPDATE applies and clears
        aid = os.environ.get("HDX_SMOKE_APP", "fireout-shine")
        def st(tag):
            win.svc.scan(); inf = win.svc.installed.get(aid) or {}
            L(tag, "installed", inf.get("version"), "source", inf.get("source"), "portables", inf.get("portables"), "latest", win.svc.latest_version(aid),
              "status", win.svc.status(aid), "outdated", win.svc.outdated_copies(aid), "updates", win.updates_list())
        at(6000, lambda: (st("before"), win.open_library(aid)))
        at(7500, lambda: shot("fsupdate_before.png"))
        def go():
            if win.svc.status(aid) == "update":
                L("click UPDATE"); win.svc.install(aid, update=True)
            QTimer.singleShot(1000, wait)
        def wait():
            j = win.svc.job_for(aid)
            if j:
                L("waiting", vars_job(j)); QTimer.singleShot(3000, wait); return
            st("after"); win.open_library(aid)
            QTimer.singleShot(1500, lambda: (shot("fsupdate_after.png"), win.close()))
        at(8000, go)
    elif phase == "sfc27":                 # 1.1.7: EX SPORTS SFC 27 listing - tile, product page, install, play, uninstall
        aid = "ex-sports-sfc27"
        at(1000, lambda: (win.resize(1440, 900), win.go("store")))
        at(7000, lambda: (L("online", win.svc.online, "in catalog", aid in win.svc.catalog, "latest", win.svc.latest_version(aid),
                            "choice", win.svc.install_choice(aid)), shot("sfc27_store_home.png")))
        at(8000, lambda: (win.search.setText("SFC"), None))
        at(9500, lambda: (shot("sfc27_search.png"), win.search.clear()))
        at(10000, lambda: win.open_product(aid))
        at(11500, lambda: (shot("sfc27_product.png"), win.svc.install(aid), L("install started")))
        def wait_inst():
            j = win.svc.job_for(aid)
            if j:
                L("waiting", vars_job(j)); QTimer.singleShot(2000, wait_inst); return
            win.svc.scan(); L("installed:", win.svc.installed.get(aid), "status", win.svc.status(aid)); win.open_library(aid)
            QTimer.singleShot(1500, lambda: (shot("sfc27_library.png"), L("play ->", win.svc.play(aid))))
            QTimer.singleShot(12000, lambda: (L("running", list(win.svc.running)), shot("sfc27_playing.png")))
            def unin():
                for aid2, (proc, _t) in list(win.svc.running.items()):
                    try: proc.kill()
                    except Exception: pass
                L("uninstall ->", win.svc.uninstall(aid))
                QTimer.singleShot(8000, lambda: (win.svc.scan(), L("after uninstall installed:", win.svc.installed.get(aid)), win.close()))
            QTimer.singleShot(16000, unin)
        at(13000, wait_inst)
    elif phase == "featonly":
        at(1000, lambda: (win.resize(1440, 900), win.go("store")))
        at(7000, lambda: (L("featured cards", win.pages["store"].featured.stack.count(), "arrows visible", win.pages["store"].featured.l.isVisible()), shot("home_featured_only.png")))
        at(16500, lambda: (L("after 9s index", win.pages["store"].featured.stack.currentIndex()), shot("home_featured_only_later.png")))
        at(17000, lambda: win.open_product("fireout-shine"))
        at(18500, lambda: shot("store_page_v116.png"))
        at(19000, lambda: win.close())
    elif phase == "nowish":
        at(1000, lambda: (win.resize(1440, 900), win.go("store")))
        at(6500, lambda: shot("home_featured_only.png"))
        at(7000, lambda: win.open_product("fireout-shine"))
        at(8500, lambda: (L("nav", [b.text() for b in win.findChildren(QPushButton) if b.isVisible() and b.objectName() == "nav"]), shot("no_wishlist.png")))
        at(9000, lambda: win.close())
    elif phase == "profile":
        dl = known_downloads(); L("downloads", dl)
        def comp(name, d):
            base = win.grab()
            if d is not None and d.isVisible():
                qp = QPainter(base); dp = d.grab(); qp.fillRect(base.rect(), QColor(0, 0, 0, 110))
                qp.drawPixmap((base.width() - dp.width()) // 2, (base.height() - dp.height()) // 2, dp); qp.end()
            base.save(os.path.join(out_dir, name)); L("shot", name)
        at(1000, lambda: (win.resize(1440, 900), win.go("profile")))
        at(6000, lambda: shot("ex_profile_empty.png"))
        at(6500, win.edit_profile)
        def filedlg():
            fd = QFileDialog(win.profile_dialog, "Choose a profile picture", dl, EditProfileDialog.PIC_FILTER); fd.setOption(QFileDialog.DontUseNativeDialog, True)
            fd.resize(900, 560); fd.show(); win._fd = fd; L("file dialog dir", fd.directory().absolutePath())
        at(7000, filedlg)
        at(8500, lambda: (comp("ex_profile_filedialog.png", win._fd), win._fd.close()))
        def bad():
            d = win.profile_dialog
            for f in ("not_a_picture.png", "huge_photo.jpg"):
                d.use_file(os.path.join(dl, f)); L("try", f, "->", d.picinfo.text(), "img", d.new_img is not None and d.new_img.size().toTuple())
            d.use_file(os.path.join(dl, "my_avatar.png")); d.bio.setPlainText(""); L("picked", d.picinfo.text())
        at(9000, bad)
        at(10000, lambda: comp("ex_profile_edit.png", win.profile_dialog))
        at(10500, lambda: win.profile_dialog.do_save())
        at(11300, lambda: (L("saved", win.profile.data, os.path.exists(win.profile.avatar_path)), shot("ex_profile_saved.png")))
        at(12000, lambda: win.close())
    elif phase == "definstall":
        at(1000, lambda: (win.resize(1440, 900), win.go("store")))
        at(12000, lambda: (L("status", win.svc.status("fireout-shine")), win.pages["store"].featured.go(0), shot("default_install_progress.png")))
        def waitplay():
            st = win.svc.status("fireout-shine"); L("status", st)
            if st not in ("play", "error") and time.time() - win._t0 < 400:
                return QTimer.singleShot(3000, waitplay)
            win.refresh_all(); win.pages["store"].featured.go(0)
            QTimer.singleShot(1500, lambda: (shot("default_install_done.png"), win.close()))
        at(13000, lambda: (setattr(win, "_t0", time.time()), waitplay()))
    elif phase == "featured":
        def both():
            f = win.pages["store"].featured; ims = []
            for k in range(f.stack.count()):
                f.go(k); QApplication.processEvents(); ims.append(f.grab())
            out = QPixmap(ims[0].width(), sum(i.height() + 16 for i in ims)); out.fill(QColor(BG)); qp = QPainter(out); y = 0
            for i in ims:
                qp.drawPixmap(0, y, i); y += i.height() + 16
            qp.end(); out.save(os.path.join(out_dir, os.environ.get("HDX_SMOKE_NAME", "screenshot_featured.png"))); L("shot featured")
        at(5000, both)
        at(6000, lambda: win.close())
    elif phase == "update":
        def comp(name):
            d = win.update_dialog
            base = win.grab(); qp = QPainter(base); qp.fillRect(base.rect(), QColor(0, 0, 0, 140))
            dg = d.grab(); qp.drawPixmap((base.width() - dg.width()) // 2, (base.height() - dg.height()) // 2, dg); qp.end()
            base.save(os.path.join(out_dir, name)); L("shot", name)
        at(9000, lambda: (L("dialog", bool(win.update_dialog), win.svc.self_latest and win.svc.self_latest.get("version")), comp("screenshot_update_prompt.png")))
        at(10000, lambda: win.update_dialog.start())
        at(16000, lambda: comp("screenshot_update_downloading.png"))
        at(36000, lambda: (L("info", win.update_dialog.info.text()), comp("screenshot_update_verified.png")))
        at(41000, lambda: win.close())
    elif phase == "1":
        at(7000, lambda: (L("online", win.svc.online, "installed", sorted(win.svc.installed)), shot("screenshot_store_home.png")))
        at(9000, lambda: win.open_product("piknott-celestika"))
        at(10500, lambda: shot("screenshot_product_page.png"))
        at(11500, lambda: win.open_product(target))
        at(12500, lambda: (win.svc.install(target), L("install started", target)))
        at(19000, lambda: (shot("screenshot_product_downloading.png"), win.go("downloads")))
        at(20500, lambda: (shot("screenshot_download_in_progress.png"), L("job", vars_job(win.svc.job_for(target)))))
        at(21500, lambda: (L("hard exit mid-download to test resume"), win.svc.save(), os._exit(0)))
    else:
        at(4000, lambda: (L("after restart job", vars_job(win.svc.job_for(target))), win.go("downloads")))
        at(5500, lambda: (shot("screenshot_download_resumed.png"), setattr(win.svc, "throttle", 0)))
        def wait_done():
            j = win.svc.job_for(target)
            if j:
                L("waiting", vars_job(j)); QTimer.singleShot(2000, wait_done); return
            L("job finished; installed:", win.svc.installed.get(target)); L("jobs", [(x.state, x.error, getattr(x, "verified", "")) for x in win.svc.jobs])
            win.open_library(target)
            QTimer.singleShot(1500, lambda: (L("play ->", win.svc.play(target)), win.refresh_all()))
            QTimer.singleShot(9000, lambda: (shot("screenshot_library_playing.png"), L("running", list(win.svc.running), "status", win.svc.status(target))))
            QTimer.singleShot(10000, lambda: (win.go("connect"), None))
            QTimer.singleShot(11500, lambda: shot("screenshot_ex_connect.png"))
            QTimer.singleShot(12500, lambda: (win.search.setText("dream"), None))
            QTimer.singleShot(14000, lambda: shot("screenshot_search.png"))
            QTimer.singleShot(15000, lambda: (win.search.clear(), win.go("library"), win.pages["library"].select("dream-vine")))
            QTimer.singleShot(16500, lambda: shot("screenshot_library.png"))
            def end():
                for aid, (p, t0) in list(win.svc.running.items()):
                    L("stopping", aid, "pid", p.pid); p.kill()
                QTimer.singleShot(2500, lambda: (L("playtime", win.svc.state["playtime"]), L("SMOKE OK"), win.close()))
            QTimer.singleShot(18000, end)
        at(7000, wait_done)
    for t, f in steps:
        QTimer.singleShot(t, f)


def vars_job(j):
    return None if not j else {"state": j.state, "done": j.done, "total": j.total, "err": j.error}


def main():
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv); app.setApplicationName(APP_NAME); app.setOrganizationName(PUBLISHER)
    app.setStyle("Fusion"); app.setStyleSheet(QSS); app.setWindowIcon(QIcon(res("assets", "icon.ico")))
    f = QFont("Segoe UI", 9); f.setFamilies(["Segoe UI", "Yu Gothic UI", "Meiryo", "MS Gothic", "Arial"]); app.setFont(f)
    if xc.WIN:
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("EXInc.HyperionDigitalEX")
        except Exception:
            pass
    # 1.1.10: one store per user - launching it again brings the running window forward (3 copies were running side by
    # side on the user's PC, each polling GitHub, hitting its rate limit and overwriting the others' state)
    if xc.WIN and not os.environ.get("HDX_SMOKE"):
        try:
            import ctypes
            k32 = ctypes.WinDLL("kernel32", use_last_error=True); u32 = ctypes.windll.user32
            k32.CreateMutexW.restype = ctypes.c_void_p
            app._hdx_mutex = k32.CreateMutexW(None, False, "Local\\HYPERION-DIGITAL-EX-single")
            if ctypes.get_last_error() == 183:                      # ERROR_ALREADY_EXISTS
                u32.FindWindowW.restype = ctypes.c_void_p
                h = u32.FindWindowW(None, APP_NAME)
                if h:
                    u32.ShowWindow(ctypes.c_void_p(h), 9); u32.SetForegroundWindow(ctypes.c_void_p(h))
                sys.exit(0)
        except SystemExit:
            raise
        except Exception:
            pass
    w = Main()
    if "--minimized" in sys.argv:
        w.showMinimized()
    else:
        w.show()
    if os.environ.get("HDX_SMOKE"):
        smoke(w, os.environ.get("HDX_SMOKE_OUT", "."), os.environ["HDX_SMOKE"])
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
