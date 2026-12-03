## What's new in v1.1.0-beta.1 (test version)

A new look and a lot of new features, on Windows, Linux, macOS and Android.

**New design**
- Desktop: a sidebar with Home, Search, Queue, Saved and Settings. Android: tabs along the bottom, Settings behind the gear.
- Album covers everywhere, light / dark / system theme, and a Simple mode that only shows what you need (Normal shows everything).
- Settings now hold everything you set once: save folder, where to look, Spotify, updates, theme and more.

**Adding songs**
- Home has three ways in: Paste list, Playlist link (Spotify, Apple Music or SoundCloud, recognised automatically) and Import file (.txt, .csv, .m3u).
- Search songs, albums and artists with their covers, listen to a 30-second preview, and add a song or a whole album with one tap.
- Lines no longer need " - ": "Artist Title" works too.
- Spotify links work on Android as well now. Setting up the Client ID shows a warning first (use a spare Spotify account), with Chosic as the no-account option.

**Downloading**
- SoundCloud is tried last, after Bandcamp and YouTube.
- Every finished song shows where it came from: Bandcamp, YouTube or SoundCloud.
- A failed song can be fixed by pasting a YouTube, Bandcamp or SoundCloud link for it; the failed list can be saved as a .txt file.
- Optional: lyrics in the files (time-synced where available), Artist / Album folders, evened-out volume, a .m3u8 playlist file next to every list.
- Android: "Only on Wi-Fi", and a notification when a list is done.

**Saved and Sync**
- Saved lists your recent downloads, your playlist links (Sync downloads only the songs added since last time) and failed songs.

**Languages**
- SEVBY speaks about 40 languages. Change it with the globe icon (shown on the first start too).

**Updates**
- "Update now" downloads the new version inside the app, checks it against the release's checksums, and installs it (Android asks once to allow it). Every release now includes SHA256SUMS.txt.
- The downloader (yt-dlp) is checked daily, with "Update now" and "Test sources" in Settings.

Your folder, settings and lists are kept when you update.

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
