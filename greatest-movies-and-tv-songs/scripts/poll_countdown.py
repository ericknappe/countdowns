#!/usr/bin/env python3
"""Fetch the current WXPN 2026 countdown snapshot for GitHub Pages."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_FILE = ROOT / "greatest-movie-songs" / "data" / "cd2026.json"
SOURCE_URL = "https://origin.xpn.org/countdown/2026/json/cd2026.json?t=29939417"
TIME_ZONE = ZoneInfo("America/New_York")


def active_survey_window(now: datetime | None = None) -> bool:
    current = now.astimezone(TIME_ZONE) if now else datetime.now(TIME_ZONE)
    return 8 <= current.hour < 20


def source_url_with_fresh_t() -> str:
    """Refresh the source's numeric t query parameter (likely a cache key)."""
    parts = urlsplit(SOURCE_URL)
    query = [(key, value) for key, value in parse_qsl(parts.query, keep_blank_values=True) if key != "t"]
    # The supplied t value is minute-sized; keep that apparent format.
    query.append(("t", str(int(time.time() // 60))))
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment))


def fetch_rows() -> list[dict]:
    url = source_url_with_fresh_t()
    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "Cache-Control": "no-cache",
            "User-Agent": "greatest-movie-songs-poller/1.0",
        },
    )
    with urlopen(request, timeout=30) as response:
        content_type = response.headers.get("Content-Type", "")
        body = response.read().decode("utf-8-sig")

    try:
        data = json.loads(body)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"XPN response was not valid JSON ({content_type}): {exc}") from exc

    if not isinstance(data, list) or not data:
        raise RuntimeError("XPN response must be a non-empty JSON array; leaving the previous snapshot untouched")
    if any(not isinstance(row, dict) for row in data):
        raise RuntimeError("XPN JSON array contains a non-object row; leaving the previous snapshot untouched")
    if not any(row.get("rank") is not None and row.get("id") is not None for row in data):
        raise RuntimeError("XPN response has no rows with both id and rank; leaving the previous snapshot untouched")
    return data


def load_previous() -> object | None:
    if not OUTPUT_FILE.exists():
        return None
    try:
        return json.loads(OUTPUT_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def set_github_output(changed: bool) -> None:
    output_path = os.environ.get("GITHUB_OUTPUT")
    if output_path:
        with open(output_path, "a", encoding="utf-8") as output:
            output.write(f"changed={'true' if changed else 'false'}\n")


def main() -> int:
    if os.environ.get("GITHUB_EVENT_NAME") == "schedule" and not active_survey_window():
        print("Outside the 8 a.m.–8 p.m. America/New_York survey window; skipping.")
        set_github_output(False)
        return 0

    try:
        data = fetch_rows()
    except (HTTPError, URLError, TimeoutError, RuntimeError) as exc:
        print(f"Poll failed: {exc}", file=sys.stderr)
        return 1

    previous = load_previous()
    if previous == data:
        print(f"Unchanged: {len(data)} rows.")
        set_github_output(False)
        return 0

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    rendered = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    fd, temporary_path = tempfile.mkstemp(prefix="cd2026-", suffix=".json", dir=OUTPUT_FILE.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as output:
            output.write(rendered)
        os.replace(temporary_path, OUTPUT_FILE)
    finally:
        if os.path.exists(temporary_path):
            os.unlink(temporary_path)

    print(f"Updated {OUTPUT_FILE.relative_to(ROOT)} with {len(data)} rows.")
    set_github_output(True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
