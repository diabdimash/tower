# tests/oklch.py
"""CSS oklch() colours as sRGB hex, so tests can hold the export's colours to the screen's."""

import math
import re
from pathlib import Path
from typing import Dict

INDEX_CSS = Path(__file__).resolve().parents[1] / 'frontend' / 'src' / 'index.css'


def oklch_to_hex(l: float, c: float, h: float) -> str:
    a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h))
    l_ = (l + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (l - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (l - 0.0894841775 * a - 1.2914855480 * b) ** 3
    rgb = (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
           -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
           -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)

    def encode(x: float) -> int:
        x = min(max(x, 0.0), 1.0)
        x = 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055
        return round(x * 255)

    return '#' + ''.join(f'{encode(x):02X}' for x in rgb)


def light_tokens() -> Dict[str, str]:
    """The light theme's colour tokens (the first :root block), as hex."""
    css = INDEX_CSS.read_text(encoding='utf-8')
    root = css[css.index(':root'):]
    root = root[:root.index('}')]
    tokens = {name: oklch_to_hex(float(l), float(c), float(h))
              for name, l, c, h in re.findall(r'--([\w-]+):\s*oklch\(([\d.]+)\s+([\d.]+)\s+([\d.]+)\)', root)}
    tokens.update((name, '#' + value.upper())
                  for name, value in re.findall(r'--([\w-]+):\s*#([0-9a-fA-F]{6})\b', root))
    return tokens


if __name__ == '__main__':
    for name, value in light_tokens().items():
        print(name, value)
