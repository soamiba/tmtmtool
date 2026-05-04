"""Local keyword storage."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .pinyin import initials


@dataclass(frozen=True)
class Keyword:
    text: str
    replacement: str


def normalize_keyword(text: str, replacement: str | None = None) -> Keyword:
    clean_text = text.strip()
    clean_replacement = (replacement or "").strip()
    if not clean_text:
        raise ValueError("关键词不能为空")
    if not clean_replacement:
        clean_replacement = initials(clean_text)
    if not clean_replacement:
        raise ValueError("无法生成替换值，请手动填写拼音首字母")
    return Keyword(text=clean_text, replacement=clean_replacement)


class KeywordStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> list[Keyword]:
        if not self.path.exists():
            return []
        with self.path.open("r", encoding="utf-8") as file:
            raw_items = json.load(file)
        keywords: list[Keyword] = []
        for item in raw_items:
            if isinstance(item, dict):
                keywords.append(normalize_keyword(str(item.get("text", "")), str(item.get("replacement", ""))))
        return keywords

    def save(self, keywords: list[Keyword]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = [{"text": item.text, "replacement": item.replacement} for item in keywords]
        with self.path.open("w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)

