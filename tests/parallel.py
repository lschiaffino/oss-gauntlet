"""Run the same tests as `python3 -m unittest discover -s tests`, a few tests per process.

    python3 tests/parallel.py [-j N]

Every test works in its own temporary directory, so they can run side by side. Most of the time goes to
waiting for `git` and fake `gh` processes. A class is split in batches of at most BATCH tests: one process
per class left the last cores idle while the longest class finished.
Exits 1 when a batch fails, with its output, or when it didn't run all its tests.
"""
import argparse
import os
import re
import subprocess
import sys
import time
import unittest
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))


BATCH = 6


def tests(suite):
    """{"test_oss.Suite": ["test_oss.Suite.test_a", ...], ...}: the tests discovery finds in each class."""
    found = {}
    for t in suite:
        if isinstance(t, unittest.TestSuite):
            for name, ids in tests(t).items():
                found.setdefault(name, []).extend(ids)
        else:
            name = f"{type(t).__module__}.{type(t).__qualname__}"
            if name.startswith("unittest.loader."):  # a module that failed to import
                sys.exit(f"could not load {t.id()}")
            found.setdefault(name, []).append(t.id())
    return found


def batches(found, size=BATCH):
    """[(class, its next tests, at most size)], the classes with more tests first, so a long one doesn't start last."""
    return [(name, found[name][i:i + size]) for name in sorted(found, key=lambda n: -len(found[n]))
            for i in range(0, len(found[name]), size)]


def run(ids):
    r = subprocess.run([sys.executable, "-m", "unittest", *ids], cwd=HERE, text=True, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT)
    ran = re.search(r"^Ran (\d+) test", r.stdout, re.M)
    return r.returncode, int(ran.group(1)) if ran else 0, r.stdout


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("-j", type=int, default=max(1, (os.cpu_count() or 2) - 2), help="processes (default: cores - 2)")
    jobs = p.parse_args().j
    found = tests(unittest.defaultTestLoader.discover(HERE))
    started, total, failed = time.time(), 0, set()
    with ThreadPoolExecutor(max(1, jobs)) as pool:
        runs = {pool.submit(run, ids): (name, ids) for name, ids in batches(found)}
        for f in as_completed(runs):
            (name, ids), (code, ran, out) = runs[f], f.result()
            total += ran
            if code or ran != len(ids):
                failed.add(name)
                print(f"FAIL {name} ({ran} of {len(ids)} tests ran)\n{out}", flush=True)
    print(f"{total} of {sum(map(len, found.values()))} tests in {len(found)} classes, {time.time() - started:.0f} s, "
          + (f"failed: {', '.join(sorted(failed))}" if failed else "all passed"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
