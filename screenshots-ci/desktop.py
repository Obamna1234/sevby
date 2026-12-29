"""Screenshots of a released SEVBY / SEVBY HQ desktop build, driven by mouse clicks on what OCR finds.
usage: desktop.py <label> <outdir> <songs.txt> <config name> <command...>"""
import json, os, subprocess, sys, tempfile, time, traceback
from pathlib import Path
import pyautogui, pytesseract
from PIL import Image, ImageOps

label, out, songs, cfgname, *cmd = sys.argv[1:]
out = Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
WIN, MAC = sys.platform == "win32", sys.platform == "darwin"
pyautogui.FAILSAFE = False
if WIN:
    import ctypes, ctypes.wintypes as wt
    ctypes.windll.user32.SetProcessDPIAware()
    exe = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if os.path.exists(exe): pytesseract.pytesseract.tesseract_cmd = exe
# neutral folders: no user name can appear in any picture
music = Path("C:/Music" if WIN else "/Users/Shared/Music" if MAC else "/tmp/Music")
music.mkdir(exist_ok=True)
songfile = music.parent / "Road trip.txt" if WIN else music / "Road trip.txt"
songfile.write_text(Path(songs).read_text(encoding="utf-8"), encoding="utf-8")
(Path.home() / cfgname).write_text(json.dumps({"last_folder": str(music)}), encoding="utf-8")

def note(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True)
    with open(out / f"{label}-log.txt", "a", encoding="utf-8") as f: f.write(s + "\n")

def screen():
    if MAC:
        p = os.path.join(tempfile.gettempdir(), "s.png")
        subprocess.run(["screencapture", "-x", p], check=True)
        im = Image.open(p).convert("RGB")
        w = pyautogui.size()[0]
        if im.width != w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        return im
    from PIL import ImageGrab
    return ImageGrab.grab().convert("RGB")

def windows():
    """[(title, (x0, y0, x1, y1))] of visible windows."""
    res = []
    if WIN:
        u = ctypes.windll.user32
        def cb(h, _):
            if u.IsWindowVisible(h):
                b = ctypes.create_unicode_buffer(200); u.GetWindowTextW(h, b, 200)
                r = wt.RECT(); ctypes.windll.dwmapi.DwmGetWindowAttribute(h, 9, ctypes.byref(r), ctypes.sizeof(r))
                if b.value: res.append((b.value, (r.left, r.top, r.right, r.bottom)))
            return True
        u.EnumWindows(ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)(cb), 0)
    elif MAC:
        import Quartz
        for w in Quartz.CGWindowListCopyWindowInfo(Quartz.kCGWindowListOptionOnScreenOnly, Quartz.kCGNullWindowID):
            b = w["kCGWindowBounds"]
            if w.get("kCGWindowLayer") == 0 and b["Height"] > 150:
                title = w.get("kCGWindowName") or w.get("kCGWindowOwnerName") or ""
                res.append((str(title), (int(b["X"]), int(b["Y"]), int(b["X"] + b["Width"]), int(b["Y"] + b["Height"]))))
    else:
        ids = subprocess.run(["xdotool", "search", "--onlyvisible", "--name", "."], capture_output=True, text=True).stdout.split()
        for i in ids:
            name = subprocess.run(["xdotool", "getwindowname", i], capture_output=True, text=True).stdout.strip()
            info = subprocess.run(["xwininfo", "-frame", "-id", i], capture_output=True, text=True).stdout
            v = {k.strip(): val.strip() for k, _, val in (l.partition(":") for l in info.splitlines())}
            try:
                x, y = int(v["Absolute upper-left X"]), int(v["Absolute upper-left Y"])
                w, h = int(v["Width"]), int(v["Height"])
            except (KeyError, ValueError): continue
            if h > 150 and name: res.append((name, (x, y, x + w, y + h)))
    return res

def window(title_part):
    for t, box in windows():
        if title_part.lower() in t.lower(): return box
    return None

def lines(box):
    im = screen().crop(box)
    found = []
    if MAC:   # Apple's own text recognition (no extra install)
        import Vision, Foundation, io
        big = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
        buf = io.BytesIO(); big.save(buf, "PNG"); raw = buf.getvalue()
        req = Vision.VNRecognizeTextRequest.alloc().init()
        req.setUsesLanguageCorrection_(False)
        data = Foundation.NSData.dataWithBytes_length_(raw, len(raw))
        Vision.VNImageRequestHandler.alloc().initWithData_options_(data, None).performRequests_error_([req], None)
        for obs in req.results() or []:
            text = str(obs.topCandidates_(1)[0].string()); bb = obs.boundingBox()
            x, w = bb.origin.x * im.width, bb.size.width * im.width
            y, h = (1 - bb.origin.y - bb.size.height) * im.height, bb.size.height * im.height
            row, pos = [], 0
            for word in text.split():
                pos = text.index(word, pos)
                row.append((word, box[0] + x + w * pos / len(text), box[1] + y, w * len(word) / len(text), h))
                pos += len(word)
            found.append(row)
        return found
    for invert in (True, False):
        g = ImageOps.grayscale(im)
        if invert: g = ImageOps.invert(g)
        g = g.resize((g.width * 2, g.height * 2), Image.LANCZOS)
        d = pytesseract.image_to_data(g, config="--psm 11", output_type=pytesseract.Output.DICT)
        rows = {}
        for i, word in enumerate(d["text"]):
            if word.strip():
                rows.setdefault((d["block_num"][i], d["par_num"][i], d["line_num"][i]), []).append(i)
        for idx in rows.values():
            found.append([(d["text"][i], box[0] + d["left"][i] / 2, box[1] + d["top"][i] / 2,
                           d["width"][i] / 2, d["height"][i] / 2) for i in idx])
    return found

def find(phrase, box):
    want = phrase.lower().split()
    for row in lines(box):
        words = [w[0].lower().strip(".,:…") for w in row]
        for s in range(len(words) - len(want) + 1):
            if all(want[k] in words[s + k] for k in range(len(want))):
                a, b = row[s], row[s + len(want) - 1]
                return (round((a[1] + b[1] + b[3]) / 2), round(a[2] + a[4] / 2))
    return None

def click(phrase, box, tries=3):
    for _ in range(tries):
        p = find(phrase, box)
        if p:
            pyautogui.moveTo(*p); time.sleep(.3); pyautogui.click(); time.sleep(1.5)
            note("clicked", phrase, p); return True
        time.sleep(2)
    note("NOT FOUND:", phrase); return False

def shot(name, box):
    pyautogui.moveTo(5, 5); time.sleep(1.5)
    screen().crop(box).save(out / f"{label}-{name}.png", optimize=True)
    note("shot", name, box)

def launch():
    return subprocess.Popen(cmd, start_new_session=not WIN)

def stop(p):
    if WIN:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        subprocess.run(["taskkill", "/F", "/IM", Path(cmd[0]).name], capture_output=True)
    else:
        import signal
        try: os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError: pass
    time.sleep(5)

def wait_main():
    for _ in range(60):
        time.sleep(2)
        m = window("Playlist to") or window("SEVBY")
        if m: break
    time.sleep(12)
    m = window("Playlist to") or window("SEVBY")
    pyautogui.click(m[0] + 300, m[1] + 12); time.sleep(1)
    return m

def close(dlg):
    if MAC: pyautogui.click(dlg[0] + 14, dlg[1] + 14)   # the window's red close button
    else:
        pyautogui.click(dlg[0] + 200, dlg[1] + 12); pyautogui.hotkey("alt", "f4")
    time.sleep(2)

def scroll(box, steps):
    pyautogui.moveTo(box[2] - 40, (box[1] + box[3]) // 2)
    for _ in range(abs(steps)):
        pyautogui.scroll((-1 if steps > 0 else 1) * (360 if WIN else 5 if MAC else 3)); time.sleep(.15)
    time.sleep(1.5)

if MAC:   # keep the Dock out of the window pictures
    subprocess.run("defaults write com.apple.dock autohide -bool true; killall Dock", shell=True)
proc = launch()
try:
    main = wait_main()
    note("screen", pyautogui.size(), "windows", windows())
    if label.startswith("beta"):
        for t, b in windows():
            if t == "Language": close(b)
        shot("home", window("SEVBY")); raise SystemExit
    # About & updates first: it offers the newer downloader, which we install as any user would
    if click("About", main):
        time.sleep(10)
        dlg = window("About") or main
        shot("about", dlg)
        got = click("Update to", dlg, 1)
        if not got:
            p = find("Update available", dlg)
            if p:
                pyautogui.click((dlg[0] + dlg[2]) // 2, p[1] + 40); got = True; note("clicked under status", p)
        if got:
            for _ in range(40):
                time.sleep(3)
                if find("Restart now", dlg): break
            shot("about-updated", dlg)
        stop(proc); proc = launch(); main = wait_main()
    shot("start", main)
    # playlist import from a .txt file
    if click("Import", main):
        time.sleep(3)
        if MAC: pyautogui.hotkey("command", "shift", "g"); time.sleep(1.5)
        pyautogui.write(str(songfile), interval=.03); time.sleep(1)
        pyautogui.press("enter"); time.sleep(2)
        if MAC: pyautogui.press("enter")
        time.sleep(6); pyautogui.click(main[0] + 300, main[1] + 12)
        shot("import", main)
    if click("Apple Music", main):
        time.sleep(2)
        dlg = window("Apple Music playlist") or main
        shot("apple-music", dlg); close(dlg)
    back = find("Song list", main)
    if back and click("Spotify playlist link", main):
        shot("spotify", main); pyautogui.click(*back); time.sleep(2)
    for _ in range(12):
        if find("YouTube only", main): break
        scroll(main, 2)
    shot("settings", main)
    if label.startswith("hq"):
        for _ in range(12):
            if find("Jamendo Client ID", main): break
            scroll(main, 1)
        shot("quality", main)
    for _ in range(12):
        if find("Start Download", main): break
        scroll(main, 2)
    started = click("Start Download", main, 1)
    if not started:
        p = find("Open folder", main)
        if p:
            pyautogui.click(main[0] + int((main[2] - main[0]) * .4), p[1] - 45); started = True; note("clicked above Open folder", p)
    if started:
        scroll(main, 14)
        for i in range(1, 5):   # several early frames; the best one is picked by eye
            shot(f"downloading{i}", main)
        for i in range(80):
            time.sleep(4)
            if find("Retry failed", main) or find("Open the folder", main): break
        time.sleep(3)
except SystemExit:
    pass
except Exception:
    note(traceback.format_exc())
    screen().save(out / f"{label}-debug-fullscreen.png")
finally:
    stop(proc)
    log = Path.home() / cfgname.replace("config.json", "log.txt")
    if log.exists():
        (out / f"{label}-app-log.txt").write_text(log.read_text(encoding="utf-8", errors="replace"), encoding="utf-8")
