"""Render a local, per-game help and release summary, with no script injection."""
from html import escape
import json

MARKER = "<!-- __GAME_INFO__ -->"

def with_guide(template, path):
    data = json.loads(path.read_text(encoding="utf-8"))
    def section(title, entries, list_type):
        if not entries or not all(isinstance(x, str) and x.strip() for x in entries):
            raise ValueError(f"{path}: expected non-empty text ({title})")
        items = "".join(f"<li>{escape(x)}</li>" for x in entries)
        return (
            f'<details class="play-guide"><summary>{title}</summary>'
            f'<{list_type}>{items}</{list_type}></details>'
        )
    guides = section("玩法說明", data["play"], "ol") + section("更新紀錄摘要", data["releases"], "ul")
    if MARKER not in template:
        raise ValueError("Settings template is missing its guide marker.")
    return template.replace(MARKER, guides)
