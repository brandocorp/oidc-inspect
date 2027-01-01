#!/usr/bin/env python3
"""Print the countersign digest of a Terraform configuration directory.

This must match internal/configdigest in countersign byte for byte. The
test vector in test_configdigest.py enforces that.
"""

import hashlib
import os
import stat
import sys

IGNORED_DIRS = {".git", ".terraform"}


def read_files(root):
    files = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORED_DIRS)
        for name in filenames:
            path = os.path.join(dirpath, name)
            if os.path.islink(path):
                raise SystemExit(f"{os.path.relpath(path, root)} is a symbolic link")
            if not stat.S_ISREG(os.stat(path).st_mode):
                raise SystemExit(f"{os.path.relpath(path, root)} is not a regular file")
            rel = os.path.relpath(path, root).replace(os.sep, "/")
            with open(path, "rb") as f:
                files[rel] = f.read()
    return files


def digest(files):
    h = hashlib.sha256()
    for name in sorted(files):
        data = files[name]
        h.update(name.encode() + b"\x00" + str(len(data)).encode() + b"\x00")
        h.update(data)
    return "sha256:" + h.hexdigest()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: configdigest.py <directory>")
    print(digest(read_files(sys.argv[1])))
