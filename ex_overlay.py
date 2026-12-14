"""3.9: in-game overlay for games launched from HYPERION DIGITAL EX. Esc (low-level keyboard hook, key is NOT swallowed)
toggles a topmost overlay while an HDE-launched game window is in the foreground. No DLL injection."""
import os, sys, re, json, ctypes, threading, time, subprocess
from ctypes import wintypes

WH_KEYBOARD_LL = 13
WM_KEYDOWN, WM_SYSKEYDOWN = 0x0100, 0x0104
VK_ESCAPE = 0x1B


class EscWatcher:
    """Calls on_esc() (from the hook thread) when Esc is pressed and the foreground window belongs to a watched game pid."""

    def __init__(self, on_esc):
        self.on_esc = on_esc
        self.pids = set()
        self.hook = None
        self.thread = None
        self.tid = None
        self.ok = False
        self._proc = None

    def start(self):
        if os.name != "nt" or self.thread:
            return
        self.thread = threading.Thread(target=self._run, daemon=True); self.thread.start()

    def _foreground_pid(self):
        u = ctypes.windll.user32
        h = u.GetForegroundWindow()
        pid = wintypes.DWORD()
        u.GetWindowThreadProcessId(h, ctypes.byref(pid))
        return pid.value

    def _run(self):
        u = ctypes.windll.user32
        k = ctypes.windll.kernel32
        HOOKPROC = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM)

        class KBDLLHOOKSTRUCT(ctypes.Structure):
            _fields_ = [("vkCode", wintypes.DWORD), ("scanCode", wintypes.DWORD), ("flags", wintypes.DWORD),
                        ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]

        u.CallNextHookEx.restype = ctypes.c_ssize_t
        u.CallNextHookEx.argtypes = [wintypes.HHOOK, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM]
        u.SetWindowsHookExW.restype = wintypes.HHOOK
        u.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, wintypes.HINSTANCE, wintypes.DWORD]

        def proc(n, w, l):
            try:
                if n >= 0 and w in (WM_KEYDOWN, WM_SYSKEYDOWN):
                    kb = ctypes.cast(l, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
                    if kb.vkCode == VK_ESCAPE and self.pids and self._foreground_pid() in self.pids:
                        self.on_esc()
            except Exception:
                pass
            return u.CallNextHookEx(None, n, w, l)   # never swallow Esc: the game still receives it

        self._proc = HOOKPROC(proc)
        self.tid = k.GetCurrentThreadId()
        self.hook = u.SetWindowsHookExW(WH_KEYBOARD_LL, self._proc, k.GetModuleHandleW(None), 0)
        self.err = k.GetLastError()
        if not self.hook:
            self.hook = u.SetWindowsHookExW(WH_KEYBOARD_LL, self._proc, None, 0); self.err2 = k.GetLastError()
        self.ok = bool(self.hook)
        msg = wintypes.MSG()
        while u.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            u.TranslateMessage(ctypes.byref(msg)); u.DispatchMessageW(ctypes.byref(msg))


def process_tree(root_pid):
    """root pid plus its descendants (games often relaunch themselves through a launcher)"""
    pids = {root_pid}
    if os.name != "nt":
        return pids
    try:
        TH32CS_SNAPPROCESS = 0x2

        class PE(ctypes.Structure):
            _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ProcessID", wintypes.DWORD),
                        ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
                        ("th32ParentProcessID", wintypes.DWORD), ("pcPriClassBase", ctypes.c_long), ("dwFlags", wintypes.DWORD),
                        ("szExeFile", ctypes.c_char * 260)]
        k = ctypes.windll.kernel32
        snap = k.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
        pairs = []
        e = PE(); e.dwSize = ctypes.sizeof(PE)
        ok = k.Process32First(snap, ctypes.byref(e))
        while ok:
            pairs.append((e.th32ProcessID, e.th32ParentProcessID))
            ok = k.Process32Next(snap, ctypes.byref(e))
        k.CloseHandle(snap)
        grew = True
        while grew:
            grew = False
            for pid, ppid in pairs:
                if ppid in pids and pid not in pids:
                    pids.add(pid); grew = True
    except Exception:
        pass
    return pids


def _ver(v):
    try:
        return tuple(int(x) for x in re.findall(r"\d+", str(v))[:3])
    except Exception:
        return ()


def ecs_exe():
    """installed EX CREATOR STUDIO exe (per-user Inno path, or InstallLocation from its uninstall key), or None"""
    cands = []
    local = os.environ.get("LOCALAPPDATA", "")
    if local:
        cands.append(os.path.join(local, "Programs", "EX CREATOR STUDIO", "EX CREATOR STUDIO.exe"))
    if os.name == "nt":
        try:
            import winreg
            for root, flag in ((winreg.HKEY_CURRENT_USER, 0), (winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_64KEY), (winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_32KEY)):
                try:
                    k = winreg.OpenKey(root, r"Software\Microsoft\Windows\CurrentVersion\Uninstall\{C3E7A1D4-5B2F-4E8A-9C61-0A1B2C3D4E5F}_is1", 0, winreg.KEY_READ | flag)
                    loc = winreg.QueryValueEx(k, "InstallLocation")[0]
                    if loc:
                        cands.append(os.path.join(loc, "EX CREATOR STUDIO.exe"))
                except OSError:
                    pass
        except Exception:
            pass
    for p in cands:
        if os.path.isfile(p):
            return p
    return None


def status_path():
    return os.path.join(os.environ.get("LOCALAPPDATA", ""), "EX Creator Studio", "recorder_status.json")


def read_status():
    try:
        with open(status_path(), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else None
    except Exception:
        return None


def ecs_supports_overlay(exe):
    """EX CREATOR STUDIO 1.6.4+: exe file version >= 1.6.4, or a status file written by 1.6.4+"""
    st = read_status()
    if st and _ver(st.get("version")) >= (1, 6, 4):
        return True
    v = None
    try:
        import ex_connect as xc
        v = xc.file_version(exe)
    except Exception:
        v = None
    if not v and os.name == "nt":
        try:
            import winreg
            k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Uninstall\{C3E7A1D4-5B2F-4E8A-9C61-0A1B2C3D4E5F}_is1")
            v = winreg.QueryValueEx(k, "DisplayVersion")[0]
        except Exception:
            v = None
    return bool(v) and _ver(v) >= (1, 6, 4)


def ecs_command(exe, *args):
    subprocess.Popen([exe] + list(args), cwd=os.path.dirname(exe), close_fds=True,
                     creationflags=0x08000000 if os.name == "nt" else 0)


def recording_seconds(st):
    try:
        t = st.get("started_at")
        if not t:
            return 0
        import datetime
        t = t.replace("Z", "+00:00")
        dt = datetime.datetime.fromisoformat(t)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=datetime.timezone.utc)
        return max(0, int((datetime.datetime.now(datetime.timezone.utc) - dt).total_seconds()))
    except Exception:
        return 0


def recordings_dir():
    d = os.path.join(os.path.expanduser("~"), "Videos")
    if os.name == "nt":
        try:
            import ctypes.wintypes as wt
            # Videos known folder
            class GUID(ctypes.Structure):
                _fields_ = [("a", wt.DWORD), ("b", wt.WORD), ("c", wt.WORD), ("d", ctypes.c_ubyte * 8)]
            g = GUID(0x18989B1D, 0x99B5, 0x455B, (ctypes.c_ubyte * 8)(0x84, 0x1C, 0xAB, 0x7C, 0x74, 0xE4, 0xDD, 0xFC))
            p = ctypes.c_wchar_p()
            if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(g), 0, None, ctypes.byref(p)) == 0 and p.value:
                d = p.value
        except Exception:
            pass
    return d
