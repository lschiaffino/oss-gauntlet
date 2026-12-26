"""Run the same tests as `python3 -m unittest discover -s tests`, one process per test class.

    python3 tests/parallel.py [-j N]

Every test works in its own temporary directory, so classes can run side by side. Most of the time goes to
waiting for `git` and fake `gh` processes: on an 8-core Mac the suite went from 79 s to under 30 s.
Exits 1 when a class fails, with its output, or when a class ran no tests.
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


def classes(suite):
    """{"test_oss.Suite": 13, ...}: how many tests discovery finds in each class."""
    found = {}
    for t in suite:
        if isinstance(t, unittest.TestSuite):
            for name, n in classes(t).items():
                found[name] = found.get(name, 0) + n
        else:
            name = f"{type(t).__module__}.{type(t).__qualname__}"
            if name.startswith("unittest.loader."):  # a module that failed to import
                sys.exit(f"could not load {t.id()}")
            found[name] = found.get(name, 0) + 1
    return found


def run(name):
    r = subprocess.run([sys.executable, "-m", "unittest", name], cwd=HERE, text=True, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT)
    ran = re.search(r"^Ran (\d+) test", r.stdout, re.M)
    return r.returncode, int(ran.group(1)) if ran else 0, r.stdout


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("-j", type=int, default=max(1, (os.cpu_count() or 2) - 2), help="processes (default: cores - 2)")
    jobs = p.parse_args().j
    found = classes(unittest.defaultTestLoader.discover(HERE))
    started, total, failed = time.time(), 0, []
    with ThreadPoolExecutor(max(1, jobs)) as pool:
        # the classes with more tests first, so a long one doesn't start last
        runs = {pool.submit(run, name): name for name in sorted(found, key=found.get, reverse=True)}
        for f in as_completed(runs):
            code, ran, out = f.result()
            total += ran
            if code or ran != found[runs[f]]:
                failed.append(runs[f])
                print(f"FAIL {runs[f]} ({ran} of {found[runs[f]]} tests ran)\n{out}", flush=True)
    print(f"{total} of {sum(found.values())} tests in {len(found)} classes, {time.time() - started:.0f} s, "
          + (f"failed: {', '.join(sorted(failed))}" if failed else "all passed"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
