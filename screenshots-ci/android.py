"""Screenshots of a released SEVBY APK on an emulator. usage: android.py <package> <apk> <label> <outdir> <songs.txt>"""
import re, subprocess, sys, time, traceback, xml.etree.ElementTree as ET
from pathlib import Path

pkg, apk, label, out, songs = sys.argv[1:]
out = Path(out); out.mkdir(parents=True, exist_ok=True)

def note(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True)
    with open(out / f"{label}-log.txt", "a") as f: f.write(s + "\n")
def adb(*a, **k):
    return subprocess.run(["adb", *a], capture_output=True, **k).stdout
def sh(c): return adb("shell", c).decode(errors="replace")

def nodes():
    sh("uiautomator dump /sdcard/ui.xml")
    xml = sh("cat /sdcard/ui.xml")
    try: return list(ET.fromstring(xml).iter("node"))
    except ET.ParseError: return []

def find(rid=None, text=None):
    for n in nodes():
        if rid and n.get("resource-id", "").endswith(":id/" + rid): pass
        elif text and (re.fullmatch(text, n.get("text", ""), re.I) or re.fullmatch(text, n.get("content-desc", ""), re.I)): pass
        else: continue
        x0, y0, x1, y1 = map(int, re.findall(r"\d+", n.get("bounds")))
        return (x0 + x1) // 2, (y0 + y1) // 2
    return None

def tap(rid=None, text=None, tries=3, wait=2):
    for _ in range(tries):
        p = find(rid, text)
        if p:
            sh(f"input tap {p[0]} {p[1]}"); time.sleep(wait); note("tapped", rid or text); return True
        time.sleep(2)
    note("NOT FOUND:", rid or text); return False

def shot(name):
    if find(text="Wait"): tap(text="Wait", tries=1, wait=5)   # emulator launcher pop-up
    time.sleep(2)
    (out / f"{label}-{name}.png").write_bytes(adb("exec-out", "screencap", "-p")); note("shot", name)

def swipe(up=True, n=1):
    for _ in range(n):
        sh("input swipe 540 1700 540 900 400" if up else "input swipe 540 700 540 1900 200"); time.sleep(1)

def scroll_to(rid):
    for _ in range(8):
        if find(rid): return True
        swipe()
    return False

try:
    note(adb("install", "-r", apk).decode())
    sh(f"pm grant {pkg} android.permission.POST_NOTIFICATIONS")
    sh("settings put global hide_error_dialogs 1")   # no "launcher isn't responding" pop-ups over the app
    # clean status bar (Android's own demo mode)
    sh("settings put global sysui_demo_allowed 1")
    for c in ("enter", "clock -e hhmm 1000", "battery -e level 100 -e plugged false",
              "network -e wifi show -e level 4 -e mobile hide", "notifications -e visible false"):
        sh(f"am broadcast -a com.android.systemui.demo -e command {c}")
    adb("push", songs, "/sdcard/Download/Road trip.txt")
    sh("am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d 'file:///sdcard/Download/Road trip.txt'")
    sh("mkdir -p /sdcard/Music")
    sh(f"am start -n {pkg}/io.github.obamna1234.sevby.MainActivity"); time.sleep(20)
    for _ in range(3): tap(text="Wait", tries=1)
    # About & updates first: install the newer downloader the app offers, as any user would
    if tap("about", wait=12):
        shot("about")
        if tap("updateYtdlp", wait=45): shot("about-updated")
        sh(f"am force-stop {pkg}")
        sh(f"am start -n {pkg}/io.github.obamna1234.sevby.MainActivity"); time.sleep(12)
    shot("start")
    if tap("loadTxt", wait=4):
        if not tap(text=r"Road trip\.txt", tries=2, wait=4):
            tap(text="Show roots"); tap(text="Downloads"); tap(text=r"Road trip\.txt", wait=4)
        shot("import")
    if tap("appleMusic"):
        shot("apple-music"); sh("input keyevent 4"); time.sleep(1)
        if find(text="Apple Music playlist link"): sh("input keyevent 4"); time.sleep(1)
    if scroll_to("chooseFolder") and tap("chooseFolder", wait=4):
        if not find(text="Music"):
            tap(text="Show roots"); tap(text=r"(sdk_gphone.*|Android SDK.*|Pixel.*|Internal storage)", wait=3)
        tap(text="Music", wait=3); tap(text="Use this folder"); tap(text="Allow", wait=3)
    scroll_to("srcYoutube"); swipe(); shot("settings")
    if scroll_to("start") and tap("start", wait=0):
        swipe()
        for i in range(1, 7):
            (out / f"{label}-downloading{i}.png").write_bytes(adb("exec-out", "screencap", "-p")); time.sleep(.5)
        for _ in range(100):
            if find(text="Start Download") or find("retryFailed"): break
            time.sleep(5)
        swipe(n=2); shot("finished")
except Exception:
    note(traceback.format_exc()); shot("debug")
