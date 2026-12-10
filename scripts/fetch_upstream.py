"""Download verified optional references for the local oracle tests."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import TypedDict, cast
from urllib.request import Request, urlopen


class Reference(TypedDict):
    file: str
    url: str
    bytes: int
    sha256: str


def main() -> None:
    base = Path(__file__).resolve().parents[1] / "tests" / "upstream"
    manifest = json.loads((base / "MANIFEST.json").read_text(encoding="utf-8"))
    data_dir = base / "data"
    data_dir.mkdir(exist_ok=True)
    for row in cast(list[Reference], manifest):
        request = Request(
            row["url"],
            headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US,en;q=0.9"},
        )
        with urlopen(request, timeout=30) as reply:
            data = reply.read(row["bytes"] + 1)
        if len(data) != row["bytes"] or hashlib.sha256(data).hexdigest() != row["sha256"]:
            raise SystemExit(f"{row['file']}: source bytes changed; verify before updating the pin")
        (data_dir / row["file"]).write_bytes(data)
        print(f"{row['file']}: {row['sha256']}")


if __name__ == "__main__":
    main()
