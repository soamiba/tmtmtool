"""File import/export helpers."""

from __future__ import annotations

import shutil
import zipfile
from dataclasses import dataclass
from pathlib import Path

from .keyword_store import Keyword
from .replacer import ReplacementResult, replace_keywords


TEXT_SUFFIXES = {".txt", ".md", ".csv", ".json", ".xml", ".html", ".htm", ".log"}
OFFICE_SUFFIXES = {".docx", ".xlsx", ".pptx"}
SUPPORTED_SUFFIXES = TEXT_SUFFIXES | OFFICE_SUFFIXES
TEXT_ENCODINGS = ("utf-8", "utf-8-sig", "gbk")


@dataclass(frozen=True)
class FileSummary:
    path: Path
    counts: dict[str, int]

    @property
    def total(self) -> int:
        return sum(self.counts.values())


def is_supported(path: Path) -> bool:
    return path.suffix.lower() in SUPPORTED_SUFFIXES


def preview_file(path: Path, keywords: list[Keyword]) -> FileSummary:
    suffix = path.suffix.lower()
    if suffix in TEXT_SUFFIXES:
        text, _encoding = _read_text(path)
        return FileSummary(path=path, counts=replace_keywords(text, keywords).counts)
    if suffix in OFFICE_SUFFIXES:
        return FileSummary(path=path, counts=_preview_office(path, keywords))
    raise ValueError(f"暂不支持此文件类型：{suffix}")


def export_file(source: Path, target: Path, keywords: list[Keyword]) -> FileSummary:
    if source.resolve() == target.resolve():
        raise ValueError("导出文件不能覆盖原文件")

    suffix = source.suffix.lower()
    if suffix in TEXT_SUFFIXES:
        text, encoding = _read_text(source)
        result = replace_keywords(text, keywords)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(result.text, encoding=encoding)
        return FileSummary(path=target, counts=result.counts)
    if suffix in OFFICE_SUFFIXES:
        return _export_office(source, target, keywords)
    raise ValueError(f"暂不支持此文件类型：{suffix}")


def _read_text(path: Path) -> tuple[str, str]:
    last_error: UnicodeDecodeError | None = None
    for encoding in TEXT_ENCODINGS:
        try:
            return path.read_text(encoding=encoding), encoding
        except UnicodeDecodeError as error:
            last_error = error
    raise ValueError("无法识别文本编码，请转为 UTF-8 或 GBK 后重试") from last_error


def _preview_office(path: Path, keywords: list[Keyword]) -> dict[str, int]:
    totals: dict[str, int] = {}
    with zipfile.ZipFile(path, "r") as package:
        for name in package.namelist():
            if not name.lower().endswith(".xml"):
                continue
            try:
                text = package.read(name).decode("utf-8")
            except UnicodeDecodeError:
                continue
            _merge_counts(totals, replace_keywords(text, keywords).counts)
    return totals


def _export_office(source: Path, target: Path, keywords: list[Keyword]) -> FileSummary:
    target.parent.mkdir(parents=True, exist_ok=True)
    temp_target = target.with_suffix(target.suffix + ".tmp")
    totals: dict[str, int] = {}
    try:
        with zipfile.ZipFile(source, "r") as source_package:
            with zipfile.ZipFile(temp_target, "w", compression=zipfile.ZIP_DEFLATED) as target_package:
                for item in source_package.infolist():
                    content = source_package.read(item.filename)
                    if item.filename.lower().endswith(".xml"):
                        content, result = _replace_xml_content(content, keywords)
                        _merge_counts(totals, result.counts)
                    target_package.writestr(item, content)
        shutil.move(str(temp_target), str(target))
    finally:
        if temp_target.exists():
            temp_target.unlink()
    return FileSummary(path=target, counts=totals)


def _replace_xml_content(content: bytes, keywords: list[Keyword]) -> tuple[bytes, ReplacementResult]:
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        return content, ReplacementResult(text="", counts={})
    result = replace_keywords(text, keywords)
    return result.text.encode("utf-8"), result


def _merge_counts(target: dict[str, int], source: dict[str, int]) -> None:
    for key, value in source.items():
        target[key] = target.get(key, 0) + value

