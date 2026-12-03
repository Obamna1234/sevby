#!/usr/bin/env python3
"""Translations for SEVBY (desktop and Android) – one place for every language.

  python i18n/i18n.py extract   writes i18n/source.json: every English text the apps show
  python i18n/i18n.py build     writes sevby_strings.py (desktop) and android/.../values-*/strings.xml

Translations live in i18n/<code>.json as {"English text": "translated text"}. A missing or empty entry
simply shows the English text. Placeholders ({n}, %1$d, %2$s …) must stay exactly as they are.
"""
import ast, json, os, re, sys, xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.join(ROOT, "sevby_app.py")
RES = os.path.join(ROOT, "android", "app", "src", "main", "res")
HERE = os.path.dirname(os.path.abspath(__file__))

# Android resource folders for each language (old and new names where Android used both).
ANDROID_DIRS = {
    "id": ["values-in", "values-b+id"], "ms": ["values-ms"], "ca": ["values-ca"], "cs": ["values-cs"],
    "da": ["values-da"], "de": ["values-de"], "es": ["values-es"], "es-419": ["values-b+es+419"],
    "fil": ["values-tl", "values-b+fil"], "fr": ["values-fr"], "hr": ["values-hr"], "it": ["values-it"],
    "hu": ["values-hu"], "nl": ["values-nl"], "nb": ["values-nb"], "pl": ["values-pl"], "pt": ["values-pt"],
    "pt-BR": ["values-pt-rBR"], "ro": ["values-ro"], "sk": ["values-sk"], "fi": ["values-fi"], "sv": ["values-sv"],
    "vi": ["values-vi"], "tr": ["values-tr"], "el": ["values-el"], "bg": ["values-bg"], "ru": ["values-ru"],
    "sr": ["values-sr"], "uk": ["values-uk"], "he": ["values-iw", "values-b+he"], "ar": ["values-ar"],
    "fa": ["values-fa"], "ur": ["values-ur"], "hi": ["values-hi"], "bn": ["values-bn"], "th": ["values-th"],
    "ko": ["values-ko"], "ja": ["values-ja"], "zh-Hans": ["values-zh-rCN", "values-b+zh+Hans"],
    "zh-Hant": ["values-zh-rTW", "values-b+zh+Hant"],
}

STEP_TEXTS = [  # shown by the desktop app while a song is worked on (passed through T() at display time)
    "Checking the folder\u2026", "Searching Bandcamp\u2026", "Downloading from Bandcamp\u2026", "Looking up album info\u2026",
    "Searching YouTube\u2026", "Searching SoundCloud\u2026", "Evening out the volume\u2026", "Looking for lyrics\u2026",
    "Source", "Bandcamp + YouTube", "Bandcamp only", "YouTube only",
    # SEVBY HQ's own settings (its window adds these)
    "Audio quality", "Best available (M4A)", "Standard (MP3)",
    "Best keeps YouTube's original audio (no re-encoding) as M4A; Standard converts everything to MP3 (plays on any device)",
    "Jamendo + Internet Archive first", "Creative Commons copies, lossless (FLAC) when found. Off by default",
    "Your own Jamendo Client ID (optional)", "From devportal.jamendo.com",
]


def desktop_texts():
    s = open(APP, encoding="utf-8").read()
    out = []
    for m in re.finditer(r'\bT\(\s*((?:"(?:[^"\\]|\\.)*"\s*)+)', s):
        lits = re.findall(r'"(?:[^"\\]|\\.)*"', m.group(1))
        out.append("".join(ast.literal_eval(l) for l in lits))
    return out + STEP_TEXTS


def android_texts():
    """{id: text} and {plural id: {quantity: text}} from values/strings.xml (in Android's escaping)."""
    tree = ET.parse(os.path.join(RES, "values", "strings.xml"))
    strings, plurals = {}, {}
    for el in tree.getroot():
        if el.get("translatable") == "false":
            continue
        if el.tag == "string":
            strings[el.get("name")] = unescape(el.text or "")
        elif el.tag == "plurals":
            plurals[el.get("name")] = {i.get("quantity"): unescape(i.text or "") for i in el}
    return strings, plurals


def unescape(t):
    return t.replace("\\'", "'").replace('\\"', '"').replace("\\n", "\n").replace("\\@", "@").replace("\\?", "?")


def escape(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = t.replace("\\", "\\\\").replace("'", "\\'").replace('"', '\\"').replace("\n", "\\n")
    if t[:1] in "@?":
        t = "\\" + t
    return t


def extract():
    texts = []
    for t in desktop_texts():
        if t not in texts:
            texts.append(t)
    strings, plurals = android_texts()
    for t in list(strings.values()) + [q for p in plurals.values() for q in p.values()]:
        if t not in texts:
            texts.append(t)
    json.dump(texts, open(os.path.join(HERE, "source.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(texts)} texts -> i18n/source.json")


PH = re.compile(r"\{[a-z_]+(?::[^}]*)?\}|%\d\$[sd]|%%|\n")


def check(src, tr):
    """A translation must keep exactly the same placeholders."""
    return sorted(PH.findall(src)) == sorted(PH.findall(tr))


def build():
    langs = {}
    for f in sorted(os.listdir(HERE)):
        if f.endswith(".json") and f not in ("source.json",):
            code = f[:-5]
            data = json.load(open(os.path.join(HERE, f), encoding="utf-8"))
            good = {k: v for k, v in data.items() if v and isinstance(v, str) and check(k, v)}
            bad = [k for k, v in data.items() if v and not check(k, v)]
            if bad:
                print(f"{code}: {len(bad)} translations dropped (placeholders changed)")
            langs[code] = good
    # desktop
    py = ['"""Generated by i18n/i18n.py build – do not edit by hand; edit i18n/<language>.json instead."""',
          "STRINGS = {"]
    for code, d in langs.items():
        py.append(f"    {code!r}: {{")
        for k, v in d.items():
            py.append(f"        {k!r}: {v!r},")
        py.append("    },")
    py.append("}")
    open(os.path.join(ROOT, "sevby_strings.py"), "w", encoding="utf-8").write("\n".join(py) + "\n")
    # android
    strings, plurals = android_texts()
    for code, d in langs.items():
        lines = ['<?xml version="1.0" encoding="utf-8"?>',
                 "<!-- Generated by i18n/i18n.py build – edit i18n/" + code + ".json instead. -->", "<resources>"]
        for k, en in strings.items():
            if d.get(en):
                lines.append(f'    <string name="{k}">{escape(d[en])}</string>')
        for k, qs in plurals.items():
            if all(d.get(v) for v in qs.values()):
                lines.append(f'    <plurals name="{k}">')
                for q, en in qs.items():
                    lines.append(f'        <item quantity="{q}">{escape(d[en])}</item>')
                lines.append("    </plurals>")
        lines.append("</resources>")
        for folder in ANDROID_DIRS.get(code, []):
            os.makedirs(os.path.join(RES, folder), exist_ok=True)
            open(os.path.join(RES, folder, "strings.xml"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"built {len(langs)} languages")


if __name__ == "__main__":
    {"extract": extract, "build": build}[sys.argv[1] if len(sys.argv) > 1 else "extract"]()
