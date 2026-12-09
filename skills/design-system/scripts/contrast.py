#!/usr/bin/env python3
"""WCAG 2 contrast ratio of colour pairs (stdlib only), for as:design-system.

Usage: contrast.py "<foreground>:<background>" …   e.g. contrast.py "#1f2937:#ffffff" "#fff:#2563eb"
Colours are #rgb or #rrggbb (opaque only). Prints a JSON list, one object per pair:
{"pair", "ratio" (2 decimals), "aa_text" (>= 4.5, body text), "aa_large" (>= 3.0, large text and UI controls)}.
Errors are printed as `ERROR …` lines and exit with code 1. Used by: ../SKILL.md (steps 4 and 7).
"""

from __future__ import annotations

import json
import re
import sys

HEX = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})")


def luminance(colour: str) -> float:
    digits = colour[1:]
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)
    channels = []
    for i in (0, 2, 4):
        c = int(digits[i : i + 2], 16) / 255
        channels.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    r, g, b = channels
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(foreground: str, background: str) -> float:
    lighter, darker = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def check(pair: str) -> dict:
    parts = pair.split(":")
    if len(parts) != 2 or not all(HEX.fullmatch(p.strip()) for p in parts):
        raise ValueError(f"'{pair}' is not <#rgb|#rrggbb>:<#rgb|#rrggbb>")
    value = ratio(parts[0].strip(), parts[1].strip())  # thresholds on the unrounded value, as WCAG requires
    return {"pair": pair, "ratio": round(value, 2), "aa_text": value >= 4.5, "aa_large": value >= 3.0}


def main(argv: list[str]) -> int:
    if not argv:
        print('ERROR usage: contrast.py "<foreground>:<background>" …')
        return 1
    try:
        print(json.dumps([check(p) for p in argv], indent=1))
    except ValueError as exc:
        print(f"ERROR {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
