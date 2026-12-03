## What's new in v1.0.6

**Android – fixes updating to the new signing key**
- v1.0.5 introduced a new signing key, but a mistake in how it was set up made Android 9 and newer refuse the update ("App not installed"). v1.0.6 fixes that: it installs over **v1.0.4 or v1.0.5** as a normal update, keeping your folder, settings and lists. Nothing was lost – phones simply stayed on their version.
- Every release is now tested on an Android emulator by installing the previous versions and updating over them, so this can't happen again.
- After this update, only updates signed with the new key can replace your app; the old key can no longer be used to update it.
- The app itself is the same as v1.0.4.

**Windows / Linux / macOS**
- No changes from v1.0.4.

---

## Install (Windows / Linux / macOS)

Everything is included (downloader engine, ffmpeg); nothing else to install.

1. Under **Assets** below, download **SEVBY-Windows.zip**, **SEVBY-Linux.zip**, or **SEVBY-macOS.zip**.
2. Extract it and run the **SEVBY** program inside.
   - Windows: if SmartScreen warns, **More info → Run anyway** (the app isn't code-signed yet).
   - macOS: right-click → **Open** the first time to get past Gatekeeper.
3. Your settings are kept in your home folder between versions.

## Install (Android)

Under **Assets** below, download the APK for your phone — **`SEVBY-…-arm64-v8a.apk`** for most phones
(or `…-universal.apk` if unsure). Open it, allow installing unknown apps if prompted, then **Install**.
Allow music/audio and notifications on first launch.
