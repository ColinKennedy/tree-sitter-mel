"""Download freely shared MEL scripts from two hobbyist sites into ``external_corpus/``.

mayec.eu: scripts free to use with credit. ndhaussy.free.fr: "Free Maya Mel scripts".
Files stay local (git-ignored) and are only used to test the parser.
"""

from __future__ import annotations

import io
import re
import urllib.request
import zipfile
from pathlib import Path
from urllib.parse import urljoin

DEST = Path(__file__).resolve().parent.parent / "external_corpus"
SITES = {"mayec_eu": "https://mayec.eu/scripts", "ndhaussy": "http://ndhaussy.free.fr/melScript/"}


def get(url: str) -> bytes:
    """Return the bytes at ``url``."""
    with urllib.request.urlopen(
        urllib.request.Request(
            url, headers={"User-Agent": "Mozilla/5.0 (corpus fetch for parser tests)"}
        ),
        timeout=60,
    ) as handle:
        return handle.read()


def main() -> None:
    """Download every linked ``.mel`` and ``.zip`` and keep the MEL / MA files."""
    for name, base in SITES.items():
        out = DEST / name
        out.mkdir(parents=True, exist_ok=True)
        html = get(base).decode("utf-8", "replace")
        count = 0
        for href in sorted(set(re.findall(r'href="([^"]+\.(?:mel|zip|ma))"', html, re.I))):
            try:
                data = get(urljoin(base if base.endswith("/") else base + "/", href))
            except Exception as error:  # noqa: BLE001
                print("skip", href, error)
                continue
            if href.lower().endswith(".zip"):
                try:
                    archive = zipfile.ZipFile(io.BytesIO(data))
                except zipfile.BadZipFile:
                    continue
                for member in archive.namelist():
                    if member.lower().endswith((".mel", ".ma")) and ".." not in member:
                        target = out / Path(href).stem / member
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(archive.read(member))
                        count += 1
            else:
                (out / Path(href).name).write_bytes(data)
                count += 1
        print(name, count)


if __name__ == "__main__":
    main()
