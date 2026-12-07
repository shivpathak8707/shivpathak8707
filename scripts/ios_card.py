
import urllib.request
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path

BASE_URL = "https://cdn.jsdelivr.net/npm/simple-icons@v16/icons/"

def get_icon(name):
    request = urllib.request.Request(
        BASE_URL + name + ".svg",
        headers={"User-Agent": "GitHub-Profile-Generator"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        root = ET.fromstring(response.read())

    paths = []

    for element in root.iter():
        if element.tag.split("}")[-1] == "path":
            path = element.attrib.get("d", "")
            if path:
                paths.append(path)

    if not paths:
        raise RuntimeError(f"Icon not found: {name}")

    return paths


def draw_icon(paths, x, y, scale, color):
    content = ""

    for path in paths:
        content += (
            f'<path d="{escape(path, quote=True)}" '
            f'fill="{color}"/>'
        )

    return (
        f'<g transform="translate({x},{y}) scale({scale})">'
        f'{content}</g>'
    )


icons = {
    name: get_icon(name)
    for name in ["apple", "swift", "xcode"]
}

badges = [
    ("Swift", "swift", "#FA7343", 100),
    ("SwiftUI", "swift", "#007AFF", 118),
    ("UIKit", "apple", "#147EFB", 100),
    ("Xcode", "xcode", "#147EFB", 105),
    ("iOS", "apple", "#000000", 80)
]

badge_svg = ""
x = 142

for label, icon, color, width in badges:

    badge_svg += f"""
    <rect x="{x}" y="94" width="{width}" height="34"
          rx="7" fill="{color}" stroke="#40404A"/>

    {draw_icon(icons[icon], x + 10, 102, 0.75, "#FFFFFF")}

    <text x="{x + 36}" y="116"
          font-size="15" font-weight="600"
          fill="#FFFFFF">{label}</text>
    """

    x += width + 10


svg = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="1000" height="150"
     viewBox="0 0 1000 150">

  <defs>
    <linearGradient id="background"
                    x1="0%" y1="0%"
                    x2="100%" y2="100%">
      <stop offset="0%" stop-color="#151522"/>
      <stop offset="100%" stop-color="#0C0C12"/>
    </linearGradient>
  </defs>

  <rect x="1" y="1" width="998" height="148"
        rx="14" fill="url(#background)"
        stroke="#7776A8"/>

  {draw_icon(icons["apple"], 37, 45, 2.5, "#FFFFFF")}

  <line x1="115" y1="24"
        x2="115" y2="126"
        stroke="#626270" stroke-width="1.5"/>

  <g font-family="Arial, Helvetica, sans-serif">

    <text x="142" y="43"
          font-size="27"
          font-weight="bold"
          fill="#FFFFFF">
      iOS Development
    </text>

    <text x="142" y="72"
          font-size="17"
          fill="#C5C5CE">
      Building native iOS apps with a focus on performance, UI/UX, and real-world use cases.
    </text>

    {badge_svg}

  </g>

</svg>
"""

Path("ios-development.svg").write_text(
    svg,
    encoding="utf-8"
)

print("iOS Development card generated successfully.")
