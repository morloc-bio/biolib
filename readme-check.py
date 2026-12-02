#!/usr/bin/env python3
"""Run the examples of a module README and check their output.

The README's `## Examples` section holds ```sh blocks. The first block sets
up (writes and builds a program) and must succeed; in every later block the
first line is a command and the remaining lines are exactly what it prints.
All blocks run in one fresh directory, in order, with bash.

usage: readme-check.py README.md [WORKDIR]
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile


def blocks(text):
    m = re.search(r"^## Examples\s*$", text, re.M)
    if not m:
        sys.exit("no '## Examples' section")
    rest = text[m.end():]
    nxt = re.search(r"^## ", rest, re.M)
    if nxt:
        rest = rest[: nxt.start()]
    return re.findall(r"```sh\n(.*?)```", rest, re.S)


def main():
    readme = sys.argv[1]
    bs = blocks(open(readme).read())
    if not bs:
        sys.exit("no example blocks")
    made = len(sys.argv) <= 2
    work = tempfile.mkdtemp(prefix="readme-check-") if made else sys.argv[2]
    os.makedirs(work, exist_ok=True)
    setup = subprocess.run(["bash", "-e", "-c", bs[0]], cwd=work, capture_output=True, text=True)
    if setup.returncode != 0:
        print(setup.stdout[-2000:], setup.stderr[-2000:])
        sys.exit("setup failed (in %s)" % work)
    fails = 0
    for b in bs[1:]:
        lines = b.rstrip("\n").split("\n")
        cmd, want = lines[0], "\n".join(lines[1:])
        r = subprocess.run(["bash", "-c", cmd], cwd=work, capture_output=True, text=True)
        got = r.stdout.rstrip("\n")
        if r.returncode != 0 or got != want:
            fails += 1
            print("FAIL: %s\n  exit %d\n  want:\n%s\n  got:\n%s\n  stderr:\n%s" % (cmd, r.returncode, want, got, r.stderr[-1000:]))
        else:
            print("ok: %s" % cmd)
    print("%s: %d of %d examples pass" % (readme, len(bs) - 1 - fails, len(bs) - 1))
    if fails:
        sys.exit("kept %s" % work)
    if made:
        shutil.rmtree(work)


if __name__ == "__main__":
    main()
