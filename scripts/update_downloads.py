#!/usr/bin/env python3
"""Generate downloads.svg from GitHub Release asset download counts."""

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

OWNER = "Bogdan-RO"
REPOSITORY = "NFSU2-Hybrid-Trainer"
OUTPUT = Path("downloads.svg")

GITHUB_MARK = (
    "M12 0C5.37 0 0 5.37 0 12c0 5.3 3.438 9.8 "
    "8.205 11.387.6.11.82-.26.82-.577v-2.234"
    "c-3.338.726-4.043-1.416-4.043-1.416-.546-1.387"
    "-1.333-1.756-1.333-1.756-1.09-.745.083-.729.083-.729"
    " 1.205.084 1.84 1.237 1.84 1.237 1.07 1.834"
    " 2.807 1.304 3.492.997.108-.775.418-1.305.762-1.605"
    "-2.665-.3-5.467-1.334-5.467-5.931 0-1.311.469-2.381"
    " 1.236-3.221-.124-.303-.536-1.524.117-3.176"
    " 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399"
    " 3.003-.404 1.02.005 2.047.138 3.006.404"
    " 2.291-1.552 3.297-1.23 3.297-1.23.655 1.652"
    ".243 2.873.12 3.176.77.84 1.235 1.91 1.235 3.221"
    " 0 4.609-2.807 5.628-5.479 5.921.43.372.823"
    " 1.102.823 2.222v3.293c0 .319.216.694.825.576"
    "C20.565 21.796 24 17.297 24 12c0-6.63-5.37-12-12-12z"
)


def get_release_downloads():
    token = os.environ.get("GITHUB_TOKEN", "")
    repo = os.environ.get("GITHUB_REPOSITORY", f"{OWNER}/{REPOSITORY}")
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "nfsu2-download-badge-generator",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    total = 0
    page = 1
    while True:
        url = f"https://api.github.com/repos/{repo}/releases?per_page=100&page={page}"
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                releases = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, urllib.error.HTTPError) as exc:
            raise RuntimeError(f"GitHub API request failed: {exc}") from exc

        if not releases:
            break
        for release in releases:
            for asset in release.get("assets", []):
                total += int(asset.get("download_count", 0))
        if len(releases) < 100:
            break
        page += 1
    return total


def make_svg(downloads):
    value = f"{downloads:,}"
    height = 20
    label_width = 94
    value_width = max(34, 13 + len(value) * 7)
    width = label_width + value_width

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg"
     width="{width}" height="{height}" viewBox="0 0 {width} {height}"
     role="img" aria-label="downloads: {escape(value)}">
  <title>downloads: {escape(value)}</title>
  <clipPath id="badge-clip">
    <rect width="{width}" height="{height}" rx="3"/>
  </clipPath>
  <g clip-path="url(#badge-clip)">
    <rect width="{label_width}" height="{height}" fill="#24292F"/>
    <rect x="{label_width}" width="{value_width}" height="{height}" fill="#3D444D"/>
    <path d="{GITHUB_MARK}" fill="#FFFFFF"
          transform="translate(6 2) scale(0.67)"/>
    <g fill="#FFFFFF" font-family="Verdana,Geneva,sans-serif"
       font-size="11" font-weight="400">
      <text x="29" y="14">downloads</text>
      <text x="{label_width + value_width / 2}" y="14"
            text-anchor="middle">{escape(value)}</text>
    </g>
  </g>
</svg>
'''
    return svg


def main():
    try:
        count = get_release_downloads()
        OUTPUT.write_text(make_svg(count), encoding="utf-8")
        print(f"Updated {OUTPUT} — {count} release asset downloads")
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
