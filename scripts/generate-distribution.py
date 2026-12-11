#!/usr/bin/env python3
import hashlib
import json
import re
import subprocess
import sys


VERSION = "omp-read-1"
ARCHIVE_SHA = "122e3455f0346ad2ffe62af5eca50335b3be042e65e3fce28a8482e13d9d0a15"
SIZES = [8_388_608] * 22 + [1_650_559]


def main():
    commit, = sys.argv[1:]
    if not re.fullmatch("[a-f0-9]{40}", commit):
        raise SystemExit("Expected a full immutable Git commit")
    parts = []
    archive = hashlib.sha256()
    for i, size in enumerate(SIZES):
        name = f"part-{i:02}"
        data = subprocess.check_output(
            ["git", "show", f"{commit}:runtime/{VERSION}/{name}"],
        )
        if len(data) != size:
            raise SystemExit(f"Unexpected size: {name}")
        archive.update(data)
        parts.append({"name": name, "bytes": size,
                      "sha256": hashlib.sha256(data).hexdigest()})
    if archive.hexdigest() != ARCHIVE_SHA:
        raise SystemExit("Combined bytes do not match the runtime pin")
    print(json.dumps({
        "schema": 1, "version": VERSION, "commit": commit,
        "archiveBytes": sum(SIZES), "archiveSha256": ARCHIVE_SHA,
        "parts": parts,
    }, separators=(",", ":")))


if __name__ == "__main__":
    main()
