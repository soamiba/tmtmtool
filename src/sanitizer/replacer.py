"""Keyword replacement engine."""

from __future__ import annotations

from dataclasses import dataclass

from .keyword_store import Keyword


@dataclass(frozen=True)
class ReplacementResult:
    text: str
    counts: dict[str, int]

    @property
    def total(self) -> int:
        return sum(self.counts.values())


def sorted_keywords(keywords: list[Keyword]) -> list[Keyword]:
    return sorted(
        [item for item in keywords if item.text],
        key=lambda item: len(item.text),
        reverse=True,
    )


def count_matches(text: str, keywords: list[Keyword]) -> dict[str, int]:
    return {item.text: text.count(item.text) for item in sorted_keywords(keywords) if text.count(item.text)}


def replace_keywords(text: str, keywords: list[Keyword]) -> ReplacementResult:
    counts: dict[str, int] = {}
    output = text
    for item in sorted_keywords(keywords):
        count = output.count(item.text)
        if count:
            counts[item.text] = count
            output = output.replace(item.text, item.replacement)
    return ReplacementResult(text=output, counts=counts)

