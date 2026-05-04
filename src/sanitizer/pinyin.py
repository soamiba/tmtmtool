"""Small pinyin-initial helper with no external dependency."""

from __future__ import annotations


_GB2312_INITIALS = (
    (-20319, "a"),
    (-20283, "b"),
    (-19775, "c"),
    (-19218, "d"),
    (-18710, "e"),
    (-18526, "f"),
    (-18239, "g"),
    (-17922, "h"),
    (-17417, "j"),
    (-16474, "k"),
    (-16212, "l"),
    (-15640, "m"),
    (-15165, "n"),
    (-14922, "o"),
    (-14914, "p"),
    (-14630, "q"),
    (-14149, "r"),
    (-14090, "s"),
    (-13318, "t"),
    (-12838, "w"),
    (-12556, "x"),
    (-11847, "y"),
    (-11055, "z"),
)


def char_initial(char: str) -> str:
    """Return a lowercase pinyin initial for one Chinese character when possible."""

    if not char:
        return ""
    if char.isascii():
        return char[0].lower() if char[0].isalnum() else ""

    try:
        encoded = char.encode("gb2312")
    except UnicodeEncodeError:
        return ""

    if len(encoded) != 2:
        return ""

    code = encoded[0] * 256 + encoded[1] - 65536
    result = ""
    for threshold, initial in _GB2312_INITIALS:
        if code >= threshold:
            result = initial
        else:
            break
    return result


def initials(text: str) -> str:
    """Return compact initials for Chinese and alphanumeric text."""

    return "".join(char_initial(char) for char in text).upper()

