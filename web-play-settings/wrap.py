"""Add the portfolio's shared settings shell without changing game assets."""
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
from urllib.parse import urlsplit, unquote
from guide import with_guide

class Portfolio(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cards = set()

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag != "a" or "card" not in (data.get("class") or "").split():
            return
        u = urlsplit(data.get("href") or "")
        if u.scheme or u.netloc:
            return
        parts = PurePosixPath(unquote(u.path).strip("/")).parts
        if parts and all(re.fullmatch(r"[a-zA-Z0-9_-]+", p) for p in parts):
            self.cards.add("/".join(parts))

def assemble(site: Path, assets: Path):
    listing = Portfolio()
    listing.feed((site / "index.html").read_text(encoding="utf-8"))
    required = {"billiards", "delivery", "campus", "zombie", "orienteering", "campus/route"}
    missing = required - listing.cards
    if missing:
        raise ValueError(f"Published games missing from portfolio: {sorted(missing)}")
    # Serve the audio-only test at top level so the OS can route media keys directly.
    audio_test = "hearing-your-days/q05"
    if audio_test in listing.cards:
        destination = site / audio_test
        destination.mkdir(parents=True, exist_ok=True)
        for name in ("index.html", "player.js", "a.mp3", "b.mp3", "c.mp3", "one.mp3", "two.mp3", "three.mp3", "intro.mp3", "repeat.mp3", "guide.mp3", "again.mp3", "done.mp3", "key.mp3"):
            shutil.copyfile(assets.parent / audio_test / name, destination / name)
    chapter = "hearing-your-days/chapter1"
    if chapter in listing.cards:
        destination = site / chapter
        destination.mkdir(parents=True, exist_ok=True)
        for name in ["index.html","player.js","a1.mp3","a2.mp3","a3.mp3","again.mp3","b1.mp3","b2.mp3","b3.mp3","c1.mp3","c2.mp3","c3.mp3","d1.mp3","d2.mp3","d3.mp3","done.mp3","end.mp3","guide.mp3","open.mp3","post.mp3","x1.mp3","x2.mp3","x3.mp3","y1.mp3","y2.mp3","y3.mp3"]:
            shutil.copyfile(assets.parent / chapter / name, destination / name)
    native = {chapter, "campus/route", "zombie-world-labyrinth", audio_test}  # game itself supplies 設定 → 我的遊戲主頁
    # Keep the eight-chapter audio game outside the iframe for media keys.
    full_story = "hearing-your-days/play"
    if full_story in listing.cards:
        destination = site / full_story
        destination.mkdir(parents=True, exist_ok=True)
        files = ["index.html", "player.js", "guide.mp3", "again.mp3", "done.mp3", "debug.html", "debug.js"]
        for name in files + [f"{i}.bin" for i in range(49)]:
            shutil.copyfile(assets.parent / full_story / name, destination / name)
        native.add(full_story)
    template = (assets / "template.html").read_text(encoding="utf-8")
    if "__TITLE__" not in template or "__FRAME__" not in template:
        raise ValueError("Invalid settings template")
    shared = site / "_play-settings"
    shared.mkdir(parents=True, exist_ok=True)
    for name in ("settings.js", "settings.css"):
        shutil.copyfile(assets / name, shared / name)
    wrapped = set()
    for path in sorted(listing.cards - native):
        folder = site / path
        index = folder / "index.html"
        target = folder / "_game.html"
        if not index.is_file():
            raise ValueError(f"Game page missing: {path}")
        if target.is_file():
            raise ValueError(f"Original entry collision: {path}")
        original = index.read_bytes()
        decoded = original.decode("utf-8")
        found = re.search(r"<title[^>]*>(.*?)</title>", decoded, re.I|re.S)
        title = unescape(found[1]).strip() if found else "網頁遊戲"
        target.write_bytes(original)
        html = template.replace("__TITLE__", escape(title, quote=True)).replace("__FRAME__", "./_game.html")
        info = assets / "games" / (path.replace("/", "--") + ".json")
        if info.is_file(): html = with_guide(html, info)
        elif path in required: raise ValueError(f"Missing game guide: {path}")
        index.write_text(html, encoding="utf-8")
        if target.read_bytes() != original:
            raise ValueError(f"Changed game runner: {path}")
        wrapped.add(path)
    print(f"Settings shell: {', '.join(sorted(wrapped))}; native: {', '.join(sorted(native))}")

if __name__ == "__main__":
    assemble(Path(sys.argv[1]), Path(__file__).resolve().parent)
