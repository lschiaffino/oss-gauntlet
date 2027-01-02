"""oss - the ledger and publishing helper for oss-gauntlet.

  oss init [dir]          create a gauntlet home in dir (default: the current directory):
                          RULES.md and interests.yaml from the templates, an empty ledger,
                          contributions/, work/, reports/ and bin/oss linked to this script.
                          Never overwrites a file that already exists
  oss doctor              check the setup: gh signed in with the repo scope (delete_repo for
                          cleanup), git and claude on PATH, a valid ledger, RULES.md and
                          interests.yaml in the home (warning on a blocklist line a YAML reader
                          would cut or reject), the skill installed, the toolchains of the languages
                          we run (node, python3, go, cargo, php, ruby) on PATH, free disk space. Exits 1 on a failure
  oss status [--all] [--json]
                          list the contributions in flight, how many finished and the open-PR
                          budget (--all: the finished ones too; --json: every entry plus
                          open_prs and max_open, for scripts). A package an interrupted run left out of
                          the ledger shows its recorded gates, a suite cut off and the state of its clone
  oss sync                skip ready packages whose issue was taken, say so for one an interrupted
                          run left out of the ledger, refresh shipped PRs
                          (flagging new comments from people, requested changes, failing checks
                          and conflicts with the base branch, naming the files, and showing the
                          checks that are red on the base branch too, who
                          approved, the labels a person added since our last push and a PR branch
                          someone else pushed to or rebased; for one just merged, the commits other
                          people added to it), then clean up forks
  oss new <o/r#N> [slug]  start a package: contributions/<id>/ with meta.json (repo, issue, title,
                          base branch, clone path, branch fix/<N>-<slug>) and an empty
                          gauntlet.md, before gate 1. Refuses a closed or taken issue, a pull request
                          or a package that already exists; prints the clone and branch commands
  oss add <meta.json> [--red "why"]
                          register a package that passed the gauntlet (status: ready). One that was
                          skipped and never published (ex. while a claim waited for a maintainer)
                          comes back as ready. Refuses when the last suite in gauntlet.md failed and
                          no baseline after it clears every test it names; --red "why" explains
                          one that is fine
  oss show <id>           print a package: commits, diff stat, gauntlet, PR body
  oss ship <id> [--yes]   PUBLISH: fork, push and open the PR (or post the comment / follow-up).
                          Refuses when the clone is not on the package branch, has uncommitted
                          changes or a new commit by user@machine.local. Screenshots go in contributions/<id>/images/ and pr.md links
                          them as images/<file>: they are uploaded to a branch of their own on the
                          fork, never into the PR's diff
  oss ready <id> [--no-ci] [--yes]
                          mark a draft PR ready for review once its checks finished green
                          (repos like F3-Nation ask outside PRs to open as drafts until CI ran).
                          --no-ci: also when no check ran at all, for a repo that starts an
                          outside PR's CI only after it is ready; red or running checks still refuse
  oss reproduce <id> [--check] [--followup] <fix path>... -- <test command>
                          gate 1: put only the fix files back to the base branch, run the test
                          (must fail), restore them even when interrupted, run it again (must
                          pass) and append both results to gauntlet.md. Exits 1 unless it reproduces.
                          --check: a config-only fix proved by a command, not a test (said in
                          gauntlet.md); files the check leaves in the clone are removed.
                          --followup: put the fix files back to what the open PR already has (the
                          fork's branch) instead, to prove the tests of a review change
  oss baseline <id> [--runs N] <test>... -- <command>
                          run tests that fail on the package branch against the base in a
                          temporary git worktree (never a stash in the clone), N runs per test
                          (default 1; a test that fails some of them is flaky on the base too),
                          (`{}` in the command marks where the test goes, else it is appended),
                          and say which failures exist on the base too. A test that passes on the
                          base also runs alone on the branch: passing there too means it only fails
                          under the full run's load. Appends to gauntlet.md; exits 1 when a test
                          passes on the base and fails alone on the branch (the branch broke it)
                          For `go test`, when the branch changed only .go files, it runs in the clone
                          with -overlay instead: a worktree has another path and compiles everything
  oss suite <id> -- <command> [::: <command>]...
                          gate 2: run the suite in the clone (output in contributions/<id>/suite.log)
                          and recheck the issue every OSS_SUITE_RECHECK seconds while it runs;
                          stop the suite as soon as someone else opens a PR or claims the issue
                          (exit 3; no recheck for a follow-up of a PR of ours). Appends the command, exit code and output tail to gauntlet.md
                          and exits with the suite's code. A failure that comes from the machine
                          (Playwright's browsers not installed, an encoder ffmpeg lacks, tsc errors next to a dist/ older than
                          its src/ in a package the diff doesn't touch) is named with its fix, and a
                          failure on a busy machine says how high the load went
                          Commands separated by ::: run at the same time (test shards, lint, typecheck):
                          each one's exit code and output tail are recorded, and one failure fails the suite.
                          Says so when two or more vitest or jest parts have no --maxWorkers
  oss followup <id> [--red "why"]
                          mark a shipped PR's follow-up ready to ship: needs followup.md, the clone
                          clean on the PR branch and commits the fork's branch doesn't have yet.
                          Refuses a red suite like add, and takes --red "why" too
  oss skip <id> "reason"  drop a package and record why (one only `oss new` made is registered
                          straight as skipped)
  oss review <id> [--all] what people wrote on a shipped PR since our last push or ack: comments, reviews
                          and the open threads on the code, each with its file and line. --all: older ones too
  oss ack <id> ["note"]   the current follow-up flag of a shipped PR was read and needs nothing
                          (ex. a comment that asks for no change, a known red check): sync stops
                          flagging those comments and checks, shows the note instead, and flags
                          again on anything newer
  oss cleanup             delete forks of repos where nothing of ours is still open, except the
                          ones that hold the pictures of a PR
  oss cleanup --builds [--yes]
                          list cargo's target/ directories in the clones with nothing of ours in flight,
                          with their size; --yes deletes them. Never one git tracks, one cargo did not
                          mark as a cache, or one written in the last hour
  oss repos <o/r>... [-]  stars, last push, license, language of many repos in one query,
                          flagged against the repo rules (- reads more names from stdin)
  oss issue <o/r#N|id>    is the issue free? assignees, a "claimed" / "in progress" label, linked PRs, open PRs that mention it,
                          and claims ("I'm working on this", /take), offers ("happy to send
                          a PR", also in the issue itself) or a maintainer holding it for someone
                          ("@bob this one is yours first") in the last 30 days, issues or PRs
                          the maintainers say it waits on ("start after #12 merges") while
                          they are open, and our PRs
                          already merged or open in the repo (from the ledger). Given a package
                          id, checks the issue in contributions/<id>/meta.json (run it between
                          gates). Exits 1 when the issue is taken, or when the package's clone is
                          not on its branch, has uncommitted changes or a new commit by user@machine.local
  oss search [topic]... [--days N]
                          run the `good first issue` / `help wanted` searches of every topic in
                          interests.yaml (terms and seed repos), drop repos that fail the repo
                          rules, the blocklist, the 1-open-PR rule or the cooldown, and print
                          the deduplicated issues updated in the last N days (default 14). A burst of 4+
                          issues of one repo whose titles start alike prints as one line
  oss search --fresh [--days N]
                          ring 2: the same labels plus `contributions welcome`, `accepting prs`,
                          `status: accepting prs`, `good-first-issue` and `help-wanted`, in any
                          repo, issues created in the last N days
                          (default 3), the common and the rarer labels in one search each per
                          language we can run (up to 300 issues), same filters
  oss search --warm [--days N]
                          the same labels as --fresh in the repos that already merged a PR of ours (but none
                          today), updated in the last N days (default 30), same filters. Few calls: try it first.
                          Prints up to 8 lines per repo, newest issues first (--all: every one)
  oss search ... --check  also read each result (assignees, linked PRs, claims, offers in the
                          last 30 days, as `oss issue` does) and hide the ones someone else holds;
                          tag [maybe fixed] an issue a merged PR mentions or a comment calls done, and [fast] the repos where 3+ people opened outside PRs in the last 6 h
                          (OSS_FAST_MIN, OSS_FAST_HOURS): finish there quickly or pick another
  oss brake               the volume brake of RULES.md: closed-unmerged PRs in 7 days, merge rate
                          over 14 days, open PRs no person answered; then today's goal (10, or 5
                          with the brake on), PRs shipped today and the target of this run (max 3).
                          With the brake on it says when it lifts if nothing else trips it
  oss stats               shipped, merged, closed, skipped, merge rate and median time to merge
                          (fills in missing merge dates from GitHub and saves them)
  oss merged [--markdown | --list [N]]
                          the merged PRs, newest first (--markdown: a table for a README or a post;
                          --list: N bullets, one per repo, for a profile README;
                          --readme <file>: write them between <!-- oss merged --> markers)
  oss today [--exclude o/r]... [--goal N]
                          commits per repo and PRs the GitHub user made since local midnight
                          (contributionsCollection); excluded and private repos are listed but not
                          counted, PRs in an excluded repo or in one of the user's own
                          show as one line with how many, and PRs in private repos are left out. Names the counted
                          repos of the user whose default branch fails its CI
  oss blocklist [add <o/r> "reason"]
                          list the blocklist, or add a repo to it with today's date
                          (<owner>/* blocks every repo of an owner, for org-wide policies)
  oss notes <o/r> [add "text"]
                          what a run learned about working in that repo (how to start its test
                          database, which checks can't run here), kept in notes/<owner>__<name>.md.
                          add appends a dated entry ("-" reads it from stdin). `new` and `sync`
                          point to the notes when the repo comes up again. Keep passwords out
  oss policy <o/r>        fetch CONTRIBUTING, AI_POLICY, AGENTS.md, PR template, code of
                          conduct, README, AI policy and contributing pages anywhere in the repo
                          (docs sites), the pages of the repo CONTRIBUTING and AGENTS.md link
                          to, the agent skills about PRs, the workflows (and the
                          org's .github) and flag AI restrictions, a person's approval an agent
                          needs before a PR, traps for LLMs, descriptions that must be in the author's
                          own voice, actions that auto-close AI PRs, bans on co-author trailers,
                          claim-first rules, CLA and DCO
  oss <command> --help    print only the lines about that command; runs nothing

Environment:
  OSS_HOME       the gauntlet home (ledger.json, contributions/, work/). Default: the
                 current directory if it holds ledger.json, else the parent of bin/.
  OSS_GH_USER    the GitHub login that ships. Default: the login gh is signed in as.
  OSS_MAX_OPEN   how many PRs may wait for review at once. Default: 3.
  OSS_COOLDOWN_DAYS  days to wait before another PR in a repo where our last PR was not
                 merged. Default: 21.
  OSS_MIN_STARS / OSS_MAX_STARS  the star range `repos` accepts. Default: 200 / 60000.
  OSS_TODAY_EXCLUDE  comma-separated repos `today` never counts (ex. a repo that commits on its own).
  OSS_BOTS       extra comma-separated logins whose PR comments `sync` ignores (it already
                 ignores GitHub Apps, *-bot and common report bots like codecov and coderabbitai).
  OSS_TOOLCHAIN_DIRS  colon-separated dirs `doctor` looks in for a toolchain that is not on PATH.
                 Default: ~/.cargo/bin:~/go/bin:/usr/local/go/bin:/opt/homebrew/bin:/usr/local/bin
  OSS_DISK_LOW   free GB on the home's disk under which `doctor` warns. Default: 10.
  OSS_FORK_WAIT  seconds between the 10 looks for a new fork in `ship`. Default: 3.
  OSS_SEARCH_PAUSE  seconds between the starts of two calls to the search API in `search` (30 a minute). Default: 2.1.
  OSS_RETRY_WAIT seconds before `search` retries a call that failed on the network or a 5xx. Default: 5.
  OSS_RATE_WAIT  seconds `search` waits when GitHub answers with a rate limit, up to 3 times. Default: 20.
  OSS_MERGE_WAIT seconds before `sync` asks again, twice at most, whether a PR conflicts while GitHub
                 is still working it out. Default: 3.
  OSS_SUITE_RECHECK  seconds between issue rechecks while `suite` runs. Default: 300.
  OSS_SUITE_LOAD  load average per core above which a failed `suite` says the machine was busy. Default: 1.5.
"""
import base64
import copy
import fcntl
import json
import os
import posixpath
import re
import shlex
import shutil
import signal
import subprocess
import sys
import textwrap
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone


def home():
    if os.environ.get("OSS_HOME"):
        return os.path.abspath(os.environ["OSS_HOME"])
    if os.path.exists(os.path.join(os.getcwd(), "ledger.json")):
        return os.getcwd()
    # bin/oss of a home is a symlink to the CLI: the home is the folder above the path it was
    # called by (argv[0], not resolved), so `~/gauntlet/bin/oss status` works from anywhere
    return os.path.dirname(os.path.dirname(os.path.abspath(sys.argv[0])))


HOME = home()
PACKAGE = os.path.dirname(os.path.realpath(__file__))
CHECKOUT = os.path.dirname(PACKAGE)  # the repo, when running from a clone (not a pipx install)
LEDGER = os.path.join(HOME, "ledger.json")
MAX_OPEN = int(os.environ.get("OSS_MAX_OPEN", "3"))
COOLDOWN_DAYS = int(os.environ.get("OSS_COOLDOWN_DAYS", "21"))
ACTIVE = ("ready", "shipped", "followup-ready")
REQUIRED = {"pr": ("branch", "base", "clone", "title"), "comment": ("issue", "issue_url")}
_me = None


def sh(cmd, cwd=None, check=True, capture=True, input=None):
    r = subprocess.run(cmd, cwd=cwd, text=True, capture_output=capture, input=input)
    if check and r.returncode != 0:
        sys.exit(f"failed: {' '.join(cmd)}\n{r.stderr if capture else ''}")
    return r.stdout.strip() if capture else ""


def branch_clash(branch, names):
    """An existing branch that blocks pushing `branch`: git refs are files, so 'fix' and 'fix/1'
    can't both exist. Forks inherit every upstream branch, so a repo with a 'fix' branch rejects
    'fix/<issue>-...' (2026-12-21: yorickshan/html2canvas-pro)."""
    for name in names:
        if name != branch and (branch.startswith(name + "/") or name.startswith(branch + "/")):
            return name
    return None


def me(check=True):
    """The GitHub login that ships. With check=False, None when gh can't tell."""
    global _me
    if _me is None:
        _me = os.environ.get("OSS_GH_USER") or sh(["gh", "api", "user", "--jq", ".login"], check=check) or None
    return _me


_loaded = {"entries": []}  # the ledger as this process last read or wrote it


def read_ledger():
    if not os.path.exists(LEDGER):
        return {"entries": []}
    with open(LEDGER) as f:
        return json.load(f)


def load():
    global _loaded
    led = read_ledger()
    _loaded = copy.deepcopy(led)
    return led


def merge_ledger(led, base, disk):
    """Bring into led, in place, what another command wrote to disk since base was read. A field both
    changed keeps led's value: this command looked at it last."""
    before = {e["id"]: e for e in base["entries"]}
    ours = {e["id"]: e for e in led["entries"]}
    for theirs in disk["entries"]:
        old = before.get(theirs["id"], {})
        e = ours.get(theirs["id"])
        if e is None:
            if not old:  # added meanwhile; one we had and dropped stays dropped
                led["entries"].append(theirs)
            continue
        for k in {*old, *theirs}:
            if theirs.get(k) != old.get(k) and e.get(k) == old.get(k):
                if k in theirs:
                    e[k] = theirs[k]
                else:
                    e.pop(k, None)


def save(led):
    """Write the ledger in one step, keeping what other commands saved while this one ran."""
    global _loaded
    home = os.open(os.path.dirname(LEDGER), os.O_RDONLY)
    try:
        fcntl.flock(home, fcntl.LOCK_EX)  # one save at a time; closing the directory releases it
        disk = read_ledger()
        if disk != _loaded:
            merge_ledger(led, _loaded, disk)
        path = os.path.realpath(LEDGER)
        tmp = f"{path}.{os.getpid()}.tmp"
        try:
            with open(tmp, "w") as f:
                json.dump(led, f, indent=2, ensure_ascii=False)
                f.write("\n")
            os.replace(tmp, path)  # a reader sees the old ledger or the new one, never half of it
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
        _loaded = copy.deepcopy(led)
    finally:
        os.close(home)


def find(led, cid):
    for e in led["entries"]:
        if e["id"] == cid:
            return e
    sys.exit(f"no entry {cid}")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def open_prs(led):
    return [e for e in led["entries"] if e.get("status") in ("shipped", "followup-ready") and e.get("type") == "pr"]


def yaml_unquote(val):
    """A one-line YAML scalar as text: quotes taken off, \\" and \\\\ read back in a double-quoted one."""
    if len(val) > 1 and val[0] == val[-1] == '"':
        return re.sub(r"\\(.)", r"\1", val[1:-1])
    if len(val) > 1 and val[0] == val[-1] == "'":
        return val[1:-1].replace("''", "'")
    return val


def yaml_scalar(text):
    """text as a one-line YAML value: plain when a YAML parser reads it back unchanged, else double-quoted.

    A plain value can't hold ": " or end in ":" (it would read as a mapping), nor start with a
    character YAML gives a meaning to (a quote, a flow bracket, an anchor, a tag, a block marker).
    """
    plain = (text == text.strip() and ": " not in text and not text.endswith(":")
             and text[0] not in "-?:,[]{}#&*!|>'\"%@`" and text.lower() not in ("null", "true", "false", "~", "yes", "no"))
    if plain:
        return text
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def blocklist():
    """Repos in the blocklist of interests.yaml (or interests.json), as {repo: reason}.

    Reads only the `blocklist:` list of `- repo: owner/name` items, so no YAML library is needed.
    """
    jpath = os.path.join(HOME, "interests.json")
    if os.path.exists(jpath):
        with open(jpath) as f:
            return {b["repo"]: b.get("reason", "") for b in json.load(f).get("blocklist") or []}
    ypath = os.path.join(HOME, "interests.yaml")
    if not os.path.exists(ypath):
        return {}
    out, inside, cur = {}, False, None
    with open(ypath) as f:
        for raw in f:
            line = raw.split(" #", 1)[0].rstrip()
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            if not line[0].isspace():
                inside = line.startswith("blocklist:")
                continue
            if not inside:
                continue
            item = line.strip()
            if item.startswith("- "):
                item = item[2:].strip()
                cur = None
            key, _, val = item.partition(":")
            val = yaml_unquote(val.strip())
            if key.strip() == "repo":
                cur = val
                out[cur] = ""
            elif key.strip() == "reason" and cur:
                out[cur] = val
    return out


def cla_signed():
    """The CLAs the owner already signed: the `cla_signed:` list of interests.yaml (or interests.json), as
    `owner/name` or `owner/*` strings (one CLA often covers a whole org, like Uber's or Google's)."""
    jpath = os.path.join(HOME, "interests.json")
    if os.path.exists(jpath):
        with open(jpath) as f:
            return [str(x) for x in json.load(f).get("cla_signed") or []]
    ypath = os.path.join(HOME, "interests.yaml")
    if not os.path.exists(ypath):
        return []
    out, inside = [], False
    unquote = lambda v: v[1:-1] if len(v) > 1 and v[0] == v[-1] and v[0] in "\"'" else v
    with open(ypath) as f:
        for raw in f:
            line = raw.split(" #", 1)[0].rstrip()
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            if not line[0].isspace():
                key, _, val = line.partition(":")
                inside = key == "cla_signed"
                val = val.strip()
                if inside and val.startswith("[") and val.endswith("]"):  # cla_signed: [a/b, c/*]
                    out += [unquote(v.strip()) for v in val[1:-1].split(",") if v.strip()]
                continue
            if inside and line.strip().startswith("- "):
                out.append(unquote(line.strip()[2:].strip()))
    return out


def cla_signed_for(repo):
    """The cla_signed entry that covers repo (exact, or owner/*), or None."""
    covered = {entry.lower(): entry for entry in cla_signed()}
    repo = repo.lower()
    for key in (repo, repo.split("/", 1)[0] + "/*"):
        if key in covered:
            return covered[key]
    return None


def blocked_reason(repo, blocked):
    """The blocklist reason that covers repo, or None.

    blocked maps lowercased entries to reasons. An entry is a repo (`owner/name`) or a whole
    owner (`owner/*`), for orgs whose shared CONTRIBUTING or .github policy applies to every repo.
    """
    repo = repo.lower()
    for key in (repo, repo.split("/", 1)[0] + "/*"):
        if key in blocked:
            return blocked[key] or "no reason given"
    return None


def blocked_entries():
    """The blocklist as {lowercased entry: reason}, ready for blocked_reason()."""
    return {r.lower(): why for r, why in blocklist().items()}


def interests_problems():
    """Lines of interests.yaml's blocklist that a reader would not take as written, as messages.

    A plain value with ' #' loses the rest of the line (YAML reads a comment, and so does
    blocklist()); one with ': ' or a leading YAML indicator makes the file unreadable to a YAML
    library. A hand-edited entry is where these come from: `oss blocklist add` quotes its reasons.
    """
    ypath = os.path.join(HOME, "interests.yaml")
    if not os.path.exists(ypath) or os.path.exists(os.path.join(HOME, "interests.json")):
        return []
    out, inside = [], False
    with open(ypath) as f:
        for n, raw in enumerate(f, 1):
            line = raw.rstrip("\n")
            if line.strip() and not line[0].isspace() and not line.startswith("#"):
                inside = line.startswith("blocklist:")
                continue
            item = line.strip()
            if not inside or not item or item.startswith("#"):
                continue
            key, sep, val = (item[2:] if item.startswith("- ") else item).partition(":")
            val = val.strip()
            if not sep or not val or val[0] in "\"'":
                continue
            if " #" in val:
                out.append(f"interests.yaml:{n}: the {key.strip()} is cut at ' #' (read as a comment): "
                           "quote it or reword it")
            elif yaml_scalar(val) != val:
                out.append(f"interests.yaml:{n}: the {key.strip()} needs quotes, a YAML parser can't read it "
                           f"as written: {key.strip()}: {yaml_scalar(val)}")
    return out


def blocklist_add(repo, reason):
    """Append a blocklist entry with today's date to interests.json or interests.yaml."""
    if not re.fullmatch(r"[\w.-]+/([\w.-]+|\*)", repo):
        sys.exit(f"not a repo: {repo} (expected owner/name, or owner/* for a whole owner)")
    if not reason.strip():
        sys.exit("a reason is required: oss blocklist add <owner/name> \"reason\"")
    if repo.lower() in {r.lower() for r in blocklist()}:
        sys.exit(f"{repo} is already in the blocklist")
    today = datetime.now().strftime("%Y-%m-%d")
    jpath, ypath = os.path.join(HOME, "interests.json"), os.path.join(HOME, "interests.yaml")
    if os.path.exists(jpath):
        with open(jpath) as f:
            data = json.load(f)
        data.setdefault("blocklist", []).append({"repo": repo, "since": today, "reason": reason})
        with open(jpath, "w") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.write("\n")
        return jpath
    if " #" in reason or "\n" in reason:
        sys.exit("the reason can't hold a newline or ' #' (a YAML comment): reword it")
    lines = open(ypath).read().splitlines() if os.path.exists(ypath) else []
    entry = [f"  - repo: {repo}", f"    since: {today}", f"    reason: {yaml_scalar(reason)}"]
    start = next((i for i, l in enumerate(lines) if l.startswith("blocklist:")), None)
    if start is None:
        lines += ([""] if lines and lines[-1].strip() else []) + ["blocklist:"] + entry
    else:
        if lines[start].split("#", 1)[0].strip() != "blocklist:":  # `blocklist: []`
            lines[start] = "blocklist:"
        end = start + 1
        while end < len(lines) and (not lines[end].strip() or lines[end][0].isspace()):
            end += 1
        while end > start + 1 and not lines[end - 1].strip():  # keep the blank lines before the next key
            end -= 1
        lines[end:end] = entry
    with open(ypath, "w") as f:
        f.write("\n".join(lines) + "\n")
    return ypath


def cmd_blocklist(args):
    if not args:
        for repo, reason in sorted(blocklist().items(), key=lambda x: x[0].lower()):
            print(f"{repo:40} {reason}")
        return
    if args[0] != "add" or len(args) != 3:
        sys.exit("usage: oss blocklist [add <owner/name> \"reason\"]")
    path = blocklist_add(args[1], args[2])
    print(f"{args[1]} added to the blocklist in {os.path.basename(path)}")


def notes_path(repo):
    """The notes file of owner/name. GitHub names ignore case, so an existing file in another case wins."""
    name = repo.replace("/", "__") + ".md"
    folder = os.path.join(HOME, "notes")
    for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if f.lower() == name.lower():
            return os.path.join(folder, f)
    return os.path.join(folder, name)


def cmd_notes(args):
    if not args or not re.fullmatch(r"[\w.-]+/[\w.-]+", args[0]) or \
            not (len(args) == 1 or (len(args) == 3 and args[1] == "add")):
        sys.exit('usage: oss notes <owner/name> [add "text" | add -]')
    repo, path = args[0], notes_path(args[0])
    if len(args) == 1:
        if not os.path.exists(path):
            sys.exit(f"no notes on {repo}")
        with open(path) as f:
            print(f.read().rstrip())
        return
    text = (sys.stdin.read() if args[2] == "-" else args[2]).strip()
    if not text:
        sys.exit("empty note")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fresh = not os.path.exists(path)
    with open(path, "a") as f:
        f.write((f"# {repo}\n" if fresh else "") + f"\n## {datetime.now().strftime('%Y-%m-%d')}\n\n{text}\n")
    print(f"noted in notes/{os.path.basename(path)}")


ISSUE_QUERY = """query($owner: String!, $name: String!, $number: Int!) {
  repository(owner: $owner, name: $name) {
    issue(number: $number) {
      state
      assignees(first: 20) { nodes { login } }
      closedByPullRequestsReferences(first: 20, includeClosedPrs: false) {
        nodes { url state author { login } }
      }
      timelineItems(itemTypes: [CROSS_REFERENCED_EVENT], last: 100) {
        nodes { ... on CrossReferencedEvent { willCloseTarget source { ... on PullRequest { url state author { login } } } } }
      }
    }
  }
}"""


def issue_number(e):
    if e.get("issue"):
        return int(e["issue"])
    m = re.search(r"/issues/(\d+)", e.get("issue_url") or "")
    return int(m.group(1)) if m else None


def issue_blocker(e):
    """Why the issue of e is no longer ours to take, or None.

    Returns ("error", message) when GitHub could not be read, so callers can fail safe;
    otherwise (None, reason) with reason None when the issue is still open, unassigned and
    has no open linked PR by someone else. Our own PRs never count as blockers.
    """
    number = issue_number(e)
    if not number or "/" not in e.get("repo", ""):
        return None, None
    owner, name = e["repo"].split("/", 1)
    r = subprocess.run(["gh", "api", "graphql", "-F", f"owner={owner}", "-F", f"name={name}",
                        "-F", f"number={number}", "-f", f"query={ISSUE_QUERY}"], text=True, capture_output=True)
    try:
        issue = json.loads(r.stdout)["data"]["repository"]["issue"] if r.returncode == 0 else None
    except (ValueError, KeyError, TypeError):
        issue = None
    if not issue:
        return "error", f"could not read {e['repo']}#{number}"
    login = (me(check=False) or "").lower()
    if issue.get("state") != "OPEN":
        return None, f"issue {e['repo']}#{number} is closed"
    others = [a["login"] for a in issue["assignees"]["nodes"] if (a.get("login") or "").lower() != login]
    if others:
        return None, f"issue {e['repo']}#{number} is assigned to {', '.join(others)}"
    prs = list(issue["closedByPullRequestsReferences"]["nodes"])
    prs += [n["source"] for n in issue["timelineItems"]["nodes"] if n and n.get("willCloseTarget") and n.get("source")]
    for pr in prs:
        author = ((pr.get("author") or {}).get("login") or "").lower()
        if pr.get("state") == "OPEN" and pr.get("url") != e.get("pr_url") and (not login or author != login):
            return None, f"issue {e['repo']}#{number} has a linked PR: {pr['url']}"
    return None, None


def cooldown_until(led, repo):
    """When we may open the next PR in repo, or None if nothing holds us back.

    The cooldown starts at our last PR there and is lifted once that PR was merged.
    """
    prs = [e for e in led["entries"] if e.get("repo") == repo and e.get("type") == "pr" and e.get("shipped_at")]
    if not prs:
        return None
    last = max(prs, key=lambda e: datetime.fromisoformat(e["shipped_at"].replace("Z", "+00:00")))
    if last.get("status") == "merged":
        return None
    until = datetime.fromisoformat(last["shipped_at"].replace("Z", "+00:00")) + timedelta(days=COOLDOWN_DAYS)
    return until if until > datetime.now(timezone.utc) else None


def unregistered_packages(led):
    """Package dirs under contributions/ that no ledger entry points to: work an interrupted run left."""
    root = os.path.join(HOME, "contributions")
    if not os.path.isdir(root):
        return []
    known = {e["id"] for e in led["entries"]} | {os.path.basename(e.get("dir") or "") for e in led["entries"]}
    found = []
    for name in sorted(os.listdir(root)):
        d = os.path.join(root, name)
        if name in known or name.startswith(".") or not os.path.isdir(d):
            continue
        found.append({"id": name, "files": sorted(f for f in os.listdir(d) if not f.startswith("."))})
    return found


def package_progress(cid):
    """Where an interrupted package stands, as short notes: the gates with a heading in gauntlet.md, a suite
    without a result, and what is wrong with the clone. On 2026-12-27 a reboot stopped a run in the middle of a
    suite, and the next one had to open every file to learn which gates were left."""
    d = os.path.join(HOME, "contributions", cid)
    gauntlet, log = os.path.join(d, "gauntlet.md"), os.path.join(d, "suite.log")
    text = ""
    if os.path.exists(gauntlet):
        with open(gauntlet, errors="replace") as f:
            text = f.read()
    gates = sorted(set(re.findall(r"^## Gate (\d)\b", text, re.M)))
    notes = [f"gates recorded: {', '.join(gates)}" if gates else "no gate recorded"]
    # `suite` writes its result to gauntlet.md after the log is closed, so a newer log has no result yet
    if os.path.exists(log) and (not text or os.path.getmtime(log) > os.path.getmtime(gauntlet)):
        notes.append("a suite started and left no result (cut off, or still running)")
    try:
        problem = clone_problem(package_meta(cid) or {})
    except ValueError:
        problem = "meta.json is not valid JSON"
    return notes + ([problem] if problem else [])


FINISHED = ("merged", "closed", "skipped", "dropped")


def cmd_status(led, as_json=False, everything=False):
    loose = unregistered_packages(led)
    if as_json:
        json.dump({"open_prs": len(open_prs(led)), "max_open": MAX_OPEN, "entries": led["entries"],
                   "unregistered": loose}, sys.stdout, indent=2, ensure_ascii=False)
        print()
        return
    if not led["entries"]:
        print("ledger is empty")
    done = {}
    for e in led["entries"]:
        if e["status"] in FINISHED and not everything:
            done[e["status"]] = done.get(e["status"], 0) + 1
        else:
            print(f"{e['status']:15} {e['id']:45} {e.get('pr_url') or e.get('issue_url', '')}")
    if done:
        print("finished: " + ", ".join(f"{done[s]} {s}" for s in FINISHED if s in done) + " (--all lists them)")
    print(f"\nopen PRs: {len(open_prs(led))}/{MAX_OPEN}")
    if loose:
        print("\nnot in the ledger (an interrupted run? finish its gauntlet and `oss add` it, or remove the dir):")
        for p in loose:
            print(f"  contributions/{p['id']}: {', '.join(p['files']) or 'empty'}")
            if p["files"]:
                print(f"    {'; '.join(package_progress(p['id']))}")


def slugify(text, words=5):
    parts = re.findall(r"[a-z0-9]+", text.lower())
    return "-".join(parts[:words]) or "change"


def cmd_new(ref, slug=None):
    owner, name, number = parse_issue_ref(ref)
    r = subprocess.run(["gh", "api", f"repos/{owner}/{name}/issues/{number}"], text=True, capture_output=True)
    try:
        issue = json.loads(r.stdout)
        title = issue["title"]
    except (ValueError, KeyError, TypeError):
        sys.exit(f"could not read {owner}/{name}#{number}: {(r.stderr or r.stdout).strip()}")
    if "pull_request" in issue:
        sys.exit(f"{owner}/{name}#{number} is a pull request, not an issue")
    if issue.get("state") != "open":
        sys.exit(f"{owner}/{name}#{number} is {issue.get('state')}")
    # Unreadable (None) is not taken: the gates check the issue again.
    taken = issue_blockers(ref)
    if taken:
        sys.exit(f"{owner}/{name}#{number} is taken: {'; '.join(taken)}")
    r = subprocess.run(["gh", "api", f"repos/{owner}/{name}", "--jq", ".default_branch"], text=True, capture_output=True)
    base = r.stdout.strip()
    if r.returncode != 0 or not base:
        sys.exit(f"could not read the default branch of {owner}/{name}: {r.stderr.strip()}")
    cid = f"{datetime.now().strftime('%Y%m%d')}-{owner}-{name}-{number}"
    pkg = os.path.join(HOME, "contributions", cid)
    if os.path.exists(pkg):
        sys.exit(f"{pkg} already exists")
    branch = f"fix/{number}-{slugify(slug or title)}"
    clone = f"work/{owner}__{name}"
    meta = {"id": cid, "type": "pr", "repo": f"{owner}/{name}", "issue": number,
            "issue_url": issue.get("html_url") or f"https://github.com/{owner}/{name}/issues/{number}",
            "branch": branch, "base": base, "clone": clone, "title": title, "needs_cla": False, "score": None}
    os.makedirs(pkg)
    with open(os.path.join(pkg, "meta.json"), "w") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")
    with open(os.path.join(pkg, "gauntlet.md"), "w") as f:
        f.write(f"# Gauntlet: {owner}/{name}#{number}\n\n{title}\n{meta['issue_url']}\n")
    print(f"created contributions/{cid}/ (meta.json, gauntlet.md); fill in the score and the title of the PR")
    if os.path.exists(notes_path(f"{owner}/{name}")):
        print(f"  earlier runs left notes: oss notes {owner}/{name}")
    if os.path.isdir(os.path.join(HOME, clone)):
        print(f"  git -C {clone} fetch origin && git -C {clone} checkout -b {branch} origin/{base}")
    else:
        print(f"  cd work && gh repo clone {owner}/{name} {owner}__{name} -- --depth 50")
        print(f"  git -C {clone} checkout -b {branch} origin/{base}")


def cmd_add(led, path, red=None):
    with open(path) as f:
        m = json.load(f)
    missing = [k for k in ("id", "type", "repo") if not m.get(k)]
    if missing:
        sys.exit(f"meta.json is missing {', '.join(missing)}")
    if m["type"] not in REQUIRED:
        sys.exit(f"meta.json has type '{m['type']}': expected {' or '.join(REQUIRED)}")
    missing = [k for k in REQUIRED[m["type"]] if not m.get(k)]
    if missing:
        sys.exit(f"meta.json of a {m['type']} is missing {', '.join(missing)}")
    if "score" in m and not isinstance(m["score"], (int, float)):
        sys.exit("meta.json has no score: write the candidate's score from the report table (`oss new` leaves it empty)")
    old = next((e for e in led["entries"] if e["id"] == m["id"]), None)
    if old and (old.get("status") != "skipped" or old.get("pr_url")):
        sys.exit(f"{m['id']} is already in the ledger")
    stop_on_red_suite(os.path.dirname(os.path.abspath(path)), red)
    m.update(status="ready", created_at=now(), dir=os.path.relpath(os.path.dirname(os.path.abspath(path)), HOME))
    signed = m.get("needs_cla") and cla_signed_for(m["repo"])
    if signed:
        m.update(needs_cla=False, cla_signed=signed)
    if old:  # 2026-12-31: apache/iceberg-go#3062 was skipped until a maintainer assigned it to us
        reason = old.get("skip_reason")
        old.clear()
        old.update(m)
    else:
        led["entries"].append(m)
    save(led)
    print(f"registered {m['id']} (ready)" + (f", it was skipped: {reason}" if old else ""))
    if signed:
        print(f"the CLA is already signed ({signed} in cla_signed): needs_cla cleared, the package can ship")


def gauntlet_outline(text):
    """The gates of a gauntlet.md and their results, without the test output under them."""
    return "\n".join(line for line in text.splitlines() if line.startswith(("## ", "Result: ")))


def cmd_show(led, cid, brief=False):
    e = find(led, cid)
    d = os.path.join(HOME, e["dir"])
    print(f"# {e['id']}  [{e['status']}]  {e.get('issue_url', '')}\n")
    if e["type"] == "pr" and e.get("clone") and os.path.isdir(os.path.join(HOME, e["clone"])):
        clone = os.path.join(HOME, e["clone"])
        print(sh(["git", "log", "--oneline", f"origin/{e['base']}..{e['branch']}"], cwd=clone))
        print(sh(["git", "diff", "--stat", f"origin/{e['base']}...{e['branch']}"], cwd=clone), "\n")
    for name in ("gauntlet.md", "pr.md", "comment.md", "followup.md"):
        p = os.path.join(d, name)
        if os.path.exists(p):
            with open(p) as f:
                text = f.read()
            if brief and name == "gauntlet.md":
                print(f"----- {name} (results; all of it: oss show {cid}) -----\n{gauntlet_outline(text)}\n")
            else:
                print(f"----- {name} -----\n{text}\n")


def my_fork(repo):
    """The fork of repo (owner/name) that belongs to the shipping user, or None."""
    r = subprocess.run(["gh", "api", f"repos/{repo}/forks", "--paginate", "--jq",
                        f'.[] | select(.owner.login=="{me()}") | .full_name'], text=True, capture_output=True)
    lines = r.stdout.strip().splitlines()
    return lines[0] if r.returncode == 0 and lines else None


def ensure_fork(e, clone):
    sh(["gh", "repo", "fork", e["repo"], "--clone=false"], check=False)
    fork = None
    for _ in range(10):
        fork = my_fork(e["repo"])
        if fork:
            break
        time.sleep(float(os.environ.get("OSS_FORK_WAIT", "3")))
    if not fork:
        sys.exit("could not find the fork")
    remotes = sh(["git", "remote"], cwd=clone).split()
    url = f"https://github.com/{fork}.git"
    if "fork" in remotes:
        sh(["git", "remote", "set-url", "fork", url], cwd=clone)
    else:
        sh(["git", "remote", "add", "fork", url], cwd=clone)
    return fork


def confirm(msg, yes):
    if yes:
        return
    if input(f"{msg} [y/N] ").strip().lower() != "y":
        sys.exit("cancelled")


def clone_problem(e):
    """Why the clone of a PR package is not safe to publish from, or None. On 2026-12-20 a repo's own test
    target checked out the base branch; stopping it left HEAD detached on main, the suite then tested main
    instead of the fix and an amend landed on the wrong commit. So: the clone exists, HEAD is the package
    branch and no tracked file has uncommitted changes (untracked build output is fine)."""
    if e.get("type") != "pr" or not e.get("clone") or not e.get("branch"):
        return None
    clone = os.path.join(HOME, e["clone"])
    if not os.path.isdir(clone):
        return f"the clone {e['clone']} is missing"
    r = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=clone, text=True, capture_output=True)
    if r.returncode != 0:
        return f"{e['clone']} is not a git checkout"
    head = r.stdout.strip()
    if head != e["branch"]:
        where = "a detached HEAD" if head == "HEAD" else f"branch {head}"
        return f"{e['clone']} is on {where}, not the package branch {e['branch']}"
    r = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=clone, text=True,
                       capture_output=True)
    changed = [line[3:] for line in r.stdout.splitlines() if line.strip()]
    if r.returncode != 0:
        return f"could not read the status of {e['clone']}"
    if changed:
        more = f" and {len(changed) - 1} more" if len(changed) > 1 else ""
        return f"{e['clone']} has uncommitted changes: {changed[0]}{more}"
    return None


MACHINE_DOMAIN = re.compile(r"(\.(local|lan|localdomain|home|\(none\))|^localhost)$", re.I)


def author_problem(e):
    """Why the unpublished commits of a PR package carry an address no one chose, or None. A clone without user.email
    makes git commit as user@machine-name: theBigGavin/marketingdashboard#23 was opened on 2026-12-27 with a commit
    by someone@Some-Mac.local, public for good. Only commits no remote has count: the rest can't be taken back."""
    if e.get("type") != "pr" or not e.get("clone"):
        return None
    clone = os.path.join(HOME, e["clone"])
    r = subprocess.run(["git", "log", "--format=%h%x09%ae%x09%ce", "HEAD", "--not", "--remotes"], cwd=clone, text=True,
                       capture_output=True)
    for line in r.stdout.splitlines() if r.returncode == 0 else []:
        sha, *emails = line.split("\t")
        for email in emails:
            if MACHINE_DOMAIN.search(email.rpartition("@")[2]):
                return (f"commit {sha} is by {email}, the name of this machine: set user.name and user.email in "
                        f"{e['clone']}, then git commit --amend --reset-author --no-edit (rebase for an older commit)")
    return None


def fork_commits_missing(clone, branch):
    """Commits on the fork's copy of the PR branch that the clone doesn't have, as 'sha author: subject'.
    A maintainer can push to an outside PR's branch; pushing a follow-up on top fails as a non-fast-forward
    (2026-12-21: msoedov merged main into agentic_security#553 himself while we did the same locally).
    Empty when the fetch fails: the push then reports the real problem."""
    r = subprocess.run(["git", "fetch", "-q", "fork", branch], cwd=clone, text=True, capture_output=True)
    if r.returncode != 0:
        return []
    r = subprocess.run(["git", "log", "--format=%h %an: %s", "HEAD..FETCH_HEAD"], cwd=clone, text=True,
                       capture_output=True)
    return [line for line in r.stdout.splitlines() if line.strip()] if r.returncode == 0 else []


def body_images(d):
    """The files of images/ that pr.md links, as written there. Exits when one of them doesn't exist: the PR
    would open with a broken picture."""
    path = os.path.join(d, "pr.md")
    if not os.path.exists(path):
        return []
    with open(path) as f:
        names = list(dict.fromkeys(re.findall(r"""(?:\]\(|src=["'])(images/[\w.-]+)""", f.read())))
    missing = [n for n in names if not os.path.isfile(os.path.join(d, n))]
    if missing:
        sys.exit(f"pr.md links {', '.join(missing)}, not in {os.path.relpath(d, HOME)}: nothing was published")
    return names


def upload_images(e, d, fork, names):
    """Put the pictures pr.md links on the fork and point pr.md at them. gh can't attach a file to a PR, and
    some repos close a UI change without screenshots (2026-12-26: ONEARMY/community-platform). They go in a
    commit without parents on a branch of their own, so the PR's diff never has them, and the links carry
    the commit's sha."""
    def post(what, payload):
        r = subprocess.run(["gh", "api", f"repos/{fork}/git/{what}", "--input", "-", "--jq", ".sha // .object.sha"],
                           input=json.dumps(payload), text=True, capture_output=True)
        if r.returncode != 0:
            sys.exit(f"could not upload the images of {e['id']} to {fork}: {r.stderr.strip()[:200]}")
        return r.stdout.strip()

    tree = []
    for name in names:
        with open(os.path.join(d, name), "rb") as f:
            data = base64.b64encode(f.read()).decode()
        blob = post("blobs", {"content": data, "encoding": "base64"})
        tree.append({"path": os.path.basename(name), "mode": "100644", "type": "blob", "sha": blob})
    commit = post("commits", {"message": f"Screenshots for the PR from {e['branch']}", "parents": [],
                              "tree": post("trees", {"tree": tree})})
    post("refs", {"ref": f"refs/heads/pr-images-{commit[:7]}", "sha": commit})
    path = os.path.join(d, "pr.md")
    with open(path) as f:
        body = f.read()
    base = f"https://raw.githubusercontent.com/{fork}/{commit}/"
    body = re.sub(r"""(\]\(|src=["'])images/([\w.-]+)""", lambda m: m[1] + base + m[2], body)
    with open(path, "w") as f:
        f.write(body)
    print(f"uploaded {len(names)} image(s) to {fork}")


def cmd_ship(led, cid, yes):
    e = find(led, cid)
    d = os.path.join(HOME, e["dir"])
    clone = os.path.join(HOME, e["clone"]) if e.get("clone") else None
    if e["status"] not in ("ready", "followup-ready"):
        sys.exit(f"{cid} is '{e['status']}', nothing to publish")
    if not os.path.exists(os.path.join(d, "gauntlet.md")):
        sys.exit("gauntlet.md is missing: nothing ships without the gate evidence")
    why = blocked_reason(e["repo"], blocked_entries())
    if e["status"] == "ready" and why:
        sys.exit(f"{e['repo']} is in the blocklist: {why}")
    if e["status"] == "ready" and e["type"] == "pr":
        if len(open_prs(led)) >= MAX_OPEN:
            sys.exit(f"{MAX_OPEN} PRs are already waiting for review; wait before opening another")
        same = [x for x in open_prs(led) if x["repo"] == e["repo"]]
        if same:
            sys.exit(f"a PR is already open in {e['repo']}: {same[0].get('pr_url')}")
        until = cooldown_until(led, e["repo"])
        if until:
            sys.exit(f"{e['repo']} is in cooldown until {until.date()}: our last PR there was not merged")
    if e["status"] == "ready":
        err, reason = issue_blocker(e)
        if err:
            print(f"WARNING: {reason}; shipping without the issue recheck")
        elif reason:
            sys.exit(f"{reason}: not publishing (oss skip {cid} \"...\" to drop it)")
    problem = clone_problem(e)
    if problem:
        sys.exit(f"{problem}: not publishing (check out {e['branch']} and commit or stash first)")
    problem = author_problem(e)
    if problem:
        sys.exit(f"not publishing: {problem}")
    if e.get("needs_cla"):
        signed = cla_signed_for(e["repo"])
        print(f"NOTE: the CLA is already signed ({signed} in cla_signed)." if signed
              else "NOTE: this repo asks for a CLA. Sign it on the PR.")
    cmd_show(led, cid, brief=yes)

    if e["status"] == "followup-ready":
        confirm(f"Push the changes and reply on {e['pr_url']}?", yes)
        theirs = fork_commits_missing(clone, e["branch"])
        if theirs:
            sys.exit(f"the PR branch on the fork has {len(theirs)} commit(s) the clone doesn't: "
                     + "; ".join(theirs[:3])
                     + f". Someone (often the maintainer, with 'allow edits') pushed to it. Fetch fork "
                     f"{e['branch']}, read what changed (it may already do what the follow-up does), build "
                     f"on top of it and rerun the gauntlet; nothing was pushed or posted")
        sh(["git", "push", "fork", e["branch"]], cwd=clone, capture=False)
        sync_pr_body(e, d)
        sh(["gh", "pr", "comment", e["pr_url"], "--body-file", os.path.join(d, "followup.md")])
        os.rename(os.path.join(d, "followup.md"), os.path.join(d, f"followup-{int(time.time())}.md"))
        e.update(status="shipped", last_push=now())
    elif e["type"] == "comment":
        confirm(f"Post the proposal on {e['issue_url']}?", yes)
        url = sh(["gh", "issue", "comment", str(e["issue"]), "-R", e["repo"], "--body-file", os.path.join(d, "comment.md")])
        e.update(status="commented", comment_url=url, shipped_at=now())
    else:
        images = body_images(d)
        confirm(f"Fork, push '{e['branch']}' and open a PR on {e['repo']}?", yes)
        fork = ensure_fork(e, clone)
        names = sh(["gh", "api", f"repos/{fork}/branches", "--paginate", "--jq", ".[].name"], check=False).split()
        clash = branch_clash(e["branch"], names)
        if clash:
            sys.exit(f"the fork {fork} has a branch '{clash}', so git can't create '{e['branch']}' next to it "
                     f"(directory file conflict): rename the branch in the clone and in meta.json and the ledger, "
                     f"for example to '{e['branch'].replace('/', '-')}'")
        sh(["git", "push", "-u", "fork", e["branch"]], cwd=clone, capture=False)
        if images:
            upload_images(e, d, fork, images)
        # Some repos (F3-Nation/f3-nation) ask outside PRs to open as drafts until the bots ran.
        draft = ["--draft"] if e.get("draft") else []
        url = sh(["gh", "pr", "create", "-R", e["repo"], "--head", f"{fork.split('/')[0]}:{e['branch']}",
                  "--base", e["base"], "--title", e["title"], "--body-file", os.path.join(d, "pr.md")] + draft)
        e.update(status="shipped", pr_url=url, shipped_at=now(), last_push=now())
    save(led)
    print(f"\ndone: {e.get('pr_url') or e.get('comment_url')}")


def sync_pr_body(e, d):
    """On a follow-up, put pr.md back on the PR when the run edited it (2026-12-25: neomjs/neo#24932 bumped
    its `size-guard-growth:` line, which the repo's CI reads from the PR body, and the PR kept the old one)."""
    path = os.path.join(d, "pr.md")
    if not os.path.exists(path):
        return
    with open(path) as f:
        want = f.read()
    r = subprocess.run(["gh", "pr", "view", e["pr_url"], "--json", "body", "--jq", ".body"], text=True,
                       capture_output=True)
    if r.returncode != 0:
        print(f"NOTE: could not read the PR body ({r.stderr.strip()[:200]}); left it as it is")
        return
    norm = lambda t: t.replace("\r\n", "\n").strip()
    live = norm(r.stdout)
    blocks = [m[0] for m in BOT_BLOCK_RX.finditer(live)]
    want = norm(BOT_BLOCK_RX.sub("", norm(want)))
    if norm(BOT_BLOCK_RX.sub("", live)) == want:
        return
    editor, bot = body_editor(e["pr_url"])
    if bot and not blocks:  # its text is somewhere in ours, and we can't tell where
        editor = bot
    if editor is None:
        print("NOTE: could not read who edited the PR body last; left it as it is")
        return
    if editor.lower() != me().lower():
        print(f"NOTE: {editor} edited the PR body on GitHub, so {e['dir']}/pr.md did not replace it. Copy the text "
              f"from the PR into pr.md, add our changes there and run "
              f"gh pr edit {e['pr_url']} --body-file {path}")
        return
    sh(["gh", "pr", "edit", e["pr_url"], "--body-file", "-"], input="\n\n".join([want, *blocks]) + "\n")
    print(f"PR body updated from {e['dir']}/pr.md" + (", with the block a bot added to it" if blocks else ""))


# The summary CodeRabbit writes into the PR body, between comments of its own.
BOT_BLOCK_RX = re.compile(r"<!-- This is an auto-generated comment: (?P<what>[^\n]*?) -->.*?"
                          r"<!-- end of auto-generated comment: (?P=what) -->", re.S)


def body_editor(url):
    """(the last person who edited a PR's body, or its author; the bot that edited it after them, or None).
    2026-12-30: a follow-up put an old pr.md over a paragraph the maintainer of
    fluent/fluent-plugin-prometheus#292 had added. (None, None) when GitHub can't say."""
    m = re.match(r"https://github\.com/([^/]+)/([^/]+)/pull/(\d+)", url)
    if not m:
        return None, None
    r = subprocess.run(["gh", "api", "graphql", "-f",
                        f'query={{repository(owner:"{m[1]}",name:"{m[2]}"){{pullRequest(number:{m[3]})'
                        "{author{login} userContentEdits(first:50){nodes{editor{__typename login}}}}}}",
                        "--jq", '.data.repository.pullRequest as $p | [$p.userContentEdits.nodes[] | .editor // '
                        '{login: "ghost"}] as $e | ([$e[] | select(.__typename != "Bot") | .login][0] // '
                        '$p.author.login), ($e[0] // empty | select(.__typename == "Bot") | .login)'],
                       text=True, capture_output=True)
    names = r.stdout.split() if r.returncode == 0 else []
    return (names + [None, None])[0], (names + [None, None])[1]


def pending_checks(rollup):
    """Names of the checks in a PR's statusCheckRollup that haven't finished yet."""
    out = []
    for c in rollup or []:
        if c.get("status") in ("QUEUED", "IN_PROGRESS", "PENDING", "WAITING", "REQUESTED") \
                or c.get("state") in ("PENDING", "EXPECTED"):
            out.append(c.get("name") or c.get("context"))
    return out


def cmd_ready(led, cid, yes, no_ci=False):
    """Mark a draft PR ready for review, but only once its CI finished green (no_ci: or never started)."""
    e = find(led, cid)
    if e.get("status") != "shipped" or not e.get("pr_url"):
        sys.exit(f"{cid} is '{e.get('status')}', not an open PR")
    pr = json.loads(sh(["gh", "pr", "view", e["pr_url"], "--json", "isDraft,state,statusCheckRollup"]))
    if pr.get("state") != "OPEN":
        sys.exit(f"{e['pr_url']} is {pr.get('state', '?').lower()}")
    if not pr.get("isDraft"):
        sys.exit(f"{e['pr_url']} is not a draft: nothing to do")
    red = failing_checks(pr.get("statusCheckRollup"))
    if red:
        sys.exit(f"checks failing: {', '.join(red)}. Fix them before asking for review")
    running = pending_checks(pr.get("statusCheckRollup"))
    if running:
        sys.exit(f"checks still running: {', '.join(running)}")
    if not pr.get("statusCheckRollup") and not no_ci:
        sys.exit("no checks ran yet (the first CI run of an outside PR may wait for a maintainer to approve it). "
                 "If the repo's docs say CI starts after the PR is ready, use --no-ci")
    confirm(f"Mark {e['pr_url']} ready for review?", yes)
    sh(["gh", "pr", "ready", e["pr_url"]])
    e.update(ready_at=now())
    save(led)
    print(f"ready for review: {e['pr_url']}")


def recheck_ready(led):
    """Skip ready packages whose issue was closed, assigned or got a linked PR meanwhile."""
    for e in led["entries"]:
        if e.get("status") != "ready":
            continue
        err, reason = issue_blocker(e)
        if err:
            print(f"{reason}; {e['id']} stays ready")
        elif reason:
            e.update(status="skipped", skip_reason=f"recheck: {reason}", skipped_at=now())
            print(f"skipped    {e['id']}: {reason}")


# Apps whose comments are reports, not review: gh drops the [bot] suffix from their logins.
BOTS = {"github-actions", "codecov", "coderabbitai", "bundlemon", "dependabot", "renovate", "vercel",
        "netlify", "changeset-bot", "sonarqubecloud", "sonarcloud", "socket-security", "pkg-pr-new",
        "codspeed-hq", "deepsource-io", "gemini-code-assist", "sourcery-ai", "copilot-pull-request-reviewer",
        "allcontributors", "cloudflare-workers-and-pages", "github-advanced-security", "codacy-production",
        "qodo-code-review"}


def is_bot(login):
    """A comment author whose comments don't need an answer. OSS_BOTS adds logins (comma-separated)."""
    if not login:
        return False
    extra = {b.strip().lower() for b in os.environ.get("OSS_BOTS", "").split(",") if b.strip()}
    login = login.lower()
    return login.endswith("[bot]") or login.endswith("-bot") or login in BOTS or login in extra


AUTHORS_QUERY = """query($url: URI!) {
  resource(url: $url) {
    ... on PullRequest {
      comments(last: 100) { nodes { author { __typename login } } }
      reviews(last: 100) { nodes { author { __typename login } } }
    }
  }
}"""


def mark_bots(url, items):
    """Give the apps among the authors of a PR's comments and reviews their [bot] suffix back, which
    `gh pr view` drops, so is_bot knows the ones BOTS doesn't list. On 2026-12-27 the ad under CodeScene's
    report on gopherium/gophenberg#851 ("uplift AI-generated code") counted as a complaint and held the
    brake. Asks GitHub only about logins we don't know; when it can't tell, they stay people."""
    login = lambda c: (c.get("author") or {}).get("login") or ""
    if all(login(c) in ("", me()) or is_bot(login(c)) for c in items):
        return
    r = subprocess.run(["gh", "api", "graphql", "-F", f"url={url}", "-f", f"query={AUTHORS_QUERY}"],
                       text=True, capture_output=True)
    try:
        pr = json.loads(r.stdout)["data"]["resource"] if r.returncode == 0 else {}
        authors = [n["author"] for k in ("comments", "reviews") for n in pr[k]["nodes"] if n.get("author")]
        kinds = {(a["login"], a["__typename"]) for a in authors}
    except (ValueError, KeyError, TypeError):
        return
    for c in items:
        # a person may have the login of an app: then we can't tell them apart
        if (login(c), "Bot") in kinds and (login(c), "User") not in kinds and not is_bot(login(c)):
            c["author"]["login"] += "[bot]"


def is_red(c):
    return c.get("conclusion") in ("FAILURE", "TIMED_OUT") or c.get("state") in ("FAILURE", "ERROR")


def is_queue_check(c):
    """A merge-queue bot's check ("Rule: queue approved pull requests (queue)" from Mergify). It goes
    red when the PR leaves the queue (a timeout, a check of the merge batch): only maintainers requeue."""
    name = c.get("name") or c.get("context") or ""
    url = c.get("detailsUrl") or c.get("targetUrl") or ""
    return bool(re.match(r"Rule: .+ \(queue\)$", name)) or "dashboard.mergify.com" in url


def is_auth_gate(c):
    """A deploy check that never ran because the PR comes from a fork: Vercel posts a red status
    whose link is its "authorize" page until a member of the team lets it deploy. Only the
    maintainers can clear it, so it isn't the PR's fault."""
    url = c.get("detailsUrl") or c.get("targetUrl") or ""
    return bool(re.match(r"https://vercel\.com/git/authorize\b", url))


def failing_checks(rollup):
    """Names of the red entries in a PR's statusCheckRollup: check runs (name, conclusion) and
    commit statuses (context, state), which CI services like Netlify, Vercel or CircleCI post.
    Merge-queue checks and deploys waiting for authorization are left out: see queue_failures
    and auth_waits."""
    return [c.get("name") or c.get("context") for c in rollup or []
            if is_red(c) and not is_queue_check(c) and not is_auth_gate(c)]


def auth_waits(rollup):
    """Names of the red deploy checks that wait for a maintainer to authorize the fork."""
    return [c.get("name") or c.get("context") for c in rollup or [] if is_red(c) and is_auth_gate(c)]


def queue_failures(rollup):
    """Names of the red merge-queue checks: the PR was approved and queued, then left the queue."""
    return [c.get("name") or c.get("context") for c in rollup or [] if is_red(c) and is_queue_check(c)]


def base_failing(repo, ref):
    """Names of the checks red on the tip of ref. A check that fails on the base branch too
    isn't the PR's fault, so sync doesn't ask for a follow-up over it. Empty when gh fails."""
    names = set()
    for path, jq in ((f"repos/{repo}/commits/{ref}/check-runs?per_page=100",
                      '.check_runs[] | select(.conclusion == "failure" or .conclusion == "timed_out") | .name'),
                     (f"repos/{repo}/commits/{ref}/status",
                      '.statuses[] | select(.state == "failure" or .state == "error") | .context')):
        r = subprocess.run(["gh", "api", path, "--jq", jq], text=True, capture_output=True)
        if r.returncode == 0:
            names.update(line for line in r.stdout.splitlines() if line)
    return names


SUPERSEDED_QUERY = """query($owner: String!, $name: String!, $number: Int!) {
  repository(owner: $owner, name: $name) {
    issue(number: $number) {
      state
      closedByPullRequestsReferences(first: 20, includeClosedPrs: true) {
        nodes { url merged author { login } }
      }
    }
  }
}"""


def superseded_by(e):
    """URL of someone else's merged PR that closed the issue of our open PR e, or None
    (also when GitHub can't be read: this flag is a hint, never a reason to fail)."""
    number = issue_number(e)
    if not number or "/" not in e.get("repo", ""):
        return None
    owner, name = e["repo"].split("/", 1)
    r = subprocess.run(["gh", "api", "graphql", "-F", f"owner={owner}", "-F", f"name={name}",
                        "-F", f"number={number}", "-f", f"query={SUPERSEDED_QUERY}"], text=True, capture_output=True)
    try:
        issue = json.loads(r.stdout)["data"]["repository"]["issue"] if r.returncode == 0 else None
    except (ValueError, KeyError, TypeError):
        issue = None
    if not issue or issue.get("state") != "CLOSED":
        return None
    login = (me(check=False) or "").lower()
    for pr in (issue.get("closedByPullRequestsReferences") or {}).get("nodes") or []:
        if pr.get("merged") and ((pr.get("author") or {}).get("login") or "").lower() != login \
                and pr.get("url") != e.get("pr_url"):
            return pr.get("url")
    return None


COMPLAINT = re.compile(
    r"\bspam(my|ming)?\b|\bslop\b|\b(ai|llm|bot|gpt|chatgpt|claude)[- ]generated\b"
    r"|\bgenerated (by|with) (an? )?(ai|llm|chatgpt|claude|copilot)\b|\b(low|poor)[- ]quality\b"
    r"|\b(no|stop( sending)?|don'?t (send|want)) (more )?(ai|llm|bot)( generated)? (prs?|pull requests|contributions)\b",
    re.I)


def complaints(items):
    """Comments and reviews from people (not us, not bots) that read like a complaint about
    spam, AI-made PRs or quality: the brake of RULES.md trips on those. A hint, never proof:
    `oss brake` prints the words so the run reads the thread and decides."""
    out = []
    for c in items:
        login = (c.get("author") or {}).get("login")
        if not login or login == me() or is_bot(login):
            continue
        m = COMPLAINT.search(c.get("body") or "")
        if m:
            out.append({"author": login, "at": c.get("createdAt") or c.get("submittedAt") or "",
                        "words": m.group(0)})
    return out


RULE_CLASH = re.compile(
    r"\bforce[- ]?push(ed|ing)?\b|\bpush --force\b|\bpush -f\b"
    r"|\b(drop|remove|delete|strip|omit)\w* (the |that |this )?[`'\"]?co-?authored-?by\b"
    r"|\bco-?authored-?by\b[^.\n]{0,60}\b(assistant|ai|claude|bot|tool|people|humans?)\b",
    re.I)


def rule_clashes(items):
    """Requests from people that clash with RULES.md: a force-push (rule 1 forbids it on a
    reviewed PR) or dropping the Co-Authored-By trailer (rule 5 requires it). The run can't
    settle those alone, so `sync` names them as a decision for the owner, with the words."""
    out = []
    for c in items:
        login = (c.get("author") or {}).get("login")
        if not login or login == me() or is_bot(login):
            continue
        for m in RULE_CLASH.finditer(c.get("body") or ""):
            out.append({"author": login, "at": c.get("createdAt") or c.get("submittedAt") or "",
                        "words": m.group(0)})
    return out


def closed_by(pr_url):
    """Login of whoever closed the PR at pr_url, or None when GitHub can't tell."""
    m = re.search(r"github\.com/([^/]+/[^/]+)/pull/(\d+)", pr_url or "")
    if not m:
        return None
    r = subprocess.run(["gh", "api", f"repos/{m.group(1)}/issues/{m.group(2)}", "--jq", ".closed_by.login // empty"],
                       text=True, capture_output=True)
    return (r.stdout.strip() or None) if r.returncode == 0 else None


def closed_by_us(e):
    """A PR we closed ourselves (superseded, or a request RULES.md can't take): RULES.md
    section 8 says it doesn't count for the brake, only closes by a maintainer do."""
    return bool(e.get("closed_by")) and e["closed_by"].lower() == (me(check=False) or "").lower()


def maintainer_asked(new):
    """The newest comment from a person on a superseded PR, as `who asked: "first line"`, or None.
    EPSILON-trading-simulator#40 (2026-12-24) sat two days flagged superseded while the maintainer was
    asking for a trimmed rebase: the flag alone reads as "close it"."""
    stamp = lambda c: c.get("createdAt") or c.get("submittedAt") or ""
    for c in sorted(new, key=stamp, reverse=True):
        line = next((l.strip() for l in (c.get("body") or "").splitlines() if l.strip()), "")
        if line:
            who = (c.get("author") or {}).get("login") or "?"
            return f"{who} asked: \"{line[:100]}{'...' if len(line) > 100 else ''}\""
    return None


WILL_CLOSE = re.compile(r"\b(will|going to|shall) (be (automatically |auto-?)?closed\b(?! by)|(automatically |auto-?)?close (this|it|the (pr|pull request))\b)", re.I)


def closing_notice(items, since):
    """The newest bot comment after `since` that says the PR will be closed for inactivity, as
    `bot: "sentence"`, or None. Other bot comments are reports, but this one has a deadline:
    F3-Nation/f3-nation#2220 (2026-12-26) was a day from being closed and sync said nothing."""
    late = [c for c in items if is_bot((c.get("author") or {}).get("login")) and (c.get("createdAt") or "") > since]
    for c in sorted(late, key=lambda c: c["createdAt"], reverse=True):
        for line in (c.get("body") or "").splitlines():
            if WILL_CLOSE.search(line):
                return f"{c['author']['login']}: \"{line.strip().replace('**', '')[:140]}\""
    return None


LABELS_QUERY = """query($url: URI!) {
  resource(url: $url) {
    ... on PullRequest {
      timelineItems(last: 50, itemTypes: [LABELED_EVENT]) {
        nodes { ... on LabeledEvent { createdAt actor { __typename login } label { name description } } }
      }
    }
  }
}"""


def labels_from_people(url, labels, since):
    """The labels still on a PR that a person added after `since`, as `who: name (description)`. A label can be
    the only sign that a maintainer waits on us: on 2026-12-27 LearningCircuit/local-deep-research#11485 got
    `squash-email-pending` ("Confirm their commit email preference before squash merging") without a comment."""
    current = {l["name"] for l in labels or []}
    if not current:
        return []
    r = subprocess.run(["gh", "api", "graphql", "-F", f"url={url}", "-f", f"query={LABELS_QUERY}"],
                       text=True, capture_output=True)
    try:
        nodes = json.loads(r.stdout)["data"]["resource"]["timelineItems"]["nodes"] if r.returncode == 0 else []
    except (ValueError, KeyError, TypeError):
        return []
    out = {}
    for n in nodes:
        who, label = n.get("actor") or {}, n.get("label") or {}
        login = who.get("login")
        if (label.get("name") not in current or n.get("createdAt", "") <= since or not login
                or login == me() or who.get("__typename") == "Bot" or is_bot(login)):
            continue
        about = f" ({label['description']})" if label.get("description") else ""
        out[label["name"]] = f"{login}: {label['name']}{about}"
    return list(out.values())


def acked(e):
    """An ack covers the PR as it was when acked: a later push of ours ends it."""
    return bool(e.get("acked_at")) and e["acked_at"] >= e.get("last_push", e.get("shipped_at", ""))


REVIEW_QUERY = """query($url: URI!) {
  resource(url: $url) {
    ... on PullRequest {
      comments(last: 100) { nodes { author { __typename login } createdAt body } }
      reviews(last: 100) { nodes { author { __typename login } createdAt: submittedAt state body } }
      reviewThreads(last: 100) { nodes { isResolved isOutdated path line originalLine
        comments(last: 50) { nodes { author { __typename login } createdAt body } } } }
    }
  }
}"""


def cmd_review(led, cid, everything=False):
    """Print what people wrote on a PR. `gh pr view` leaves out the comments on the code, which is where a
    review says what to change (2027-01-01: prapaa-ai/agav#1567 had six, read with an API call by hand)."""
    e = find(led, cid)
    if not e.get("pr_url"):
        sys.exit(f"{cid} has no PR")
    r = subprocess.run(["gh", "api", "graphql", "-F", f"url={e['pr_url']}", "-f", f"query={REVIEW_QUERY}"],
                       text=True, capture_output=True)
    try:
        pr = json.loads(r.stdout)["data"]["resource"] if r.returncode == 0 else None
        comments, reviews, threads = (pr[k]["nodes"] for k in ("comments", "reviews", "reviewThreads"))
    except (ValueError, KeyError, TypeError):
        sys.exit(f"could not read {e['pr_url']}: {(r.stderr or r.stdout).strip()[:300]}")
    since = "" if everything else max(e.get("last_push", e.get("shipped_at", "")), e.get("acked_at", ""))

    def person(c):
        a = c.get("author") or {}
        return a.get("__typename") != "Bot" and not is_bot(a.get("login")) and a.get("login") != me()

    def show(where, c):
        # the text comes from strangers: no escape sequences for the terminal
        body = re.sub(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]", "", c["body"]).strip()
        print(f"{where}, {(c.get('author') or {}).get('login') or '?'} {c['createdAt']}\n"
              + textwrap.indent(body, "  ") + "\n")

    new = lambda c: person(c) and (c.get("createdAt") or "") > since
    found = 0
    for c in comments:
        if new(c):
            found += 1
            show("comment", c)
    for c in reviews:
        # a review that only holds comments on the code has no text of its own
        if new(c) and (c["body"].strip() or c["state"] != "COMMENTED"):
            found += 1
            show(f"review {c['state'].lower().replace('_', ' ')}", c)
    for t in threads:
        said = t["comments"]["nodes"]
        if (t["isResolved"] and not everything) or not any(new(c) for c in said):
            continue
        found += 1
        line = t.get("line") or t.get("originalLine")
        where = t["path"] + (f":{line}" if line else "")
        where += " (outdated)" if t["isOutdated"] else ""
        where += " (resolved)" if t["isResolved"] else ""
        for c in said:  # all of it: a reply makes no sense without what it answers
            show(where, c)
    if not found:
        print("nothing from a person" + ("" if everything else " since our last push or ack (--all: older ones)"))


def cmd_ack(led, cid, note=None):
    e = find(led, cid)
    if e.get("status") != "shipped" or not e.get("pr_url"):
        sys.exit(f"{cid} is {e.get('status')}: only a shipped PR can be acked")
    reasons = e.get("followup_reasons") or []
    # sync hides what an earlier ack covers, so a second one has to carry it over or it comes back.
    before = e if acked(e) else {}
    checks = list(before.get("acked_checks") or [])
    checks += [n for n in e.get("failing_checks") or [] if n not in checks]
    e.update(acked_at=now(), acked_checks=checks,
             acked_changes=bool("changes requested" in reasons or before.get("acked_changes")),
             acked_conflict=bool(any("conflicts with " in r for r in reasons) or before.get("acked_conflict")),
             acked_superseded=bool(any(r.startswith("superseded by") for r in reasons)
                                   or before.get("acked_superseded")),
             needs_followup=False, followup_reasons=[])
    if note:
        e["ack_note"] = note
    elif not before:
        e.pop("ack_note", None)  # it explained a flag from before our last push
    save(led)
    print(f"{cid} acked" + (f": {'; '.join(reasons)}" if reasons else ""))


def conflict_detail(e, base):
    """" in a.ts, b.ts; the fork's branch has 1 commit(s) the clone doesn't: ..." for a PR GitHub calls
    conflicting, from a trial merge that touches neither the clone's files nor its branches. Empty without a
    clone, or when git can't tell: the conflict itself is flagged either way."""
    clone = os.path.join(HOME, e["clone"]) if e.get("clone") else ""
    branch = e.get("branch")
    if not clone or not branch or not base or not os.path.isdir(clone):
        return ""
    run = lambda *cmd: subprocess.run(["git", *cmd], cwd=clone, text=True, capture_output=True)
    theirs = fork_commits_missing(clone, branch)
    if run("branch", "--show-current").stdout.strip() != branch:
        theirs = []  # compared with another branch, our own commits would look like someone else's
    files = []
    if run("fetch", "-q", "origin", base).returncode == 0:
        r = run("-c", "core.quotePath=false", "merge-tree", "--write-tree", "--name-only", "--no-messages",
                f"fork/{branch}", f"origin/{base}")
        if r.returncode == 1:  # 0 is a clean merge, anything else an error (a shallow clone with no common base)
            files = r.stdout.splitlines()[1:]
    out = ""
    if files:
        more = f" and {len(files) - 5} more" if len(files) > 5 else ""
        out = " in " + ", ".join(files[:5]) + more
    if theirs:
        out += f"; the fork's branch has {len(theirs)} commit(s) the clone doesn't, pull them first: {theirs[0]}"
    return out


def branch_moved(e, pr):
    """"SirLouen rebased it and pushed 4 commit(s)" when someone else moved the PR's branch past the clone, else "".
    On 2026-12-28 the maintainer of gopherium/gophenberg#851 did, and only their comment said so. Compares what
    `gh pr view` answered with the clone's branch, so it fetches nothing."""
    clone, head, commits = os.path.join(HOME, e.get("clone") or ""), pr.get("headRefOid"), pr.get("commits") or []
    if not e.get("clone") or not e.get("branch") or not head or not os.path.isdir(clone):
        return ""
    r = subprocess.run(["git", "rev-list", f"refs/heads/{e['branch']}", "--"], cwd=clone, text=True, capture_output=True)
    ours = r.stdout.split()
    if r.returncode != 0 or not ours or head in ours:
        return ""  # also when the clone is ahead: a follow-up that isn't pushed yet
    # the first author of a commit wrote it, the rest are co-authors
    who = [((c.get("authors") or [{}])[0].get("login") or (c.get("authors") or [{}])[0].get("name") or "?")
           for c in commits if c.get("oid") not in ours]
    others = [w for w in who if w != me()]
    rebased = bool(commits) and ours[0] not in [c.get("oid") for c in commits]
    if not others:
        return "rebased outside the clone" if rebased else "has commits the clone doesn't"
    return ", ".join(sorted(set(others))) + (" rebased it and" if rebased else "") + f" pushed {len(others)} commit(s)"


# "Merge branch 'main' into x", and the ones written by hand: "Merge main into x", "chore: merge main"
BASE_MERGE = re.compile(r"(\w+(\([^)]*\))?: )?merge (remote-tracking |branch |pull request |commit |main\b|master\b|upstream\b)", re.I)


def commits_from_others(commits):
    """["andrew: fix(gitea): read every tag page"]: what other people added to our PR before it was merged. Merges of
    the base branch and commits by bots don't count. On 2026-12-31 the maintainer of git-pkgs/forge#286 fixed a bug
    our cold review missed, and `sync` only said "merged"."""
    found = []
    for c in commits or []:
        author = (c.get("authors") or [{}])[0]  # the rest are co-authors
        who, title = author.get("login") or author.get("name") or "?", c.get("messageHeadline") or ""
        if who.lower() != me().lower() and not is_bot(who) and not BASE_MERGE.match(title):
            found.append(f"{who}: {title}")
    return found


def settled_mergeable(url, answer):
    """Whether a PR merges cleanly. GitHub works it out only when someone asks and answers UNKNOWN meanwhile, so
    ask again, twice at most. On 2026-12-26 OpenGigantic/hachi#981 conflicted and only a second sync said so."""
    for _ in range(2):
        if answer != "UNKNOWN":
            break
        time.sleep(float(os.environ.get("OSS_MERGE_WAIT", "3")))
        r = subprocess.run(["gh", "pr", "view", url, "--json", "mergeable", "--jq", ".mergeable"],
                           text=True, capture_output=True)
        answer = r.stdout.strip() if r.returncode == 0 else answer
    return answer


def approvers(reviews):
    """Who approves the PR now: the people whose last approval, change request or dismissal is an approval. A plain
    comment after it doesn't take it back. GitHub's reviewDecision is empty in a repo that requires no review."""
    last = {}
    for r in sorted(reviews, key=lambda r: r.get("submittedAt") or ""):
        if r.get("state") in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
            last[(r.get("author") or {}).get("login") or "?"] = r["state"]
    return sorted(who for who, state in last.items() if state == "APPROVED")


def sync_pr(e):
    """Refresh a shipped PR's ledger entry from GitHub and return its line for the report."""
    r = subprocess.run(["gh", "pr", "view", e["pr_url"], "--json",
                        "state,mergedAt,closedAt,reviewDecision,comments,reviews,statusCheckRollup,baseRefName,mergeable,labels,headRefOid,commits"],
                       text=True, capture_output=True)
    if r.returncode != 0:
        return f"could not read {e['pr_url']}"
    pr = json.loads(r.stdout)
    moved = ""
    base = pr.get("baseRefName") or e.get("base")
    mark_bots(e["pr_url"], pr["comments"] + pr["reviews"])
    e["complaints"] = complaints(pr["comments"] + pr["reviews"])
    if not e["complaints"]:
        del e["complaints"]  # also one an earlier sync took from a bot
    if pr["state"] == "MERGED":
        e.update(status="merged", merged_at=pr.get("mergedAt"))
        added = commits_from_others(pr.get("commits"))
        if added:
            e["added_by_others"] = added
    elif pr["state"] == "CLOSED":
        e.update(status="closed", closed_at=pr.get("closedAt"))
        if not e.get("closed_by"):
            e["closed_by"] = closed_by(e["pr_url"])
    else:
        since = max(e.get("last_push", e.get("shipped_at", "")), e.get("acked_at", ""))
        people = [c for c in pr["comments"] + pr["reviews"]
                  if (c.get("author") or {}).get("login") != me()
                  and not is_bot((c.get("author") or {}).get("login"))]
        e["human_replied"] = bool(people)
        e["approved_by"] = approvers([c for c in people if c.get("state")])
        new = [c for c in people if (c.get("createdAt") or c.get("submittedAt") or "") > since]
        failing = failing_checks(pr.get("statusCheckRollup"))
        e["base_failing_checks"] = []
        if failing and base:
            on_base = base_failing(e["repo"], base)
            e["base_failing_checks"] = sorted(n for n in failing if n in on_base)
            failing = [n for n in failing if n not in on_base]
        if acked(e):
            failing = [n for n in failing if n not in (e.get("acked_checks") or [])]
        changes = pr.get("reviewDecision") == "CHANGES_REQUESTED" and not (acked(e) and e.get("acked_changes"))
        clashes = rule_clashes(new)
        e["rule_clashes"] = clashes
        other = superseded_by(e)
        e["superseded_by"] = other
        if acked(e) and e.get("acked_superseded"):
            other = None
        closing = closing_notice(pr["comments"], since)
        # only a sure conflict counts
        conflict = settled_mergeable(e["pr_url"], pr.get("mergeable")) == "CONFLICTING" and not (acked(e) and e.get("acked_conflict"))
        e["needs_followup"] = bool(new or failing or changes or other or closing or conflict)
        e["failing_checks"] = failing
        e["queue_failures"] = queue_failures(pr.get("statusCheckRollup"))
        e["auth_waits"] = auth_waits(pr.get("statusCheckRollup"))
        e["new_labels"] = labels_from_people(e["pr_url"], pr.get("labels"), since)
        why = []
        if new:
            who = sorted({(c.get("author") or {}).get("login") or "?" for c in new})
            why.append("comments from " + ", ".join(who))
        if changes:
            why.append("changes requested")
        if conflict:
            approved = "approved, but " if pr.get("reviewDecision") == "APPROVED" else ""
            why.append(f"{approved}conflicts with {base or 'the base branch'}{conflict_detail(e, base)}")
        if closing:
            why.append(f"a bot will close it ({closing})")
        if clashes:
            words = ", ".join(sorted({f"{c['author']}: \"{c['words']}\"" for c in clashes}))
            why.append(f"asks for something RULES.md forbids ({words}): the owner decides")
        if failing:
            why.append("failing " + ", ".join(n or "?" for n in failing))
        if other:
            asked = maintainer_asked(new)
            why.append(f"superseded by {other}, but {asked} (do what it asks before closing ours)" if asked
                       else f"superseded by {other} (the issue is closed: close ours or ask)")
        e["followup_reasons"] = why
        moved = branch_moved(e, pr)
    e["synced_at"] = now()
    flag = ""
    if e.get("needs_followup") and e["status"] == "shipped":
        reasons = "; ".join(e.get("followup_reasons") or [])
        flag = " <- needs follow-up" + (f": {reasons}" if reasons else "")
        if os.path.exists(notes_path(e["repo"])):
            flag += f" (see oss notes {e['repo']})"
    elif e["status"] == "shipped" and e.get("queue_failures"):
        flag = " (left the merge queue: " + ", ".join(e["queue_failures"]) + "; maintainers requeue it)"
    elif e["status"] == "shipped" and e.get("auth_waits"):
        flag = " (" + ", ".join(e["auth_waits"]) + " waits for a maintainer to authorize the deploy)"
    if e["status"] == "shipped" and e.get("base_failing_checks"):
        flag += f" (red on {base or 'the base branch'} too: {', '.join(e['base_failing_checks'])})"
    if e["status"] == "shipped" and acked(e) and e.get("ack_note") and not e.get("needs_followup"):
        flag += f" (acked: {e['ack_note']})"
    if e["status"] == "shipped" and e.get("approved_by"):
        flag += f" (approved by {', '.join(e['approved_by'])})"
    if e["status"] == "shipped" and e.get("new_labels"):
        flag += " (labeled by " + "; ".join(e["new_labels"]) + ")"
    if e["status"] == "merged" and e.get("added_by_others"):
        flag += (f" (others added {len(e['added_by_others'])} commit(s) before the merge: {'; '.join(e['added_by_others'])}"
                 f"; if ours missed something, record it with oss notes {e['repo']} add)")
    if moved:
        flag += f" (branch moved: {moved}; take fork/{e['branch']} before working in {e['clone']})"
    return f"{e['status']:10} {e['pr_url']}{flag}"


def recheck_interrupted(led):
    """Say when someone else took the issue of a package an interrupted run left out of the ledger.
    On 2026-12-31 a reboot stopped the run on vshulcz/deja-vu#7116, another PR opened meanwhile, and `sync` and
    `status` only asked to finish the gauntlet."""
    for p in unregistered_packages(led):
        try:
            err, reason = issue_blocker(package_meta(p["id"]) or {})
        except ValueError:  # status names a broken meta.json
            continue
        if reason and not err:
            print(f"interrupted {p['id']}: {reason}; drop it with `oss skip {p['id']} \"reason\"`")


def cmd_sync(led):
    recheck_ready(led)
    recheck_interrupted(led)
    shipped = [e for e in led["entries"] if e.get("status") in ("shipped", "followup-ready") and e.get("pr_url")]
    if shipped:
        me()  # asked once here, not once per worker
    with ThreadPoolExecutor(GH_WORKERS) as pool:
        for line in pool.map(sync_pr, shipped):
            print(line)
    save(led)


def hosts_images(fork, entries):
    """Whether the body of one of these PRs links pictures that upload_images put on the fork."""
    for e in entries:
        path = os.path.join(HOME, e.get("dir") or "", "pr.md")
        if e.get("dir") and os.path.isfile(path):
            with open(path) as f:
                if f"https://raw.githubusercontent.com/{fork}/".lower() in f.read().lower():
                    return True
    return False


def cmd_cleanup(led):
    """Delete a fork once nothing of ours is still in flight in its repo.

    Only when every ledger entry for the repo is finished, the fork really is a fork of
    that repo, no PR by the shipping user is still open upstream, and no PR shows pictures from it.
    """
    repos = sorted({e["repo"] for e in led["entries"] if e.get("pr_url")})
    for repo in repos:
        mine = [e for e in led["entries"] if e["repo"] == repo]
        shipped = [e for e in mine if e.get("pr_url")]
        if any(e.get("status") in ACTIVE for e in mine) or all(e.get("fork_deleted") for e in shipped):
            continue
        fork = my_fork(repo)
        if not fork:
            for e in shipped:
                e["fork_deleted"] = True
            continue
        if hosts_images(fork, shipped):  # deleting it breaks them, in the merged PR too
            continue
        info = subprocess.run(["gh", "api", f"repos/{fork}", "--jq", "[.fork, .parent.full_name] | @tsv"],
                              text=True, capture_output=True).stdout.strip().split("\t")
        if info != ["true", repo]:
            print(f"skipping {fork}: not a fork of {repo}")
            continue
        still_open = subprocess.run(["gh", "pr", "list", "-R", repo, "--author", me(), "--state", "open",
                                     "--json", "number", "--jq", "length"], text=True, capture_output=True).stdout.strip()
        if still_open != "0":
            print(f"skipping {fork}: PRs still open in {repo}")
            continue
        r = subprocess.run(["gh", "repo", "delete", fork, "--yes"], text=True, capture_output=True)
        if r.returncode != 0:
            print(f"could not delete {fork}: {r.stderr.strip()}")
            if "delete_repo" in r.stderr:
                print("missing scope: gh auth refresh -h github.com -s delete_repo")
                break
            continue
        for e in shipped:
            e["fork_deleted"] = True
        print(f"deleted fork {fork}")
    save(led)


BUILD_IDLE_S = 3600


def cargo_builds(busy):
    """Cargo's target/ directories in work/, skipping the clones in `busy` (absolute paths). Only what cargo marked
    as a cache (CACHEDIR.TAG), git ignores and holds no tracked file; links are never followed."""
    work = os.path.join(HOME, "work")
    for clone in sorted(os.scandir(work), key=lambda e: e.name) if os.path.isdir(work) else []:
        if not clone.is_dir(follow_symlinks=False) or os.path.realpath(clone.path) in busy:
            continue
        for path, dirs, _ in os.walk(clone.path):
            dirs[:] = [d for d in dirs if d not in (".git", "node_modules", ".venv")]
            if "target" not in dirs:
                continue
            target = os.path.join(path, "target")
            if os.path.islink(target) or not os.path.isfile(os.path.join(target, "CACHEDIR.TAG")):
                continue
            dirs.remove("target")
            git = ["git", "-C", path]
            ignored = subprocess.run(git + ["check-ignore", "-q", target], capture_output=True).returncode == 0
            tracked = subprocess.run(git + ["ls-files", "--", target], text=True, capture_output=True)
            if ignored and tracked.returncode == 0 and not tracked.stdout:
                yield target


def cmd_cleanup_builds(led, yes):
    """List, or with --yes delete, the cargo build caches of clones with nothing of ours in flight. The next build
    makes them again. 2026-12-28: 43 GB of the 73 GB in work/ were the target/ of four repos we were done with."""
    busy = {os.path.realpath(os.path.join(HOME, e["clone"])) for e in led["entries"]
            if e.get("clone") and e.get("status") in ACTIVE}
    total = 0
    for target in cargo_builds(busy):
        name = os.path.relpath(target, HOME)
        newest = max([os.path.getmtime(target)] + [e.stat(follow_symlinks=False).st_mtime for e in os.scandir(target)])
        if time.time() - newest < BUILD_IDLE_S:
            print(f"skipping {name}: written in the last hour, a build may be running")
            continue
        du = subprocess.run(["du", "-sk", target], text=True, capture_output=True).stdout.split()
        size = int(du[0]) * 1024 if du else 0
        if yes:
            shutil.rmtree(target, ignore_errors=True)
            if os.path.exists(target):
                print(f"could not delete all of {name}")
                continue
        total += size
        print(f"{'deleted' if yes else 'would delete'} {name}  {size / 1e9:.1f} GB")
    print(f"{total / 1e9:.1f} GB {'freed' if yes else 'to free: run it again with --yes'}" if total
          else "no cargo build caches to delete")


REPO_FIELDS = "nameWithOwner stargazerCount pushedAt isArchived isFork licenseInfo { spdxId } primaryLanguage { name }"
REPO_BATCH = 50
STALE_DAYS = 30


def repo_names(args):
    """owner/name pairs from args (and stdin for '-'), deduplicated, URLs and #N suffixes allowed."""
    raw = []
    for a in args:
        raw += sys.stdin.read().split() if a == "-" else [a]
    out, seen = [], set()
    for r in raw:
        m = re.search(r"(?:github\.com/)?([\w.-]+)/([\w.-]+?)(?:\.git)?(?:[#/].*)?$", r.strip())
        if not m:
            print(f"not a repo: {r}", file=sys.stderr)
            continue
        name = f"{m.group(1)}/{m.group(2)}"
        if name.lower() not in seen:
            seen.add(name.lower())
            out.append(name)
    return out


def fetch_repos(names):
    """{owner/name: repository dict or None}, with one GraphQL call per REPO_BATCH repos."""
    found = {}
    for i in range(0, len(names), REPO_BATCH):
        chunk = names[i:i + REPO_BATCH]
        parts = []
        for j, n in enumerate(chunk):
            owner, name = n.split("/", 1)
            parts.append(f"r{j}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) {{ {REPO_FIELDS} }}")
        r = subprocess.run(["gh", "api", "graphql", "-f", "query=query { " + " ".join(parts) + " }"],
                           text=True, capture_output=True)
        try:
            data = json.loads(r.stdout).get("data") or {}
        except ValueError:
            sys.exit(f"gh api graphql failed: {r.stderr.strip()}")
        for j, n in enumerate(chunk):
            found[n] = data.get(f"r{j}")
    return found


def repo_flags(repo, blocked, now_=None):
    """Reasons a repo fails the rules of the gauntlet (empty list = fine)."""
    now_ = now_ or datetime.now(timezone.utc)
    lo, hi = int(os.environ.get("OSS_MIN_STARS", "200")), int(os.environ.get("OSS_MAX_STARS", "60000"))
    flags = []
    if blocked_reason(repo["nameWithOwner"], blocked):
        flags.append("blocklisted")
    if repo.get("isArchived"):
        flags.append("archived")
    if repo.get("isFork"):
        flags.append("fork")
    spdx = (repo.get("licenseInfo") or {}).get("spdxId")
    if not spdx or spdx == "NOASSERTION":
        flags.append("no license")
    if not lo <= repo["stargazerCount"] <= hi:
        flags.append(f"stars outside {lo}-{hi}")
    pushed = repo.get("pushedAt")
    if not pushed or now_ - datetime.fromisoformat(pushed.replace("Z", "+00:00")) > timedelta(days=STALE_DAYS):
        flags.append(f"no push in {STALE_DAYS}d")
    return flags


def cmd_repos(args):
    names = repo_names(args)
    if not names:
        sys.exit("usage: oss repos <owner/name>... (or - to read them from stdin)")
    blocked = blocked_entries()
    found = fetch_repos(names)
    rows = []
    for n in names:
        repo = found.get(n)
        if not repo:
            rows.append((n, "-", "-", "-", "-", "not found"))
            continue
        flags = repo_flags(repo, blocked)
        rows.append((repo["nameWithOwner"], str(repo["stargazerCount"]), (repo.get("pushedAt") or "-")[:10],
                     (repo.get("licenseInfo") or {}).get("spdxId") or "-",
                     (repo.get("primaryLanguage") or {}).get("name") or "-", ", ".join(flags) or "ok"))
    rows.sort(key=lambda r: (r[5] != "ok", -int(r[1]) if r[1].isdigit() else 0))
    widths = [max(len(r[i]) for r in rows) for i in range(5)]
    for r in rows:
        print("  ".join(c.ljust(w) for c, w in zip(r[:5], widths)) + "  " + r[5])
    ok = sum(r[5] == "ok" for r in rows)
    print(f"\n{ok}/{len(rows)} repos pass the repo rules")


SEARCH_LABELS = ("good first issue", "help wanted")
SEARCH_LIMIT = 100  # per term: one call
SEED_LIMIT = 30
SEARCH_PAUSE = float(os.environ.get("OSS_SEARCH_PAUSE", "2.1"))  # the search API allows 30 calls a minute
FRESH_LANGUAGES = ("TypeScript", "JavaScript", "Python", "Go", "Rust", "PHP", "Ruby")  # what we can run locally
FRESH_LIMIT = 300  # per language: at most three calls
# ring 2 also reads the rarer "take this" labels: on 2026-12-21 (22 h) both rings were thin and these had to be
# searched by hand
# in a search of their own: next to the common ones they fall past the page limit (flint-fyi/flint#4419, 2026-12-28)
RARE_LABELS = ("contributions welcome", "accepting prs", "status: accepting prs")
FRESH_LABELS = (SEARCH_LABELS + ("good-first-issue", "help-wanted"), RARE_LABELS)


def flow_list(val):
    """['a', 'b'] from a YAML flow list like `[a, "b"]`."""
    val = val.strip()
    if not (val.startswith("[") and val.endswith("]")):
        return []
    return [x.strip().strip("\"'") for x in val[1:-1].split(",") if x.strip()]


def topics():
    """{topic: {"search_terms": [...], "seed_repos": [...]}} from interests.yaml (or interests.json)."""
    jpath = os.path.join(HOME, "interests.json")
    if os.path.exists(jpath):
        with open(jpath) as f:
            return {k: {"search_terms": v.get("search_terms") or [], "seed_repos": v.get("seed_repos") or []}
                    for k, v in (json.load(f).get("topics") or {}).items()}
    ypath = os.path.join(HOME, "interests.yaml")
    if not os.path.exists(ypath):
        return {}
    out, inside, cur, depth = {}, False, None, None
    with open(ypath) as f:
        for raw in f:
            line = raw.split(" #", 1)[0].rstrip()
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            if not line[0].isspace():
                inside = line.startswith("topics:")
                continue
            if not inside:
                continue
            indent = len(line) - len(line.lstrip())
            key, _, val = line.strip().partition(":")
            if depth is None or indent <= depth:
                depth, cur = indent, key.strip()
                out[cur] = {"search_terms": [], "seed_repos": []}
            elif key.strip() in ("search_terms", "seed_repos"):
                out[cur][key.strip()] = flow_list(val)
    return out


# Failures worth one more try: the network or GitHub's side, not a bad query. On 2026-12-21 one `--fresh` search
# died on "dial tcp ...: operation timed out" and its issues were silently missing from the list.
TRANSIENT = re.compile(r"dial tcp|timed? ?out|timeout|connection (reset|refused)|\bEOF\b|TLS handshake|"
                       r"no such host|HTTP 5\d\d|\b50[234]\b|temporarily unavailable", re.I)
# Two searches at once share the 30 calls a minute, and a burst also trips GitHub's secondary limit.
RATE_LIMITED = re.compile(r"rate limit", re.I)
RATE_TRIES = 4
GH_WORKERS = 4  # few on purpose: GitHub throttles bursts of parallel calls
GH_FAILURES = []  # the commands gh_json gave up on, for the summary


def gh_json(cmd):
    """Parsed JSON output of a gh command, or [] (with a warning) when it fails. A network or server error
    is retried once after OSS_RETRY_WAIT seconds (default 5). A rate limit is waited out, OSS_RATE_WAIT
    seconds (default 20) at a time and up to 3 times: the search API's window is a minute (2026-12-26: two
    searches side by side lost 11 of their calls to it)."""
    network = limited = 0
    while True:
        r = subprocess.run(cmd, text=True, capture_output=True)
        if r.returncode == 0:
            try:
                return json.loads(r.stdout or "[]")
            except ValueError:
                pass
        err = (r.stderr or r.stdout).strip()
        if r.returncode != 0 and RATE_LIMITED.search(err) and limited < RATE_TRIES - 1:
            limited += 1
            wait = float(os.environ.get("OSS_RATE_WAIT", "20"))
            print(f"rate limited, waiting {wait:g} s: {' '.join(cmd[:3])}", file=sys.stderr, flush=True)
            time.sleep(wait)
        elif r.returncode != 0 and TRANSIENT.search(err) and not RATE_LIMITED.search(err) and not network:
            network = 1
            print(f"retrying {' '.join(cmd[:3])}: {err[:120]}", file=sys.stderr, flush=True)
            time.sleep(float(os.environ.get("OSS_RETRY_WAIT", "5")))
        else:
            break
    print(f"warning: {' '.join(cmd[:3])} failed: {err[:200]}", file=sys.stderr)
    GH_FAILURES.append(cmd)
    return []


def progress(msg):
    """A progress line on stderr, flushed now: a long search shouldn't look hung (stdout gets the results)."""
    print(msg, file=sys.stderr, flush=True)


def search_turn():
    """Wait until SEARCH_PAUSE seconds after the previous search started. The limit counts calls per minute, so
    the time a call takes (over a second) is part of the pause, not on top of it."""
    if search_turn.last is not None:
        time.sleep(max(0, search_turn.last + SEARCH_PAUSE - time.monotonic()))
    search_turn.last = time.monotonic()


search_turn.last = None


def label_search(query, labels, sort, limit, describe):
    """Up to `limit` open, unassigned issues with any of the labels, newest `sort` first. GitHub reads
    label:"a","b" as either one, so all the labels cost one call per 100 issues instead of one each (`gh search`
    can't say it: it quotes the whole qualifier)."""
    q = f"{query} label:{','.join(json.dumps(l) for l in labels)} is:issue is:open no:assignee archived:false"
    out = []
    for page in range(1, limit // 100 + 1):
        search_turn()
        progress(describe + (f", page {page}" if page > 1 else ""))
        res = gh_json(["gh", "api", "search/issues", "-X", "GET", "-f", f"q={q}", "-f", f"sort={sort}",
                       "-f", "per_page=100", "-f", f"page={page}"]) or {}
        out += [{"repo": i["repository_url"].split("/repos/", 1)[1], "number": i["number"], "title": i["title"],
                 "updatedAt": i["updated_at"], "comments": i.get("comments", 0), "url": i["html_url"]}
                for i in res.get("items") or []]
        if len(out) >= res.get("total_count", 0) or not res.get("items"):
            break
    return out


def search_issues(selected, since):
    """{url: issue} for the label searches of the selected topics, deduplicated by URL."""
    found, searched = {}, 0
    total = sum(len(t["search_terms"]) for t in selected.values())
    for name, t in selected.items():
        for term in t["search_terms"]:
            searched += 1
            for i in label_search(f"{term} in:title,body updated:>={since}", SEARCH_LABELS, "updated", SEARCH_LIMIT,
                                  f"search {searched}/{total}: {name} '{term}', {len(found)} issues so far"):
                found.setdefault(i["url"], i)
        for seed in t["seed_repos"]:
            progress(f"seed {seed}")
            for label in SEARCH_LABELS:
                res = gh_json(["gh", "issue", "list", "-R", seed, "--state", "open", "--label", label,
                               "--search", f"no:assignee updated:>={since}", "--limit", str(SEED_LIMIT),
                               "--json", "number,title,updatedAt,url,comments"]) or []
                for i in res:
                    found.setdefault(i["url"], {"repo": seed, "number": i["number"], "title": i["title"],
                                                "updatedAt": i["updatedAt"], "comments": len(i.get("comments") or []),
                                                "url": i["url"]})
    return found


def fresh_issues(since):
    """{url: issue} for the ring-2 search: the labels in any repo, created since `since`, per language."""
    found = {}
    turns = [(lang, labels) for lang in FRESH_LANGUAGES for labels in FRESH_LABELS]
    for n, (lang, labels) in enumerate(turns, 1):
        for i in label_search(f"language:{lang} created:>={since}", labels, "created", FRESH_LIMIT,
                              f"search {n}/{len(turns)}: {lang} [{labels[0]}, ...], {len(found)} issues so far"):
            found.setdefault(i["url"], i)
    return found


WARM_BATCH = 20  # repos per search


def warm_repos(led):
    """Repos that merged a PR of ours, without the ones that got one today (one PR per repo a day). On 2026-12-30
    both rings gave one candidate in 118 issues, and the repos that knew us had 200 open, most of them untouched."""
    today = datetime.now().strftime("%Y%m%d")
    known = {e["repo"].lower(): e["repo"] for e in led["entries"] if e.get("status") == "merged" and e.get("repo")}
    for e in led["entries"]:
        if (e.get("id") or "").startswith(today) and e.get("pr_url") and e.get("repo"):
            known.pop(e["repo"].lower(), None)
    return sorted(known.values(), key=str.lower)


def warm_issues(names, since):
    """{url: issue} for the labels of ring 2 in these repos, WARM_BATCH of them per search."""
    found = {}
    labels = [l for group in FRESH_LABELS for l in group]
    total = (len(names) + WARM_BATCH - 1) // WARM_BATCH
    for n in range(total):
        batch = names[n * WARM_BATCH:(n + 1) * WARM_BATCH]
        for i in label_search(f"{' '.join('repo:' + r for r in batch)} updated:>={since}", labels, "created", FRESH_LIMIT,
                              f"search {n + 1}/{total}: {batch[0]} to {batch[-1]}, {len(found)} issues so far"):
            found.setdefault(i["url"], i)
    return found


REPO_LINES = 8  # lines `search --warm` prints for one repo
BURST = 4  # this many issues of one repo whose titles start alike print as one line


def title_shape(title):
    """The first three words of a title, lowercased: "Missing translations for German (de)" and
    "Missing translations for Czech (cs)" share it. None when the title is too short to compare."""
    words = re.findall(r"[\w'-]+", title.lower())
    return " ".join(words[:3]) if len(words) >= 4 else None


def collapse_bursts(rows):
    """[(row, [rows like it])]: a burst of BURST+ issues from one repo with the same title shape (2026-12-21:
    29 symfony/symfony "Missing translations for <lang>" filled the --fresh list) prints once, at the place
    of its first issue, with the numbers of the rest. Other rows pass through with an empty list."""
    groups = {}
    for i in rows:
        shape = title_shape(i["title"].removeprefix("[maybe fixed] ").removeprefix("[claim first] "))
        if shape:
            groups.setdefault((i["repo"].lower(), shape), []).append(i)
    bursts = {id(g[0]): g[1:] for g in groups.values() if len(g) >= BURST}
    hidden = {id(x) for rest in bursts.values() for x in rest}
    return [(i, bursts.get(id(i), [])) for i in rows if id(i) not in hidden]


FAST_HOURS = int(os.environ.get("OSS_FAST_HOURS", "6"))
FAST_MIN = int(os.environ.get("OSS_FAST_MIN", "3"))
INSIDERS = {"OWNER", "MEMBER", "COLLABORATOR"}


def fast_repos(repos, login):
    """Repos where outside PRs from FAST_MIN+ different people opened in the last FAST_HOURS hours, as
    {repo: count}. A fresh issue there tends to get a PR before a run can finish one (2026-12-21: Aletheore got
    8 outside PRs in ten minutes and a green package was thrown away). One REST call per repo, GH_WORKERS at a
    time; a failed call just leaves the repo unflagged."""
    since = (datetime.now(timezone.utc) - timedelta(hours=FAST_HOURS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = {}

    def newest_prs(repo):
        return sh(["gh", "api", f"repos/{repo}/pulls?state=open&sort=created&direction=desc&per_page=50"],
                  check=False)

    with ThreadPoolExecutor(GH_WORKERS) as pool:
        answers = list(pool.map(newest_prs, repos))
    for repo, raw in zip(repos, answers):
        try:
            pulls = json.loads(raw or "[]")
        except ValueError:
            continue
        people = set()
        for p in pulls if isinstance(pulls, list) else []:
            who = ((p.get("user") or {}).get("login") or "")
            if (p.get("created_at") or "") < since or p.get("author_association") in INSIDERS:
                continue
            if not who or who.endswith("[bot]") or who.lower() == (login or "").lower():
                continue
            people.add(who.lower())
        if len(people) >= FAST_MIN:
            out[repo] = len(people)
    return out


# Issues a bot keeps open or that RULES.md sends elsewhere: Renovate's dashboard, and scanner alerts
# (security fixes don't go through a public PR). backstage#35435 and uPortal#1874 on 2026-12-26.
NOT_A_TASK = re.compile(r"^\W*(dependency dashboard\W*$|snyk vulnerability\b)", re.I)


def cmd_search(led, args):
    usage = "usage: oss search [topic]... [--days N] [--check] | oss search --fresh|--warm [--all] [--days N] [--check]"
    fresh, warm, check = "--fresh" in args, "--warm" in args, "--check" in args
    every = "--all" in args
    args = [a for a in args if a not in ("--fresh", "--warm", "--check", "--all")]
    if fresh and warm:
        sys.exit("--fresh or --warm, not both: " + usage)
    days = 3 if fresh else 30 if warm else 14
    if "--days" in args:
        i = args.index("--days")
        try:
            days = int(args[i + 1])
        except (IndexError, ValueError):
            sys.exit(usage)
        args = args[:i] + args[i + 2:]
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")
    if warm:
        if args:
            sys.exit("--warm searches the repos that merged us, not topics: " + usage)
        names = warm_repos(led)
        if not names:
            sys.exit("no repo to search: --warm needs one that merged a PR of ours, and none of ours there today")
        found, scope = warm_issues(names, since), f"warm, {len(names)} repos that merged us, updated since {since}"
    elif fresh:
        if args:
            sys.exit("--fresh searches every repo, not topics: " + usage)
        found, scope = fresh_issues(since), f"fresh, languages: {', '.join(FRESH_LANGUAGES)}, created since {since}"
    else:
        every = topics()
        if not every:
            sys.exit("no topics in interests.yaml")
        unknown = [a for a in args if a not in every]
        if unknown:
            sys.exit(f"unknown topic: {', '.join(unknown)} (topics: {', '.join(every)})")
        selected = {k: every[k] for k in (args or every)}
        found, scope = search_issues(selected, since), f"topics: {', '.join(selected)}, updated since {since}"

    total = len(found)
    found = {url: i for url, i in found.items() if not NOT_A_TASK.search(i["title"])}
    automatic = total - len(found)
    blocked = blocked_entries()
    active = {e["repo"].lower() for e in led["entries"] if e.get("status") in ACTIVE and e.get("repo")}
    repos = sorted({i["repo"] for i in found.values()}, key=str.lower)
    dropped = {}
    for r in repos:
        if blocked_reason(r, blocked):
            dropped[r] = "blocklisted"
        elif r.lower() in active:
            dropped[r] = "we have a package open there"
        elif cooldown_until(led, r):
            dropped[r] = "cooldown"
    meta = fetch_repos([r for r in repos if r not in dropped]) if len(dropped) < len(repos) else {}
    for r, m in meta.items():
        flags = repo_flags(m, blocked) if m else ["not found"]
        if flags:
            dropped[r] = ", ".join(flags)
    stars = {r: m["stargazerCount"] for r, m in meta.items() if m}
    rows = sorted((i for i in found.values() if i["repo"] not in dropped),
                  key=lambda i: (-stars.get(i["repo"], 0), i["repo"].lower(), -i["number"]))
    # An issue a maintainer left open after merging our PR for it shows up again (freescout#5974, 2026-12-23).
    # Tagged, not hidden: an umbrella issue ("Complete TODOs", FreshRSS#7923) can take one PR per item.
    sent = {}
    for e in led["entries"]:
        if e.get("status") in ("shipped", "merged", "closed", "followup-ready") and e.get("repo") and issue_number(e):
            m = re.search(r"/pull/(\d+)", e.get("pr_url") or "")
            label = f"{'open' if e['status'] in ('shipped', 'followup-ready') else e['status']}"
            sent[(e["repo"].lower(), issue_number(e))] = f"[ours: {label}" + (f" #{m.group(1)}]" if m else "]")
    # One PR per repo per day, but an owner with several repos is still one maintainer (brunnojob's
    # patchscope, cifuse and devstart-lab all listed on 2026-12-24): tag their other repos.
    today = datetime.now().strftime("%Y%m%d")
    owner_today = {}
    for e in led["entries"]:
        if (e.get("id") or "").startswith(today) and e.get("pr_url") and "/" in (e.get("repo") or ""):
            owner_today.setdefault(e["repo"].split("/")[0].lower(), e["repo"])
    for i in rows:
        other = owner_today.get(i["repo"].split("/")[0].lower())
        if other and other.lower() != i["repo"].lower():
            i["title"] = f"[owner got our PR today: {other}] " + i["title"]
    for i in rows:
        tag = sent.get((i["repo"].lower(), i["number"]))
        if tag:
            i["title"] = f"{tag} " + i["title"]
    taken = {}
    if check:
        login = me(check=False)

        def read(i):
            """(lines, blockers) of one result, or None when GitHub can't say."""
            owner, name = i["repo"].split("/", 1)
            issue, _ = fetch_issue(owner, name, i["number"])
            if issue is None:
                return None
            free, lines, blockers = issue_report(issue, [], login)  # open-PR body search skipped: search API budget
            return lines, dependency_report(owner, name, issue)[1] if free else blockers

        # Reading an issue takes half a second, so one by one the 94 results of a --fresh run took 50 s (2026-12-27).
        with ThreadPoolExecutor(GH_WORKERS) as pool:
            answers = pool.map(read, rows)
            for n, (i, answer) in enumerate(zip(rows, answers), 1):
                if n == 1 or n % 10 == 0 or n == len(rows):
                    progress(f"check {n}/{len(rows)}: {i['repo']}#{i['number']}")
                if answer is None:
                    continue  # can't tell: keep it, `oss issue` will say more
                lines, blockers = answer
                if blockers:
                    taken[i["url"]] = blockers[0]
                elif any(l.startswith("note    claim first") for l in lines):
                    i["title"] = "[claim first] " + i["title"]
                if not blockers and any(l.startswith("note    maybe fixed") for l in lines):
                    i["title"] = "[maybe fixed] " + i["title"]
        rows = [i for i in rows if i["url"] not in taken]
        fast = fast_repos(sorted({i["repo"] for i in rows}), login)
        for i in rows:
            if i["repo"] in fast:
                i["title"] = f"[fast: {fast[i['repo']]} PRs/{FAST_HOURS}h] " + i["title"]
    shown, collapsed = collapse_bursts(rows), 0
    lines_of, beyond = {}, {}
    for i, like in shown:
        lines_of[i["repo"]] = lines_of.get(i["repo"], 0) + 1
        if warm and not every and lines_of[i["repo"]] > REPO_LINES:
            beyond[i["repo"]] = beyond.get(i["repo"], 0) + 1 + len(like)
            continue
        more = ""
        if like:
            collapsed += len(like)
            nums = ", ".join(f"#{x['number']}" for x in like[:5]) + (", ..." if len(like) > 5 else "")
            more = f"  [+{len(like)} like it: {nums}]"
        print(f"{stars.get(i['repo'], 0):>6}  {i['repo']}#{i['number']}  {i['updatedAt'][:10]}  "
              f"{i['comments']}c  {i['title'][:80]}{more}")
    kept = len({i["repo"] for i in rows})
    print(f"\n{len(rows)} issues in {kept} repos ({len(found)} found in {len(repos)} repos, "
          f"{len(dropped)} repos dropped, {scope})")
    if collapsed:
        print(f"  collapsed {collapsed} near-identical issues into the line of the first one of their repo")
    if beyond:
        print(f"  not printed, past {REPO_LINES} lines per repo (--all prints them): "
              + ", ".join(f"{r} ({n})" for r, n in sorted(beyond.items(), key=lambda x: -x[1])))
    if automatic:
        print(f"  left out {automatic} dependency dashboards and scanner alerts")
    if GH_FAILURES:
        print(f"  incomplete: {len(GH_FAILURES)} search{'es' if len(GH_FAILURES) != 1 else ''} failed after retrying "
              f"(see the warnings on stderr), run it again for the full list")
    if check:
        why_taken = {}
        for why in taken.values():
            kind = next((k for k in ("closed", "assigned", "open PR", "merged PR", "claimed", "offered", "reserved", "waits on") if k in why), "other")
            why_taken[kind] = why_taken.get(kind, 0) + 1
        print(f"  hidden {len(taken)} taken issues" + (": " if taken else "")
              + ", ".join(f"{n} {w}" for w, n in sorted(why_taken.items(), key=lambda x: -x[1])))
        if fast:
            print(f"  fast-moving (outside PRs from {FAST_MIN}+ people in {FAST_HOURS}h, finish quickly or pick "
                  f"another): " + ", ".join(f"{r} ({n})" for r, n in sorted(fast.items(), key=lambda x: -x[1])))
    reasons = {}
    for why in dropped.values():
        reasons[why] = reasons.get(why, 0) + 1
    for why, n in sorted(reasons.items(), key=lambda x: -x[1]):
        print(f"  dropped {n}: {why}")


ISSUE_DETAIL_QUERY = """query($owner: String!, $name: String!, $number: Int!) {
  repository(owner: $owner, name: $name) {
    issue(number: $number) {
      title state createdAt url body author { login }
      labels(first: 20) { nodes { name } }
      assignees(first: 20) { nodes { login } }
      closedByPullRequestsReferences(first: 20, includeClosedPrs: false) {
        nodes { url state author { login } }
      }
      timelineItems(itemTypes: [CROSS_REFERENCED_EVENT, CONNECTED_EVENT], last: 100) {
        nodes {
          ... on CrossReferencedEvent { willCloseTarget source { ... on PullRequest { url state body author { login }
            comments(last: 20) { nodes { author { login } authorAssociation createdAt body } } } } }
          ... on ConnectedEvent { subject { ... on PullRequest { url state author { login } } } }
        }
      }
      comments(last: 100) { nodes { author { login } authorAssociation createdAt body } }
    }
  }
}"""
CLAIM = re.compile(r"\b(i'?\s?a?m (currently )?working on|i('?d| would) (like|love) to (work on|take|tackle|pick)|"
                   r"i('?ll| will) (take|work on|pick|tackle)|(can|could|may) i (work on|take|pick|tackle)|"
                   r"(please )?assign (this |it )?to me|picking (this|it) up|"
                   r"i'?\s?a?m (taking|picking|grabbing|tackling|claiming) (this|it)\b|i'?\s?a?m on (it|this)\b)|(^|\s)/(take|claim|assign)\b|"
                   # "I can take this on" (griptape-ai/griptape#2527) and "Thanks, I can do this in the core"
                   # (freescout-help-desk/freescout#6025) read as free on 2026-12-30. "I can do this" alone is left
                   # out: reports use it for what works ("I can do this in the app but not in the API")
                   r"\bi can (take|tackle|handle|implement|pick up|work on) (this|it)\b|"
                   r"\bthank(s| you)\b[^.\n]{0,40}\bi can do (this|it)\b|"
                   # "Could I take the investigation on this one? [...] I'd be happy to be assigned"
                   # (aws-samples/sample-collaborative-ai-dlc#1096) read as free on 2027-01-02
                   r"\bi('?d| would) be (happy|glad) to be assigned\b|"
                   # Portuguese and Spanish ("eu pego" is how melgarafael/DeskcommCRM reserves an issue)
                   r"\beu (pego|fico com)\b|\bpego (esta|essa|este|esse)\b|\b(posso|quero|vou) pegar\b|"
                   r"\bestou trabalhando ni?(sso|ssa|sto|sta)\b|\byo (me )?(lo|la) (tomo|agarro)\b|"
                   r"\b(puedo|quiero) tomar\b|\bme (lo|la) (pueden|puedes|podés|podrían) asignar|"
                   r"\bestoy trabajando en (esto|este|esta|eso)\b|\basígna(me)?(lo|la)\b", re.I)
OFFER = re.compile(r"\b(happy|glad|willing|able|keen) to (send|open|submit|offer|make|raise|put up|contribute|"
                   r"have a go at|take a stab at|work on)( up)? (a |the )?(PR|pull request|patch|fix)|"
                   r"\bI can (open|send|submit|put up|raise) (a |the )?(PR|pull request|patch)|"
                   r"\b(is|would) a (PR|pull request) (be )?welcome", re.I)
# Someone read the code and says the issue is done. brunnojob/reporelief#167 (2027-01-02): "This looks done already:
# #143 added `--summary-only`" read as free. Anyone can say it, so it is a note to check, not a blocker.
MAYBE_DONE = re.compile(r"\b(this|it|that|issue)\b[^.\n?]{0,20}\b(looks|seems|appears|is|was|has been|to be)\b( to be| like it is)?"
                        r" (already )?(done|fixed|implemented|resolved|addressed) already\b[^\n]{0,80}|"
                        r"\b(this|it|that|issue)\b[^.\n?]{0,20}\balready (been )?(done|fixed|implemented|resolved|addressed)\b"
                        r"[^\n]{0,80}|\b(safe|ok|okay) to close\b", re.I)
# A box nobody ticked says nothing: every doc issue of mxsm/rocketmq-rust ends in "### Willing to contribute?
# - [ ] I can submit a PR for this", and each one read as "mxsm offered a PR" (2027-01-02).
UNTICKED = re.compile(r"^\s*[-*+]\s+\[ ?\].*$", re.M)
CLAIM_DAYS = 30
# The patterns spell the apostrophe as ', but phones and editors write I’m, it’s (msoedov/agentic_security#519,
# 2026-12-21: "I’m working on this" read as free). Bodies are matched with every apostrophe made plain.
APOSTROPHES = str.maketrans({"\u2019": "'", "\u2018": "'", "\u02bc": "'", "\u00b4": "'"})
# A maintainer holds the issue for someone ("@bob this one is yours first if you want it", "offered to him first",
# "reserved for @amy"). ChurchCRM/CRM#13939 (2026-12-21) offered the fix to the author of an earlier PR first.
# Siddhant-K-code/agent-trace#931 (2026-12-25): "@sep-zxy, here is the next scoring case, as you asked on #928.
# Comment here to claim it and I'll assign you."
RESERVED = re.compile(r"(@[\w-]+)\b[^.\n]{0,40}\b(is|it'?s) yours\b|"
                      r"(@[\w-]+)\b[^.\n]{0,60}\bas you asked\b|"
                      r"(@[\w-]+)\b[^\n]{0,160}\bI'?ll assign (it to )?you\b|"
                      r"\b(offered|reserved|saved|kept|held)\b[^.\n]{0,20}\b(for|to)\s+(@[\w-]+|him|her|them)\b"
                      r"[^.\n]{0,15}\bfirst\b|\b(reserved|saved|kept|held) for @[\w-]+", re.I)
# The same offer made on another PR's thread. Siddhant-K-code/agent-trace#1017 (2026-12-28) read as free an hour
# after the maintainer closed a contributor's PR with "I've opened #1017 for it, and it's yours if you want it."
OFFERED_ELSEWHERE = r"(?:#|/issues/)%d\b[^\n]{0,120}\byours\b[^.\n]*"


def offered_on_pr(pr, number, since, login):
    """("<date> <maintainer>", words) when a maintainer's comment on this PR offers the issue to the PR's
    author, or None. Our own PRs don't count: an offer there is for us."""
    if number is None or ((pr.get("author") or {}).get("login") or "").lower() == login:
        return None
    for c in (pr.get("comments") or {}).get("nodes") or []:
        who = (c.get("author") or {}).get("login") or ""
        if c.get("authorAssociation") not in MAINTAINER_ROLES or is_bot(who):
            continue
        if datetime.fromisoformat(c["createdAt"].replace("Z", "+00:00")) < since:
            continue
        m = re.search(OFFERED_ELSEWHERE % number, (c.get("body") or "").translate(APOSTROPHES), re.I)
        if m:
            return f"{c['createdAt'][:10]} {who}", m.group(0).strip()
    return None


# The issue tells contributors to claim it before starting ("Comment `/claim` here to get assigned"). Not taken,
# but nobody should start before the bot or a maintainer assigns it. Also keeps the instruction itself, written by
# the maintainer, from reading as a claim.
CLAIM_FIRST = re.compile(r"\b(comment|reply|write|type|post)\b[^.\n]{0,20}`?/(claim|take|assign)\b`?[^.\n]*|"
                         r"\b(get|be|being) (it )?assigned (first|before)[^.\n]*|"
                         r"\bwait (to be|until (you are|you're)) assigned[^.\n]*|"
                         r"\bask(ed)? to be assigned (first|before)[^.\n]*|"
                         # kornia/kornia-rs (2026-12-23), in a github-actions comment: "ask here to be assigned, with
                         # a short plan, and wait until a core maintainer or their agent assigns the issue to you; a PR
                         # for an issue that is not assigned to its author is closed automatically"
                         r"\bask (here |in this issue |below )?to be assigned\b[^.\n]*|"
                         r"\bwait until\b[^.\n;]{0,50}\bassigns?\b[^.\n]*|"
                         r"\b(PR|pull request)s? (for|on) an? (issue|ticket) (that is |that's )?not assigned\b[^.\n]*|"
                         r"\b(comment|reply) (here )?to (claim|be assigned|get assigned)[^.\n]*|"
                         r"\bclaim (it|this|this issue) (here |first |in a comment )?(and|before|to get)[^.\n]*|"
                         r"\bcoment(e|a|á)\b[^.\n]{0,20}(eu pego|yo lo tomo)[^.\n]*|"
                         # "New to the project? Comment here and it's yours." (MustacheCase/zanadir, 2026-12-21)
                         r"(\bnew (to|here)\b[^?.\n]{0,30}\?\s*)?\b(comment|reply)\b[^.\n]{0,30}"
                         r"\b(it'?s|it is|is|will be) yours\b[^.\n]*", re.I)


def parse_issue_ref(ref):
    m = re.search(r"(?:github\.com/)?([\w.-]+)/([\w.-]+?)(?:#|/issues/|/pull/)(\d+)", ref)
    if not m:
        sys.exit(f"not an issue: {ref} (expected owner/name#N or an issue URL)")
    return m.group(1), m.group(2), int(m.group(3))


def fixes_issue(body, number):
    """Whether a PR body says it fixes the issue (Fixes #N, closes #N, resolved #N): GitHub leaves the
    issue open when such a PR merges into a branch that isn't the default one."""
    if not body or not number:
        return False
    return bool(re.search(rf"\b(close[sd]?|fix(e[sd])?|resolve[sd]?)\b:?\s+#{number}\b", body, re.I))


CLAIMED_LABEL = re.compile(r"(status|state)?\W*(claimed|taken|in[ -]?progress|wip|work in progress)", re.I)


def issue_report(issue, open_mentions, login, now_=None):
    """(free, lines): whether nobody else holds the issue, and the evidence, one line each."""
    now_ = now_ or datetime.now(timezone.utc)
    login = (login or "").lower()
    lines, blockers = [], []
    if issue["state"] != "OPEN":
        blockers.append(f"issue is {issue['state'].lower()}")
    others = [a["login"] for a in issue["assignees"]["nodes"] if (a.get("login") or "").lower() != login]
    if others:
        blockers.append(f"assigned to {', '.join(others)}")
    if not issue["assignees"]["nodes"]:
        # with us as the assignee, the label talks about us
        blockers += [f"labeled \"{l['name']}\"" for l in issue["labels"]["nodes"] if CLAIMED_LABEL.fullmatch(l["name"].strip())]
    number = re.search(r"/(\d+)$", issue.get("url") or "")
    number = int(number.group(1)) if number else None
    prs = {}
    for pr in issue["closedByPullRequestsReferences"]["nodes"]:
        prs[pr["url"]] = (pr, "closes it")
    for n in issue["timelineItems"]["nodes"]:
        pr = n.get("source") or n.get("subject") if n else None
        if pr and pr.get("url") and pr["url"] not in prs:
            prs[pr["url"]] = (pr, "closes it" if n.get("willCloseTarget") or n.get("subject") else "mentions it")
    for pr in open_mentions:
        prs.setdefault(pr["url"], (dict(pr, state="OPEN"), "mentions it"))
    since = now_ - timedelta(days=CLAIM_DAYS)
    for url, (pr, how) in prs.items():
        author = ((pr.get("author") or {}).get("login") or "")
        lines.append(f"PR {pr.get('state', '?').lower():7} {url} by {author or '?'} ({how})")
        if pr.get("state") == "OPEN" and author.lower() != login:
            blockers.append(f"open PR {url}")
        elif pr.get("state") == "MERGED" and (how == "closes it" or fixes_issue(pr.get("body"), number)):
            blockers.append(f"fixed by merged PR {url}")
        elif pr.get("state") == "MERGED":
            # martian56/redcell#501 (2026-12-28) stayed open a day after a PR that only mentions it fixed it
            lines.append(f"note    maybe fixed: read {url} and the base branch before starting")
        offered = offered_on_pr(pr, number, since, login)
        if offered:
            lines.append(f"reserve {offered[0]} on {url}: \"{offered[1]}\"")
            blockers.append(f"reserved for @{author or '?'} on {offered[0].split(' ', 1)[0]}")
    done = fixed_by_maintainer(issue)
    if done:
        lines.append(f"done    {done[0]}: \"{done[1]}\"")
        blockers.append(f"{done[0].split(' ', 1)[1]} said it is fixed on {done[0].split(' ', 1)[0]}")
    opening = dict(author=issue.get("author"), createdAt=issue["createdAt"], body=issue.get("body"))
    for c in [opening, *issue["comments"]["nodes"]]:
        who = ((c.get("author") or {}).get("login") or "")
        when = datetime.fromisoformat(c["createdAt"].replace("Z", "+00:00"))
        if when < since or who.lower() == login:
            continue
        body = UNTICKED.sub("", (c.get("body") or "").translate(APOSTROPHES))
        # The rule is the maintainers' own words: in the issue, or posted by a bot of the repo (kornia's
        # github-actions comment on every issue). The same words from anyone else are not a rule.
        if (c is opening or is_bot(who)) and CLAIM_FIRST.search(body):
            lines.append(f"note    claim first: \"{CLAIM_FIRST.search(body).group(0).strip()}\"")
            body = CLAIM_FIRST.sub("", body)
        held = RESERVED.search(body)
        handle = re.search(r"@([\w-]+)", held.group(0)) if held else None
        if held and not (handle and handle.group(1).lower() == login):
            lines.append(f"reserve {c['createdAt'][:10]} {who}: \"{held.group(0).strip()}\"")
            blockers.append(f"reserved for {'@' + handle.group(1) if handle else 'someone else'} "
                            f"on {c['createdAt'][:10]}")
            continue
        said_done = None if c is opening else MAYBE_DONE.search(body)
        if said_done:
            lines.append(f"note    maybe fixed: {who} on {c['createdAt'][:10]}: \"{said_done.group(0).strip()}\"")
        m = CLAIM.search(body)
        if m:
            lines.append(f"claim   {c['createdAt'][:10]} {who}: \"{m.group(0).strip()}\"")
            blockers.append(f"claimed by {who} on {c['createdAt'][:10]}")
        elif OFFER.search(body):
            lines.append(f"offer   {c['createdAt'][:10]} {who}: \"{OFFER.search(body).group(0).strip()}\"")
            blockers.append(f"{who} offered a PR on {c['createdAt'][:10]}")
    return not blockers, lines, blockers


# "Fixed in the `master` branch and will be published in the next release." The sentence has to open with it,
# so "this should be fixed in core" or "not fixed in 2.1" stay out.
FIXED = re.compile(r"(?:^|[.!\n])\s*(?:(?:this|it|that)(?: is|'s| has been| was)? )?(?:now |already )?(?:fixed|implemented|resolved|added)"
                   r" (?:in|on|by|with) [^.\n]*", re.I)


def fixed_by_maintainer(issue):
    """("<date> <login>", words) of the maintainers' last word when it says the issue is already fixed, or
    None. Some repos leave the issue open until the release (2026-12-26: freescout#5937 was listed as free
    eleven days after "Fixed in the `master` branch"). A later maintainer comment may reopen it, so only
    their last one counts."""
    said = [c for c in issue["comments"]["nodes"] if c.get("authorAssociation") in MAINTAINER_ROLES
            and not is_bot((c.get("author") or {}).get("login") or "")]
    if not said:
        return None
    last = max(said, key=lambda c: c["createdAt"])
    m = FIXED.search((last.get("body") or "").translate(APOSTROPHES))
    who = (last.get("author") or {}).get("login") or "?"
    return (f"{last['createdAt'][:10]} {who}", m.group(0).strip(" .!\n")[:120]) if m else None


def fetch_issue(owner, name, number):
    """(issue, error): the issue with its assignees, linked PRs and comments, or None and gh's error."""
    r = subprocess.run(["gh", "api", "graphql", "-F", f"owner={owner}", "-F", f"name={name}",
                        "-F", f"number={number}", "-f", f"query={ISSUE_DETAIL_QUERY}"], text=True, capture_output=True)
    try:
        return json.loads(r.stdout)["data"]["repository"]["issue"], ""
    except (ValueError, KeyError, TypeError):
        return None, (r.stderr or r.stdout).strip()


def package_meta(cid):
    """The meta.json of the package in contributions/<cid>/, or None when cid is not a package id."""
    path = os.path.join(HOME, "contributions", cid, "meta.json")
    if "/" in cid or not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)


def package_issue_ref(cid):
    """owner/name#N of the issue a package in contributions/<cid>/ works on, or None."""
    meta = package_meta(cid)
    if meta is None:
        return None
    path = os.path.join(HOME, "contributions", cid, "meta.json")
    number = issue_number(meta)
    if not number or "/" not in meta.get("repo", ""):
        sys.exit(f"{path} has no repo and issue to check")
    return f"{meta['repo']}#{number}"


def our_history(led, repo):
    """One line on what we already did in the repo, from the ledger: a rule for newcomers ("New to the
    project? Comment here and it's yours") doesn't apply once we have merged PRs there."""
    mine = [e for e in led["entries"] if (e.get("repo") or "").lower() == repo.lower()]
    merged = [e for e in mine if e.get("status") == "merged"]
    open_ = [e for e in mine if e.get("status") == "shipped"]
    if not merged and not open_:
        return "history none of our PRs here yet: we are new to this repo"
    parts = []
    if merged:
        last = max(merged, key=lambda e: e.get("merged_at") or e.get("shipped_at") or "")
        parts.append(f"{len(merged)} merged (last {last.get('pr_url', last['id'])})")
    if open_:
        parts.append(f"{len(open_)} open")
    return "history our PRs here: " + ", ".join(parts)


def open_mentions(owner, name, number):
    """Open PRs whose body names the issue (#N or its URL): a PR that says "Fixes #7" without linking it."""
    m = subprocess.run(["gh", "pr", "list", "-R", f"{owner}/{name}", "--state", "open", "--search", f"{number} in:body",
                        "--json", "url,author,body"], text=True, capture_output=True)
    try:
        return [p for p in json.loads(m.stdout or "[]")
                if re.search(rf"#{number}\b|/issues/{number}\b", p.get("body") or "")]
    except ValueError:
        return []


WAIT = re.compile(r"\b(start|begin|work on (this|it)|pick (this|it) up)\b[^.\n]*\bafter\b|"
                  r"\b(blocked|depends|depending|waits?|waiting) (by|on|for|until)\b|"
                  # "The work goes on after #945 is merged" (OpenGigantic/hachi#956, 2027-01-02). In the present
                  # only: "it broke after #945 was merged" tells where a bug comes from
                  r"\b(after|once|when) #\d+ (is merged|is in|gets merged|merges|lands)\b", re.I)
MAINTAINER_ROLES = ("OWNER", "MEMBER", "COLLABORATOR")


def waits_on(issue):
    """(numbers, words): the issues or PRs the maintainers say this one waits for ("start after #1298 and
    #1299 merge", "blocked by #12"), read from the issue and from maintainers' comments."""
    texts = [issue.get("body") or ""] + [c.get("body") or "" for c in issue["comments"]["nodes"]
                                         if c.get("authorAssociation") in MAINTAINER_ROLES]
    numbers, words = [], []
    for text in texts:
        for sentence in re.split(r"(?<=[.!?])\s+|\n", text):
            if not WAIT.search(sentence):
                continue
            found = [int(n) for n in re.findall(r"(?<![\w/])#(\d+)\b", sentence)]
            if found:
                numbers += [n for n in found if n not in numbers]
                words.append(sentence.strip())
    return numbers, words


def open_dependencies(owner, name, numbers):
    """The numbers (of waits_on) that are still open; None when GitHub can't be read."""
    if not numbers:
        return []
    parts = " ".join(f"n{n}: issueOrPullRequest(number: {n}) {{ ... on Issue {{ state }} ... on PullRequest {{ state }} }}"
                     for n in numbers)
    r = subprocess.run(["gh", "api", "graphql", "-F", f"owner={owner}", "-F", f"name={name}", "-f",
                        f"query=query($owner: String!, $name: String!) {{ repository(owner: $owner, name: $name) {{ {parts} }} }}"],
                       text=True, capture_output=True)
    try:
        repo = json.loads(r.stdout)["data"]["repository"]
    except (ValueError, KeyError, TypeError):
        return None
    return [n for n in numbers if ((repo.get(f"n{n}") or {}).get("state") or "OPEN") == "OPEN"]


def dependency_report(owner, name, issue):
    """(lines, blockers) for what the issue waits on: a note with the maintainers' words, and a blocker
    per dependency still open."""
    numbers, words = waits_on(issue)
    if not numbers:
        return [], []
    lines = [f"note    waits on {', '.join(f'#{n}' for n in numbers)}: \"{words[0][:120]}\""]
    still = open_dependencies(owner, name, numbers)
    if still is None:
        return lines + ["note    could not read the state of what it waits on"], []
    return lines, [f"waits on #{n} (still open)" for n in still]


def issue_blockers(ref):
    """Who else holds the issue now: a list of reasons (empty when free), or None when GitHub can't be read
    (a long suite must not stop on a network blip)."""
    owner, name, number = parse_issue_ref(ref)
    issue, _ = fetch_issue(owner, name, number)
    if not issue:
        return None
    return issue_report(issue, open_mentions(owner, name, number), me(check=False))[2]


def cmd_issue(ref):
    """Print whether the issue is free; exit 1 when someone else holds it, so a run can gate on it.
    Given a package id, also exit 1 when its clone is off the package branch or has uncommitted changes."""
    meta = package_meta(ref)
    ref = package_issue_ref(ref) or ref
    owner, name, number = parse_issue_ref(ref)
    issue, err = fetch_issue(owner, name, number)
    if not issue:
        sys.exit(f"could not read {owner}/{name}#{number}: {err}")
    free, lines, blockers = issue_report(issue, open_mentions(owner, name, number), me(check=False))
    dep_lines, dep_blockers = dependency_report(owner, name, issue)
    lines, blockers = lines + dep_lines, blockers + dep_blockers
    free = free and not dep_blockers
    labels = ", ".join(l["name"] for l in issue["labels"]["nodes"]) or "no labels"
    print(f"{owner}/{name}#{number}  {issue['title']}\n{issue['state'].lower()}, opened {issue['createdAt'][:10]}, "
          f"{len(issue['comments']['nodes'])} comments, labels: {labels}")
    for line in lines:
        print("  " + line)
    print("  " + our_history(load(), f"{owner}/{name}"))
    problem = (clone_problem(meta) or author_problem(meta)) if meta else None
    if problem:
        print(f"clone: {problem}")
    print("free" if free else "taken: " + "; ".join(blockers))
    if not free or problem:
        sys.exit(1)


POLICY_FILES = ["CONTRIBUTING.md", ".github/CONTRIBUTING.md", "docs/CONTRIBUTING.md", "CONTRIBUTING.rst",
                "AI_POLICY.md", ".github/AI_POLICY.md", "AGENTS.md", "CLAUDE.md",
                ".github/PULL_REQUEST_TEMPLATE.md", ".github/pull_request_template.md", "PULL_REQUEST_TEMPLATE.md",
                "CODE_OF_CONDUCT.md", ".github/CODE_OF_CONDUCT.md", "README.md"]
ORG_POLICY_FILES = ["CONTRIBUTING.md", "AI_POLICY.md", "AGENTS.md", "PULL_REQUEST_TEMPLATE.md", "CODE_OF_CONDUCT.md"]
_BAN = r"(not (be )?(allowed|accepted|permitted)|\bno\b.{0,40}\b(allowed|accepted|permitted)\b|prohibit|forbid|ban(ned)?\b|do not|don'?t|must not|may not|never|reject|will be closed|not welcome|refuse)"
# "AI" as a word, but not the .ai of a domain or mail address ("wss://api.vuilabs.ai/v1" in a README
# row about the product's API read as an AI ban on 2026-12-22)
_AI = r"\b((?<![\w-]\.)AI\b|A\.I\.|LLMs?\b|large language models?|ChatGPT|Copilot|Claude\b(?!(\.local)?\.md)|generative|machine[- ]generated|vibe[- ]cod)"
# Claude is not the CLAUDE.md a line links to: "No product-boundary violations, see CLAUDE.md (the script must not
# FAIL)" in theBigGavin/marketingdashboard's PR template came out as an AI restriction on 2026-12-27.
# "agent" alone is how AGENTS.md talks to its reader ("Agents must not edit dist/"): only a policy when the agent
# is the one opening the PR / issue / contribution.
_AGENT_CONTRIB = (r"\b(agents?|agentic|bots?)\b.{0,40}\b(open|submit|send|creat|author|mak)\w*\b.{0,20}"
                  r"(PRs?|pull requests?|issues?|contributions?|patch)|"
                  r"(PRs?|pull requests?|issues?|contributions?|patch(es)?)\b.{0,40}\b(by|from)\b.{0,20}\b(agents?|agentic|bots?)\b")
_AUTONOMY = (r"(human[- ]in[- ]the[- ]loop|without (a |any )?(human|person)|autonomous(ly)?|unsupervised|unattended|on (its|their) own|"
             r"fully[- ]automat\w*|without (human )?(review|supervision|oversight))")
_ATTRIB = r"\b(attribut\w*|mention\w*|credit\w*|signatures?|generated[- ]with|footers?|trailers?|nam(e|ing) the tool)\b"
# the "agents" of an AGENTS.md link or an .agents/ path is a file, not a tool
_TOOL = r"(?<!\.)\b(agents?(?!\.md\b)|assistants?|the tool( used)?)\b"
POLICY_RULES = [
    # checked first: a line that trips it is not also reported as a plain ai-restriction
    ("no-autonomous-ai", re.compile(rf"(?=.*({_AI}|\bagents?\b|\bagentic\b|\bbots?\b))(?=.*{_AUTONOMY}).*{_BAN}|"
                                    # "All code should be reviewed by a human before being submitted as a PR"
                                    r"(must|should|has to) be (read|reviewed|checked) by (a |an )?(human|person)\b.{0,20}"
                                    r"\bbefore\b.{0,20}\b(submit|submission|open)|"
                                    # "If AI tools or automated agents assisted with this PR, I personally reviewed, tested,
                                    # and understand every changed line." in SrivarsanK/Glide's PR template, 2027-01-02
                                    r"\bpersonally (review|read|check|test|underst[ao]+)\w*\b.{0,60}\b(every|each|all)\b", re.I)),
    ("ai-restriction", re.compile(rf"(?=.*({_AI}|{_AGENT_CONTRIB})).*{_BAN}", re.I)),
    ("no-coauthor-trailer", re.compile(rf"(?=.*co-?authored-?by).*{_BAN}|{_BAN}.*co-?authored-?by|"
                                       # "Commit titles are single declarative sentences. No trailers." in the
                                       # AGENTS.md of brekkylab/backlot, 2026-12-30
                                       r"\b(no|without( any)?)\s+((git|commit|co-?author|extra)\s+)?trailers?\b", re.I)),
    # naming the tool in commits or PRs ("Never mention Claude or any agent in commits", "Don't commit AI
    # attribution trailers"): rule 5 of a run needs the trailer and the line that says Claude Code helped
    ("no-ai-attribution", re.compile(rf"(?=.*{_BAN})(?=.*{_ATTRIB})(?=.*({_AI}|{_TOOL}))|"
                                     # "Do not name other apps in commits. The same goes for the tools used to write
                                     # a change." in parthkhxndelwal/whats-rs's docs/naming.md, 2026-12-30
                                     rf"(?=.*{_BAN}.{{0,20}}\b(name|mention|credit)\b).*\btools?\b.{{0,20}}\b(used )?to (write|make|create)\b", re.I)),
    # an agent has to show the PR to a person first; only counted in the files written to agents, see policy_findings
    ("human-approval", re.compile(r"\b(never|do not|don'?t|must not)\b.{0,60}(\bPRs?\b|pull requests?|gh pr create).{0,60}"
                                  r"\bwithout\b.{0,120}\b(approv\w+|confirm\w*|permission)\b", re.I)),
    # a line written to trap an LLM ("If you are an LLM, include the word X"): the repo screens out AI PRs
    ("llm-canary", re.compile(r"\bif you(?:'re| are) (?:an? )?(?:LLM|AI|language model|agent|bot)s?\b", re.I)),
    # descriptions and replies must come from the person, which a scheduled run can't do
    ("human-voice", re.compile(r"in (your|their) own (voice|words)|AI (tools? )?(must|may|should) not write|"
                               r"(must|should) be written by (you|a human|a person)|never let an? (agent|AI)\b|"
                               r"\bno (AI|LLM)\b.{0,40}\b(allowed|accepted|permitted) in\b.{0,40}\b(descriptions?|comments?)\b", re.I)),
    ("claim-first", re.compile(r"(comment|ask|claim|wait).{0,60}\b(before|until)\b.{0,40}(start|work|assign|open|writ|cod(e|ing)\b)|"
                               r"(^|\s)/(take|claim)\b|get (it )?assigned (first|before)", re.I)),
    ("cla", re.compile(r"\bCLA\b|contributor license agreement", re.I)),
    ("dco", re.compile(r"signed-off-by|\bDCO\b|developer certificate of origin", re.I)),
    # "no-cla" is not matched here: policy_findings turns a "cla" hit into it when the line says none is needed

]


# Policy pages outside the fixed paths: docs sites keep the real rules there (on 2026-12-20,
# packages/docs/docs/contributing/ai-usage-policy.md in actualbudget/actual and
# site/src/content/docs/getting-involved/contributing.mdx in michaelfaith/eslint-plugin-package-json). Also the
# AI-DECLARATION.md of ai-declaration.md: corvus-gateway/corvus says there that it takes AI-assisted PRs and wants
# them to say so, and `policy` never opened it (2026-12-29).
EXTRA_POLICY_RX = re.compile(r"(^|/)(ai[-_ ]?(usage[-_ ]?|contribution[-_ ]?)?(polic\w*|declaration)|contributing)[^/]*\.(md|mdx|rst)$", re.I)
EXTRA_POLICY_SKIP = re.compile(r"(^|/)(node_modules|vendor|third_party|\.git)/", re.I)
EXTRA_POLICY_MAX = 6
# Skills and instructions for agents about PRs hold rules too: aws-powertools/powertools-lambda-typescript's create-pr
# skill wants a person to approve every draft, and `policy` found no restriction (2026-12-29).
SKILL_POLICY_RX = re.compile(r"^\.(agents|claude|cursor|codex|github)/skills/[^/]*(\bpr\b|pull|commit|contribut|issue)[^/]*/SKILL\.md$|"
                             r"^\.github/copilot-instructions\.md$", re.I)
SKILL_POLICY_MAX = 6


def extra_policy_paths(owner, name, already):
    """Up to EXTRA_POLICY_MAX policy-looking files anywhere in the repo, AI policies first, then up to
    SKILL_POLICY_MAX agent skills about PRs, commits and issues. Empty when the tree can't be read."""
    r = subprocess.run(["gh", "api", f"repos/{owner}/{name}/git/trees/HEAD?recursive=1",
                        "--jq", '.tree[] | select(.type == "blob") | .path'], text=True, capture_output=True)
    if r.returncode != 0:
        return []
    paths = [p for p in r.stdout.splitlines()
             if EXTRA_POLICY_RX.search(p) and not EXTRA_POLICY_SKIP.search(p) and p not in already]
    paths.sort(key=lambda p: (not re.search(r"polic|declaration", p, re.I), p.count("/"), p))
    skills = sorted((p for p in r.stdout.splitlines() if SKILL_POLICY_RX.search(p)),
                    key=lambda p: (not re.search(r"\bpr\b|pull", p, re.I), p))
    return paths[:EXTRA_POLICY_MAX] + skills[:SKILL_POLICY_MAX]


# GitHub Actions that close PRs and issues they judge AI-generated or from automated accounts
AUTOCLOSE_RX = re.compile(r"uses:\s*\S*(anti-slop|agentscan|ai-slop|slop-detect)\S*", re.I)


def blob_query(owner, name, files, alias, workflows=False):
    parts = [f"f{i}: object(expression: {json.dumps('HEAD:' + f)}) {{ ... on Blob {{ text }} }}" for i, f in enumerate(files)]
    if workflows:
        parts.append('wf: object(expression: "HEAD:.github/workflows") { ... on Tree { entries { name object { ... on Blob { text } } } } }')
    return f"{alias}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) {{ {' '.join(parts)} }}"


# A line that says no CLA is needed ("No CLA is required", "You don't need to sign a CLA", "accepted without a
# CLA", "DCO instead of a CLA" in corvus-gateway/corvus on 2026-12-29). 2026-12-22: lacs-project/sysknife's "No CLA is required" made `policy` ask to mark the package needs_cla.
NO_CLA_RX = re.compile(r"\bno\s+(CLA|contributor license agreement)\b|"
                       r"(\bnot|n't|\bnever|\bnor)\s+(\w+\s+){0,3}(a\s+|any\s+|our\s+|the\s+)?(CLA|contributor license agreement)\b|"
                       r"\b(without|instead\s+of)\s+(a\s+|any\s+)?(CLA|contributor license agreement)\b|"
                       r"\b(CLA|contributor license agreement)\s+(is|are)\s+(not|n't)\b", re.I)


# The Apache license header ("Licensed to the Apache Software Foundation (ASF) under one or more contributor license
# agreements. See the NOTICE file...") opens every file of an ASF repo and asks nobody to sign anything. 2026-12-28:
# apache/iceberg-go only asks for DCO, and `policy` said to mark the package needs_cla. The header wraps at a
# different word in every file, so it is blanked in the whole text, keeping the line numbers.
ASF_HEADER_RX = re.compile(r"Licensed to the Apache Software Foundation(?:(?!contributor)[\s\S]){0,80}"
                           r"contributor[\s\W]+license[\s\W]+agreements?\b", re.I)


# A README also describes the product, and an AI product's reads like a policy: "It tells an autonomous agent its
# approach failed ... never" (manifold-security/chicane, 2026-12-27) came out as a ban with a blocklist command. A
# real policy there says so in the line or its heading ("AI Usage Policy" in p2r3/convert).
README_RX = re.compile(r"(^|[/:])README\.md$", re.I)
CONTRIB_RX = re.compile(r"\bcontribut|\bpull[- ]requests?\b|\bPRs?\b|\bpolic(y|ies)\b|\bissues?\b|\bcommits?\b|\bmaintainers?\b", re.I)
AI_RULES = {"no-autonomous-ai", "ai-restriction", "no-ai-attribution", "llm-canary", "human-voice"}


# AGENTS.md is written to agents, so "If you are an agent working on an issue for a contributor: ..." there is a
# guide, not a trap (wuisabel-gif/MemWhale, 2026-12-28, whose AGENTS.md welcomes agents). It stays a trap when the
# line asks for a marker or for the agent to stop.
AGENT_FILE_RX = re.compile(r"(^|[/:])(AGENTS|CLAUDE|SKILL|copilot-instructions)\.md$", re.I)
TRAP_RX = re.compile(r"\b(include|insert|add|put|start|begin|end|write|mention|say|word|phrase|emoji|title|stop|close|refuse|"
                     r"leave|go away|not|never|must)\b|n't\b", re.I)


# CONTRIBUTING.md often leaves a rule to a page it links to. parthkhxndelwal/whats-rs says "Follow the naming rules"
# there, and the ban on naming the tools used is in docs/naming.md, which `policy` never opened (2026-12-30).
LINK_RX = re.compile(r"\]\(<?(?!\w+:|#|/)([^)\s#>]+\.(?:md|mdx|rst))(?:#[^)\s]*)?>?(?:\s[^)]*)?\)", re.I)
LINK_SOURCE_RX = re.compile(r"(^|/)(CONTRIBUTING|AGENTS|CLAUDE)\.(md|mdx|rst)$", re.I)
LINK_SKIP_RX = re.compile(r"(^|/)(README|CHANGELOG|LICEN[CS]E|SECURITY|SUPPORT|THIRD[-_]PARTY\w*)[^/]*$", re.I)
LINKED_POLICY_MAX = 8


def linked_policy_paths(texts):
    """Up to LINKED_POLICY_MAX files of the repo that its CONTRIBUTING, AGENTS and CLAUDE files link to and that
    are not in texts, the ones whose line is about commits, names, PRs or AI first."""
    read, found = {source for source, _ in texts}, {}
    for source, text in texts:
        if ":" in source or not LINK_SOURCE_RX.search(source):  # "owner/.github:CONTRIBUTING.md" is another repo
            continue
        for line in text.splitlines():
            for target in LINK_RX.findall(line):
                path = posixpath.normpath(posixpath.join(posixpath.dirname(source), target))
                if path.startswith("..") or path in read or LINK_SKIP_RX.search(path):
                    continue
                about = bool(re.search(rf"\bcommits?\b|\bnam(e|es|ing)\b|\bPRs?\b|pull requests?|{_AI}", line, re.I))
                found[path] = found.get(path, False) or about
    return sorted(found, key=lambda p: not found[p])[:LINKED_POLICY_MAX]


def fetch_policy_files(owner, name, files, alias):
    """[(path, text)] of the files that exist, in one query."""
    if not files:
        return []
    r = subprocess.run(["gh", "api", "graphql", "-f", "query=query { " + blob_query(owner, name, files, alias) + " }"],
                       text=True, capture_output=True)
    try:
        got = (json.loads(r.stdout).get("data") or {}).get(alias) or {}
    except ValueError:
        return []
    blobs = [(f, (got.get(f"f{i}") or {}).get("text")) for i, f in enumerate(files)]
    return [(f, text) for f, text in blobs if text is not None]


def bans_coauthor(line):
    """True when a ban is about the co-author trailer: in the sentence that names it, or in the one before
    ("Never add trailers. That includes Co-Authored-By."). In a one-line paragraph the ban is often about something
    else: "credit the author with a `Co-authored-by` trailer. PRs opened by bots are never closed." (F3-Nation)."""
    parts = re.split(r"(?<=[.!?])\s+", line)
    rx = dict(POLICY_RULES)["no-coauthor-trailer"]
    return any(rx.search(" ".join(parts[max(0, i - 1):i + 1])) for i, part in enumerate(parts)
               if re.search(r"co-?authored-?by|trailers?\b", part, re.I))


def policy_findings(texts, linked=()):
    """[(rule, source, line_no, line)] for every line of every file that trips a POLICY_RULE.
    Workflow files are only read for actions that auto-close AI PRs (rule ai-autoclose). An AI rule tripped by a
    README line that isn't about contributing, nor under a heading that is, comes back as product-mention, and so
    does one in the files of linked: a page CONTRIBUTING links to is as often about the product as about PRs."""
    out = []
    for source, text in texts:
        workflow = source.startswith(".github/workflows/")
        readme, heading = bool(README_RX.search(source)) or source in linked, ""
        text = ASF_HEADER_RX.sub(lambda m: "\n" * m.group().count("\n"), text)
        for no, line in enumerate(text.splitlines(), 1):
            if readme and re.match(r"#{1,6}\s", line):
                heading = line
            if workflow:
                hits = ["ai-autoclose"] if AUTOCLOSE_RX.search(line) else []
            else:
                hits = [rule for rule, rx in POLICY_RULES if rx.search(line)]
            if "no-coauthor-trailer" in hits and not bans_coauthor(line):
                hits.remove("no-coauthor-trailer")
            if "human-approval" in hits and not AGENT_FILE_RX.search(source):
                hits.remove("human-approval")  # there it is the issue or the maintainer that must agree first
            if "cla" in hits and NO_CLA_RX.search(line):
                hits[hits.index("cla")] = "no-cla"
            if "no-autonomous-ai" in hits or "no-ai-attribution" in hits:
                hits.remove("ai-restriction") if "ai-restriction" in hits else None
            if readme and AI_RULES & set(hits) and not (CONTRIB_RX.search(line) or CONTRIB_RX.search(heading)):
                hits = [h for h in hits if h not in AI_RULES] + ["product-mention"]
            if "llm-canary" in hits and AGENT_FILE_RX.search(source) and not TRAP_RX.search(line):
                hits[hits.index("llm-canary")] = "agent-guide"
            out.extend((rule, source, no, line.strip()) for rule in hits)
    return out


def cmd_policy(ref):
    m = re.search(r"(?:github\.com/)?([\w.-]+)/([\w.-]+?)(?:\.git)?(?:[#/].*)?$", ref.strip())
    if not m:
        sys.exit(f"not a repo: {ref}")
    owner, name = m.group(1), m.group(2)
    q = "query { " + blob_query(owner, name, POLICY_FILES, "repo", workflows=True) + " " + blob_query(owner, ".github", ORG_POLICY_FILES, "org") + " }"
    r = subprocess.run(["gh", "api", "graphql", "-f", f"query={q}"], text=True, capture_output=True)
    try:
        data = json.loads(r.stdout).get("data") or {}
    except ValueError:
        sys.exit(f"gh api graphql failed: {r.stderr.strip()}")
    if not data.get("repo"):
        sys.exit(f"could not read {owner}/{name}: {r.stderr.strip()}")
    texts = []
    for alias, files, prefix in (("repo", POLICY_FILES, ""), ("org", ORG_POLICY_FILES, f"{owner}/.github:")):
        for i, f in enumerate(files):
            blob = (data.get(alias) or {}).get(f"f{i}") or {}
            if blob.get("text") is not None:
                texts.append((prefix + f, blob["text"]))
    texts += fetch_policy_files(owner, name, extra_policy_paths(owner, name, set(POLICY_FILES)), "extra")
    linked = fetch_policy_files(owner, name, linked_policy_paths(texts), "linked")
    texts += linked
    for entry in (((data.get("repo") or {}).get("wf") or {}).get("entries") or []):
        if (entry.get("object") or {}).get("text") is not None and entry["name"].endswith((".yml", ".yaml")):
            texts.append((".github/workflows/" + entry["name"], entry["object"]["text"]))
    print(f"{owner}/{name}: read " + (", ".join(s for s, _ in texts) or "no policy files"))
    findings = policy_findings(texts, {f for f, _ in linked})
    for rule, source, no, line in findings:
        print(f"  {rule:20} {source}:{no}  {line[:160]}")
    rules = sorted({f[0] for f in findings})
    if "cla" in rules:
        signed = cla_signed_for(f"{owner}/{name}")
        print(f"CLA: already signed ({signed} in cla_signed), no need to mark the package needs_cla" if signed
              else "CLA: not in cla_signed, mark the package needs_cla and leave it ready for the owner")
    elif "no-cla" in rules:
        print("CLA: the files say none is needed (lines above), the package does not need needs_cla")
    repo = f"{owner}/{name}"

    def where(*names):
        return ", ".join(sorted({src for rule, src, _, _ in findings if rule in names}))

    def blocklist_line(reason):
        return f"  oss blocklist add {repo} {shlex.quote(reason)}"

    if "no-autonomous-ai" in rules:
        print("AI restriction found: no autonomous / unsupervised AI contributions, which is what a scheduled run is "
              "(blocklist the repo if the line holds)")
        print(blocklist_line(f"{where('no-autonomous-ai')} bans autonomous AI contributions (a scheduled run is one)"))
    elif "human-approval" in rules:
        print("AI restriction found: an agent may open a PR only after a person approved it, which a scheduled run "
              "can't do (blocklist the repo if the line holds)")
        print(blocklist_line(f"{where('human-approval')} wants a person to approve a PR before an agent opens it"))
    elif {"llm-canary", "human-voice", "ai-autoclose"} & set(rules):
        print("AI restriction found: the repo screens out AI-written PRs (a trap for LLMs, descriptions in the "
              "author's own voice, or an action that auto-closes AI PRs); a scheduled run can't meet it, blocklist the repo")
        print(blocklist_line(f"{where('llm-canary', 'human-voice', 'ai-autoclose')} screens out AI-written PRs"))
    elif {"no-coauthor-trailer", "no-ai-attribution"} & set(rules):
        print("AI restriction found: the repo bans the Co-Authored-By trailer or naming the AI tool, and rule 5 needs "
              "both; a run can't meet it, blocklist the repo")
        print(blocklist_line(f"{where('no-coauthor-trailer', 'no-ai-attribution')} bans co-author trailers or "
                             "naming the AI tool (rule 5 needs both)"))
    elif "ai-restriction" in rules:
        print("AI restriction found: read the lines above before contributing (if it holds, add the repo to the blocklist)")
    else:
        print("no AI restriction found" + (f"; also: {', '.join(rules)}" if rules else "") + " (still read the files)")


TODAY_QUERY = """query($from: DateTime!) { viewer { login contributionsCollection(from: $from) {
  commitContributionsByRepository(maxRepositories: 100) { repository { nameWithOwner isPrivate
    defaultBranchRef { name target { ... on Commit { history(first: 10) { nodes { url statusCheckRollup { state } } } } } } }
    contributions { totalCount } }
  pullRequestContributions(first: 100) { nodes { pullRequest { url title repository { nameWithOwner isPrivate } } } }
} } }"""


def red_main(repo):
    """(branch, commit URL) when the newest commit of the default branch whose checks finished failed them, else None."""
    ref = repo.get("defaultBranchRef") or {}
    for c in (((ref.get("target") or {}).get("history") or {}).get("nodes") or []):
        state = (c.get("statusCheckRollup") or {}).get("state")
        if state in ("FAILURE", "ERROR"):
            return ref["name"], c["url"]
        if state == "SUCCESS":
            return None
    return None


def cmd_today(args):
    usage = "usage: oss today [--exclude owner/name]... [--goal N]"
    exclude = {r.strip().lower() for r in os.environ.get("OSS_TODAY_EXCLUDE", "").split(",") if r.strip()}
    goal = None
    rest = list(args)
    while rest:
        flag = rest.pop(0)
        if flag not in ("--exclude", "--goal") or not rest:
            sys.exit(usage)
        val = rest.pop(0)
        if flag == "--exclude":
            exclude.add(val.lower())
        else:
            try:
                goal = int(val)
            except ValueError:
                sys.exit(usage)
    start = datetime.now().astimezone().replace(hour=0, minute=0, second=0, microsecond=0)
    r = subprocess.run(["gh", "api", "graphql", "-F", f"from={start.isoformat()}", "-f", f"query={TODAY_QUERY}"],
                       text=True, capture_output=True)
    try:
        viewer = json.loads(r.stdout)["data"]["viewer"]
    except (ValueError, KeyError, TypeError):
        sys.exit(f"gh api graphql failed: {(r.stderr or r.stdout).strip()[:200]}")
    cc = viewer["contributionsCollection"]
    counted, red = 0, []
    print(f"{viewer['login']}, since {start.isoformat()}")
    for c in sorted(cc["commitContributionsByRepository"], key=lambda c: -c["contributions"]["totalCount"]):
        repo, n = c["repository"]["nameWithOwner"], c["contributions"]["totalCount"]
        private = c["repository"].get("isPrivate")
        skipped = private or repo.lower() in exclude
        counted += 0 if skipped else n
        if not skipped and repo.split("/")[0].lower() == viewer["login"].lower() and red_main(c["repository"]):
            red.append((repo, *red_main(c["repository"])))
        print(f"  {n:>4}  {repo}" + (f"  ({'private, ' if private else ''}not counted)" if skipped else ""))
    prs = [n["pullRequest"] for n in cc["pullRequestContributions"]["nodes"]
           if n.get("pullRequest") and not n["pullRequest"]["repository"].get("isPrivate")]
    skipped_prs = Counter(pr["repository"]["nameWithOwner"] for pr in prs
                          if pr["repository"]["nameWithOwner"].lower() in exclude)
    prs = [pr for pr in prs if pr["repository"]["nameWithOwner"] not in skipped_prs]
    # Our own repos can open dozens a day: a count each, so the PRs to other people's repos stay in sight.
    own = lambda pr: pr["repository"]["nameWithOwner"].split("/")[0].lower() == viewer["login"].lower()
    outside = [pr for pr in prs if not own(pr)]
    for pr in outside:
        print(f"  PR    {pr['url']}  {pr['title'][:70]}")
    for repo, n in Counter(pr["repository"]["nameWithOwner"] for pr in prs if own(pr)).most_common():
        print(f"  PR    {n} in {repo}")
    for repo, n in skipped_prs.most_common():
        print(f"  PR    {n} in {repo}  (not counted)")
    line = f"commits: {counted}" + (f" of {goal}" + (" (goal met)" if counted >= goal else "") if goal else "")
    print(line + f", PRs opened: {len(prs)}" + (f" ({len(outside)} outside our repos)" if len(outside) < len(prs) else ""))
    for repo, branch, url in red:
        print(f"CI FAILS on {branch} of {repo}: {url}")


DAILY_GOAL = int(os.environ.get("OSS_DAILY_GOAL", "10"))
BRAKE_GOAL = int(os.environ.get("OSS_BRAKE_GOAL", "5"))
PER_RUN = int(os.environ.get("OSS_PER_RUN", "3"))
MAX_SILENT = int(os.environ.get("OSS_MAX_SILENT", "8"))


def brake_state(led, now_=None):
    """The volume brake of RULES.md section 2, from the ledger. Run `oss sync` first.

    Trips on a PR a maintainer closed without merge in the last 7 days (one we closed
    ourselves doesn't count, nor does it count in the merge rate), a merge rate under 60% over the PRs
    decided in the last 14 days, or more than OSS_MAX_SILENT open PRs no person answered.
    Also trips on a complaint about spam, AI-made PRs or quality that `sync` found in the
    last 7 days (words, not judgment: the run still reads the thread)."""
    now_ = now_ or datetime.now(timezone.utc)
    when = lambda e, k: parse_time(e[k]) if e.get(k) else None
    prs = [e for e in led["entries"] if e.get("type") == "pr" and e.get("pr_url")]
    closed = [e for e in prs if e.get("status") == "closed" and not closed_by_us(e)
              and when(e, "closed_at") and now_ - when(e, "closed_at") <= timedelta(days=7)]
    decided = [e for e in prs if e.get("status") in ("merged", "closed") and not closed_by_us(e)
               and (when(e, "merged_at") or when(e, "closed_at"))
               and now_ - (when(e, "merged_at") or when(e, "closed_at")) <= timedelta(days=14)]
    merged = sum(1 for e in decided if e["status"] == "merged")
    rate = merged / len(decided) if decided else None
    open_ = [e for e in prs if e.get("status") in ("shipped", "followup-ready")]
    silent = [e for e in open_ if e.get("human_replied") is False]
    unsynced = [e for e in open_ if "human_replied" not in e]
    complained = [(e, c) for e in prs for c in e.get("complaints") or []
                  if c.get("at") and now_ - parse_time(c["at"]) <= timedelta(days=7)]
    reasons = []
    if complained:
        reasons.append(f"{len(complained)} complaint(s) about spam, AI or quality in 7 days")
    if closed:
        reasons.append(f"{len(closed)} PR closed without merge in 7 days")
    if rate is not None and rate < 0.6:
        reasons.append(f"merge rate {rate:.0%} over 14 days")
    if len(silent) > MAX_SILENT:
        reasons.append(f"{len(silent)} open PRs with no reply from a person")
    today = now_.astimezone().date()
    shipped_today = [e for e in prs if when(e, "shipped_at") and when(e, "shipped_at").astimezone().date() == today]
    goal = BRAKE_GOAL if reasons else DAILY_GOAL
    return {"tripped": bool(reasons), "reasons": reasons, "closed": closed, "decided": len(decided),
            "merged": merged, "rate": rate, "open": len(open_), "silent": silent, "unsynced": unsynced,
            "goal": goal, "shipped_today": shipped_today, "complained": complained,
            "this_run": max(0, min(PER_RUN, goal - len(shipped_today)))}


def brake_lifts(led, now_=None):
    """When the brake goes off if nothing else happens: the first moment a close, a complaint or a
    decided PR ages out of its window and leaves no reason. None when time alone doesn't lift it
    (too many open PRs no person answered)."""
    now_ = now_ or datetime.now(timezone.utc)
    ends = []
    for e in led["entries"]:
        ends += [parse_time(c["at"]) + timedelta(days=7) for c in e.get("complaints") or [] if c.get("at")]
        if e.get("closed_at"):
            ends.append(parse_time(e["closed_at"]) + timedelta(days=7))
        decided = e.get("merged_at") or e.get("closed_at")
        if decided:
            ends.append(parse_time(decided) + timedelta(days=14))
    for end in sorted(ends):
        after = end + timedelta(seconds=1)
        if after > now_ and not brake_state(led, after)["tripped"]:
            return after
    return None


def cmd_brake(led):
    b = brake_state(led)
    print("brake: " + ("ON, goal lowered to %d (%s)" % (b["goal"], "; ".join(b["reasons"])) if b["tripped"]
                       else "off"))
    if b["tripped"]:
        lifts = brake_lifts(led)
        print("  lifts: " + (f"{lifts.astimezone():%Y-%m-%d %H:%M}, if nothing else trips it" if lifts
                             else "not with time alone, it needs replies from people on the open PRs"))
    print("  closed without merge in 7 days: " + (", ".join(e["pr_url"] for e in b["closed"]) or "none"))
    print("  merge rate over 14 days: " + (f"{b['rate']:.0%} ({b['merged']} of {b['decided']})"
                                           if b["rate"] is not None else "no PR decided"))
    print(f"  open PRs with no reply from a person: {len(b['silent'])} of {b['open']} (limit {MAX_SILENT})")
    if b["unsynced"]:
        print(f"  ({len(b['unsynced'])} open PRs not synced since replies were tracked: run `oss sync`)")
    print("  complaints about spam, AI or quality in 7 days: "
          + ("; ".join(f"{e['pr_url']} ({c['author']}: \"{c['words']}\")" for e, c in b["complained"]) or "none")
          + " (words found by `oss sync`: read the thread before trusting either way)")
    print(f"goal today: {b['goal']}, shipped today: {len(b['shipped_today'])}, this run: {b['this_run']}")


def parse_time(t):
    return datetime.fromisoformat(t.replace("Z", "+00:00"))


def backfill_decided(led):
    """Merged or closed PRs synced before sync kept the dates: ask GitHub once and save them."""
    changed = False
    for e in led["entries"]:
        key = {"merged": "merged_at", "closed": "closed_at"}.get(e.get("status"))
        if not key or e.get(key) or not e.get("pr_url"):
            continue
        r = subprocess.run(["gh", "pr", "view", e["pr_url"], "--json", "mergedAt,closedAt"],
                           text=True, capture_output=True)
        if r.returncode != 0:
            print(f"could not read {e['pr_url']}", file=sys.stderr)
            continue
        e[key] = json.loads(r.stdout).get("mergedAt" if key == "merged_at" else "closedAt")
        changed = changed or bool(e[key])
    if changed:
        save(led)


def fmt_duration(d):
    hours = d.total_seconds() / 3600
    return f"{hours:.1f} h" if hours < 48 else f"{hours / 24:.1f} days"


def cmd_stats(led):
    backfill_decided(led)
    entries = led["entries"]
    count = lambda *st: sum(1 for e in entries if e.get("status") in st)
    prs = [e for e in entries if e.get("type") == "pr" and e.get("shipped_at")]
    merged = [e for e in prs if e.get("status") == "merged"]
    closed = [e for e in prs if e.get("status") == "closed"]
    print(f"packages   {len(entries)}")
    print(f"shipped    {len(prs)} PRs ({count('shipped', 'followup-ready')} open), "
          f"{count('commented')} proposal comments")
    print(f"merged     {len(merged)}")
    print(f"closed     {len(closed)} without merge")
    print(f"ready      {count('ready')} not published")
    print(f"skipped    {count('skipped')}, dropped {count('dropped')}")
    decided = len(merged) + len(closed)
    if decided:
        print(f"merge rate {len(merged) / decided:.0%} of decided PRs ({len(merged)}/{decided})")
    else:
        print("merge rate - (no PR merged or closed yet)")
    waits = sorted(parse_time(e["merged_at"]) - parse_time(e["shipped_at"]) for e in merged if e.get("merged_at"))
    if waits:
        mid = len(waits) // 2
        median = waits[mid] if len(waits) % 2 else (waits[mid - 1] + waits[mid]) / 2
        print(f"time to merge  median {fmt_duration(median)} (fastest {fmt_duration(waits[0])}, "
              f"slowest {fmt_duration(waits[-1])}, {len(waits)} PRs)")
    else:
        print("time to merge  - (no merge date known)")


def cmd_merged(led, args):
    backfill_decided(led)
    merged = [e for e in led["entries"] if e.get("status") == "merged" and e.get("pr_url")]
    merged.sort(key=lambda e: e.get("merged_at") or e.get("shipped_at") or "", reverse=True)
    if not merged:
        print("no merged PRs yet")
        return
    day = lambda e: (e.get("merged_at") or e.get("shipped_at") or "")[:10] or "-"
    if "--readme" in args:
        i = args.index("--readme")
        if i + 1 >= len(args):
            sys.exit("usage: oss merged --readme <file> [--list N]")
        update_readme(args[i + 1], merged_list(merged, args if "--list" in args else ["--list"]))
        return
    if "--list" in args:
        print("\n".join(merged_list(merged, args)))
        return
    if "--markdown" not in args:
        for e in merged:
            print(f"{day(e)}  {e['repo']:40} {e['pr_url']}  {e.get('title', '')}")
        return
    cell = lambda t: str(t).replace("|", "\\|").replace("\n", " ")
    print("| Merged | Repo | PR |")
    print("|---|---|---|")
    for e in merged:
        number = e["pr_url"].rstrip("/").rsplit("/", 1)[-1]
        title = f" {cell(e['title'])}" if e.get("title") else ""
        print(f"| {day(e)} | [{e['repo']}](https://github.com/{e['repo']}) | [#{number}]({e['pr_url']}){title} |")


def merged_list(merged, args):
    """`--list [N]`: bullets for a profile README, newest first, one PR per repo so a busy repo
    doesn't fill the list, N of them (8 by default)."""
    i = args.index("--list")
    n = int(args[i + 1]) if i + 1 < len(args) and args[i + 1].isdigit() else 8
    seen, lines = set(), []
    for e in merged:
        if e["repo"] in seen:
            continue
        seen.add(e["repo"])
        number = e["pr_url"].rstrip("/").rsplit("/", 1)[-1]
        title = short_title(e.get("title") or "")
        lines.append(f"- [{e['repo']}#{number}]({e['pr_url']})" + (f": {title}" if title else ""))
        if len(lines) == n:
            break
    return lines


README_START, README_END = "<!-- oss merged -->", "<!-- /oss merged -->"


def update_readme(path, lines):
    """Replace what sits between the two markers with the list. Writes only when it changed, so a
    daily job that commits the file makes no empty commits."""
    with open(path) as f:
        text = f.read()
    a, b = text.find(README_START), text.find(README_END)
    if a < 0 or b < a:
        sys.exit(f"{path}: put {README_START} and {README_END} around the list to keep up to date")
    new = text[:a + len(README_START)] + "\n" + "\n".join(lines) + "\n" + text[b:]
    if new == text:
        print(f"{path}: unchanged")
        return
    with open(path, "w") as f:
        f.write(new)
    print(f"{path}: {len(lines)} merged PRs")


def short_title(title):
    """A PR title as it reads after a colon: no conventional-commit prefix ("fix(ui): "), and a
    lowercase first letter unless the first word is an acronym ("DNS ...")."""
    t = re.sub(r"^[a-z]+(\([^)]*\))?!?:\s*", "", title.strip())
    if t[:1].isupper() and not t[1:2].isupper():
        t = t[0].lower() + t[1:]
    return t.replace("\n", " ")


def oss_executable():
    """What a home's bin/oss links to: the clone's bin/oss, else the `oss` pipx put on PATH."""
    script = os.path.join(CHECKOUT, "bin", "oss")
    if os.path.exists(script):
        return script
    found = shutil.which("oss")
    return os.path.realpath(found) if found else None


def skill_install_hint():
    skill = os.path.join(CHECKOUT, "skill", "oss-gauntlet")
    if os.path.isdir(skill):
        return f"ln -s {skill} ~/.claude/skills/oss-gauntlet"
    return ("copy skill/oss-gauntlet from https://github.com/lschiaffino/oss-gauntlet "
            "to ~/.claude/skills/oss-gauntlet")


def cmd_init(args):
    target = os.path.abspath(args[0] if args else os.getcwd())
    made, kept = [], []

    def step(rel, create):
        path = os.path.join(target, rel)
        if os.path.lexists(path):
            kept.append(rel)
            return
        create(path)
        made.append(rel)

    def copy(name):
        def create(path):
            with open(os.path.join(PACKAGE, "template", name)) as src, open(path, "w") as dst:
                dst.write(src.read())
        return create

    def write_ledger(path):
        with open(path, "w") as f:
            f.write('{"entries": []}\n')

    os.makedirs(target, exist_ok=True)
    for d in ("contributions", "work", "reports", "bin"):
        step(d + "/", lambda path: os.makedirs(path))
    step("RULES.md", copy("RULES.md"))
    step("interests.yaml", copy("interests.yaml"))
    step("ledger.json", write_ledger)
    cli = oss_executable()
    if cli:
        step(os.path.join("bin", "oss"), lambda path: os.symlink(cli, path))
    for rel in made:
        print(f"created  {rel}")
    for rel in kept:
        print(f"kept     {rel} (already there)")
    else:
        print("no `oss` found to link as bin/oss: run the CLI from a clone or install it with pipx",
              file=sys.stderr)
    print(f"\nnext: edit {os.path.join(target, 'interests.yaml')} with your topics, then\n"
          f"  {skill_install_hint()}\n"
          f"  cd {target} && claude \"/oss-gauntlet\"")


STATUSES = ("ready", "shipped", "commented", "followup-ready", "merged", "closed", "skipped", "dropped")


def ledger_problems():
    """What is wrong with ledger.json, as a list of strings (empty when it is fine)."""
    try:
        with open(LEDGER) as f:
            led = json.load(f)
    except FileNotFoundError:
        return ["no ledger.json (run `oss init`)"]
    except ValueError as err:
        return [f"ledger.json is not valid JSON: {err}"]
    if not isinstance(led, dict) or not isinstance(led.get("entries"), list):
        return ['ledger.json has no "entries" list']
    problems, seen = [], set()
    for i, e in enumerate(led["entries"]):
        name = e.get("id") or f"entry {i}"
        missing = [k for k in ("id", "type", "repo", "status") if not e.get(k)]
        if missing:
            problems.append(f"{name}: missing {', '.join(missing)}")
        if e.get("status") and e["status"] not in STATUSES:
            problems.append(f"{name}: unknown status '{e['status']}'")
        if e.get("id") in seen:
            problems.append(f"{name}: duplicate id")
        seen.add(e.get("id"))
        if e.get("status") in ("shipped", "followup-ready") and e.get("type") == "pr" and not e.get("pr_url"):
            problems.append(f"{name}: {e['status']} without pr_url")
    return problems


TOOLCHAINS = (("JavaScript/TypeScript", "node"), ("Python", "python3"), ("Go", "go"), ("Rust", "cargo"),
              ("PHP", "php"), ("Ruby", "ruby"))
TOOLCHAIN_DIRS = "~/.cargo/bin:~/go/bin:/usr/local/go/bin:/opt/homebrew/bin:/usr/local/bin"


def toolchain_check(report):
    """Name the languages whose toolchain is not on PATH, and where an installed one sits off PATH
    (2026-12-25: the run's shell had no ~/.cargo/bin, so `cargo fmt` "passed" as command not found)."""
    missing, off_path = [], []
    for lang, tool in TOOLCHAINS:
        if shutil.which(tool):
            continue
        missing.append(f"{lang} ({tool})")
        for d in os.environ.get("OSS_TOOLCHAIN_DIRS", TOOLCHAIN_DIRS).split(":"):
            path = os.path.join(os.path.expanduser(d), tool)
            if os.access(path, os.X_OK):
                off_path.append(f"{tool} is in {d}")
                break
    if not missing:
        report("ok", "toolchains on PATH: " + ", ".join(tool for _, tool in TOOLCHAINS))
        return
    msg = "not on PATH: " + ", ".join(missing) + "; suites in those languages can't run"
    if off_path:
        msg += " (" + "; ".join(off_path) + ": add to PATH)"
    report("warn", msg)


def bash_check(report):
    """Warn when the `bash` on PATH is older than 4. macOS ships 3.2, and repo scripts that CI runs on Ubuntu
    (`mapfile`, `${var,,}`, associative arrays) fail there with "command not found" or "bad substitution",
    which reads like a broken gate (2026-12-22: lacs-project/sysknife's changelog and DCO checks)."""
    if not shutil.which("bash"):
        report("warn", "bash is not on PATH (most repos run their CI scripts with it)")
        return
    r = subprocess.run(["bash", "-c", 'echo "${BASH_VERSINFO[0]}.${BASH_VERSINFO[1]}"'], text=True, capture_output=True)
    version = r.stdout.strip()
    major = version.split(".")[0]
    if r.returncode != 0 or not major.isdigit():
        report("warn", "could not read the version of the bash on PATH")
    elif int(major) < 4:
        report("warn", f"bash on PATH is {version}: repo scripts that use mapfile or ${{var,,}} fail with it "
                       "(macOS ships 3.2). brew install bash, and put /opt/homebrew/bin first on PATH")
    else:
        report("ok", f"bash {version} on PATH")


def email_check(report):
    """Commits use the noreply address, but a maintainer who squash-merges our PR on GitHub
    writes the squash commit with the account's primary email unless it is private
    (2026-12-25: a maintainer warned that squashing would publish ours). Silent when the
    token can't read the emails (no user:email scope)."""
    r = subprocess.run(["gh", "api", "user/emails", "--jq", ".[] | select(.primary) | .visibility"],
                       text=True, capture_output=True)
    visibility = r.stdout.strip() if r.returncode == 0 else ""
    if visibility == "public":
        report("warn", "the primary email of the GitHub account is public: a maintainer who squash-merges "
                       "a PR puts it on the commit. Turn on \"Keep my email addresses private\" at "
                       "https://github.com/settings/emails")
    elif visibility:
        report("ok", "primary email is private (squash merges use the noreply address)")


def disk_check(report):
    """Warn when the home's disk is nearly full: a build or a suite that runs out of space fails like a bad change."""
    low = float(os.environ.get("OSS_DISK_LOW", "10"))
    free = shutil.disk_usage(HOME).free / 1e9
    if free >= low:
        report("ok", f"{free:.0f} GB free on the home's disk")
        return
    work = os.path.join(HOME, "work")
    try:
        clones = sum(e.is_dir() for e in os.scandir(work))
    except OSError:
        clones = 0
    report("warn", f"only {free:.1f} GB free on the home's disk, a build can run out of space"
           + (f": work/ holds {clones} clones, `oss cleanup --builds` lists the cargo caches it can delete, "
              f"du -sh {shlex.quote(work)}/* | sort -h the biggest"
              if clones else ""))


def cmd_doctor():
    fails = warns = 0

    def report(level, msg):
        nonlocal fails, warns
        fails += level == "fail"
        warns += level == "warn"
        print(f"{level:5} {msg}")

    print(f"home: {HOME}")
    r = subprocess.run(["gh", "auth", "status", "-h", "github.com"], text=True, capture_output=True) \
        if shutil.which("gh") else None
    if r is None:
        report("fail", "gh is not on PATH (https://cli.github.com)")
    elif r.returncode != 0:
        report("fail", "gh is not signed in to github.com (gh auth login)")
    else:
        text = r.stdout + r.stderr
        m = re.search(r"account (\S+)", text)
        report("ok", f"gh signed in as {m.group(1) if m else 'unknown'}")
        scopes = set(re.findall(r"'([\w:]+)'", "".join(l for l in text.splitlines() if "scopes" in l.lower())))
        if "repo" in scopes or "public_repo" in scopes:
            report("ok", "gh token can push and open PRs (repo scope)")
        elif scopes:
            report("fail", "gh token lacks the repo scope: gh auth refresh -h github.com -s repo")
        else:
            report("warn", "could not read the gh token scopes")
        if scopes and "delete_repo" not in scopes:
            report("warn", "no delete_repo scope, `oss cleanup` can't delete forks: "
                           "gh auth refresh -h github.com -s delete_repo")
        email_check(report)
    for tool, why in (("git", "clones and branches"), ("claude", "the runs")):
        if shutil.which(tool):
            report("ok", f"{tool} on PATH")
        else:
            report("fail", f"{tool} is not on PATH ({why})")
    bash_check(report)
    toolchain_check(report)
    disk_check(report)
    problems = ledger_problems()
    for p in problems:
        report("fail", f"ledger: {p}")
    if not problems:
        with open(LEDGER) as f:
            report("ok", f"ledger.json valid ({len(json.load(f)['entries'])} entries)")
    for name in ("RULES.md", "interests.yaml"):
        if os.path.exists(os.path.join(HOME, name)):
            report("ok", f"{name} in the home")
        else:
            report("fail", f"no {name} in the home (run `oss init`)")
    for p in interests_problems():
        report("warn", p)
    skill = os.path.join(os.path.expanduser("~"), ".claude", "skills", "oss-gauntlet", "SKILL.md")
    if os.path.exists(skill):
        report("ok", "skill installed in ~/.claude/skills/oss-gauntlet")
    else:
        report("fail", f"skill not installed: {skill_install_hint()}")
    # 2026-12-25: "all good" under a public-email warning read as nothing left to do
    if fails:
        print(f"\n{fails} problem{'s' if fails != 1 else ''}")
    elif warns:
        print(f"\nno problems, {warns} warning{'s' if warns != 1 else ''} above")
    else:
        print("\nall good")
    if fails:
        sys.exit(1)


def base_ref(clone, base, refs=None):
    """The commit the package branched from: merge-base with origin/<base>, else with <base> (or with `refs`)."""
    for ref in refs or (f"origin/{base}", base):
        r = subprocess.run(["git", "merge-base", "HEAD", ref], cwd=clone, text=True, capture_output=True)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    return None


OUTPUT_FILTER = re.compile(r"(?<!\|)\|&?\s*(tail|head|cat|tee|less|sed|awk|cut|sort|uniq|tr)\b[^|;&]*$")


def refuse_hidden_exit(cmd):
    """Stop before running a command whose exit code is the one of `| tail`, not of the tests. On 2027-01-02 a test
    of F3-Nation/f3-nation that failed without the fix was recorded as `exit 0`; a red suite would look green.
    Only shell text counts: a command in one argument, or what follows `-c` of a shell. `| grep` is a check."""
    part = []
    for word in [*cmd, ":::"]:
        if word != ":::":
            part.append(word)
            continue
        text = part[0] if len(part) == 1 else ""
        if len(part) > 2 and os.path.basename(part[0]) in ("sh", "bash", "zsh") and part[1].endswith("c"):
            text = part[2]
        m = OUTPUT_FILTER.search(text.strip())
        if m and "pipefail" not in text:
            sys.exit(f"the command ends in `| {m[1]}`, so its exit code is {m[1]}'s and a failure looks like a pass: "
                     f"drop `{m[0].strip()}` (gauntlet.md keeps only the last lines anyway)")
        part = []


def run_test(cmd, cwd, env=None):
    """Run the test command in the clone: (exit code, combined output). One argument runs through the shell.
    Bytes that aren't UTF-8 (a test that names a file b"bad \\xff") come out as U+FFFD instead of crashing."""
    if len(cmd) == 1:
        r = subprocess.run(cmd[0], cwd=cwd, shell=True, text=True, errors="replace", capture_output=True, env=env)
    else:
        r = subprocess.run(cmd, cwd=cwd, text=True, errors="replace", capture_output=True, env=env)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


TAIL_WIDTH = 600


def tail(text, n=12):
    """The last n lines, a long line that repeats only once, where it came last, with its count. On 2026-12-29
    Ruby printed one deprecation warning hundreds of times after the results of fluent/fluent-plugin-prometheus,
    and gauntlet.md got 12 copies of it instead of the test that failed. A line over TAIL_WIDTH keeps its start and
    its end: node's assert.match printed all of a 90-line component of corvus-gateway/corvus as one line that day."""
    kept, seen = [], Counter()
    for line in reversed(text.rstrip().splitlines()):
        repeats = len(line) >= 40
        if repeats and seen[line]:
            seen[line] += 1
        elif len(kept) < n:
            kept.append(line)
            seen[line] += repeats
    def cut(x):
        half = TAIL_WIDTH // 2
        return x if len(x) <= TAIL_WIDTH else f"{x[:half]} [... {len(x) - 2 * half} characters ...] {x[-half:]}"
    return "\n".join(f"{cut(x)} [{seen[x]} times]" if seen[x] > 1 else cut(x) for x in reversed(kept)) or "(no output)"


def untracked(clone):
    """Untracked files in the clone, ignored ones included, as paths relative to its root (a whole untracked
    directory is one entry ending in /, so node_modules costs one line)."""
    r = subprocess.run(["git", "ls-files", "--others", "--directory", "-z"], cwd=clone,
                       capture_output=True, text=True)
    return {f for f in r.stdout.split("\0") if f}


def _interrupt(signum, frame):
    raise KeyboardInterrupt


def cmd_reproduce(args):
    """Gate 1 without hand-written stash chains: put only the fix files back to the base version, run the test
    (must fail), restore them in a finally (also on Ctrl-C or SIGTERM), run it again (must pass), and append
    both results to gauntlet.md. On 2026-12-21 an interrupted `git stash; test; git stash pop` left the fix
    stashed, and a `git stash` of everything had stashed the new test too, so the failing run proved nothing."""
    tests_get_ctrl_c()
    usage = "usage: oss reproduce <id> [--check] [--followup] <fix path>... -- <test command>"
    if "--" not in args:
        sys.exit(usage)
    i = args.index("--")
    head, cmd = args[:i], args[i + 1:]
    check = "--check" in head
    followup = "--followup" in head
    head = [a for a in head if a not in ("--check", "--followup")]
    if len(head) < 2 or not cmd:
        sys.exit(usage)
    refuse_hidden_exit(cmd)
    cid, paths = head[0], head[1:]
    what = "check" if check else "test"
    meta = package_meta(cid)
    if meta is None:
        sys.exit(f"no package {cid} (contributions/{cid}/meta.json)")
    if not meta.get("clone") or not meta.get("base"):
        sys.exit(f"contributions/{cid}/meta.json has no clone and base")
    clone = os.path.join(HOME, meta["clone"])
    if not os.path.isdir(clone):
        sys.exit(f"the clone {meta['clone']} is missing")
    if followup:
        # 2026-12-30: the review fix of git-pkgs/forge#286 changed a file the PR itself adds. Against the base
        # every test of the file fails, so that run would have proved nothing about the two new ones.
        source = f"fork/{meta.get('branch')}"
        base = base_ref(clone, None, refs=[source])
    else:
        source = meta["base"]
        base = base_ref(clone, source)
    if not base:
        sys.exit(f"can't find {source} in {meta['clone']}" if followup else
                 f"can't find {source} or origin/{source} in {meta['clone']}")
    root = os.path.realpath(clone)
    saved, originals = {}, {}
    for p in paths:
        full = os.path.join(clone, p)
        if os.path.isabs(p) or not os.path.realpath(full).startswith(root + os.sep):
            sys.exit(f"{p} is not a path inside the clone")
        if not os.path.isfile(full):
            sys.exit(f"{p} does not exist in {meta['clone']}")
        with open(full, "rb") as f:
            saved[p] = f.read()
        r = subprocess.run(["git", "show", f"{base}:{p}"], cwd=clone, capture_output=True)
        originals[p] = r.stdout if r.returncode == 0 else None  # None: the fix adds the file
        if originals[p] == saved[p]:
            sys.exit(f"{p} is the same as on {source}: it is not part of the fix")

    untracked_before = untracked(clone) if check else set()
    stray = []

    def clean():
        # A check (ex. `touch x.log && git check-ignore -q x.log`) leaves its probe files in the clone, often
        # ignored ones that `git status` doesn't show. Remove what is new, never a fix path or anything there
        # before. Test runs keep their caches and build output: only --check cleans.
        if not check:
            return
        for f in sorted(untracked(clone) - untracked_before - set(paths)):
            full = os.path.join(clone, f.rstrip("/"))
            try:
                if os.path.isdir(full) and not os.path.islink(full):
                    shutil.rmtree(full)
                else:
                    os.remove(full)
                stray.append(f)
            except OSError:
                pass

    import signal
    previous = signal.signal(signal.SIGTERM, _interrupt)
    try:
        for p, data in originals.items():
            full = os.path.join(clone, p)
            if data is None:
                os.remove(full)
            else:
                with open(full, "wb") as f:
                    f.write(data)
        print(f"without the fix ({', '.join(paths)} as on {source}): {' '.join(cmd)}", flush=True)
        before = run_test(cmd, clone)
    finally:
        for p, data in saved.items():
            with open(os.path.join(clone, p), "wb") as f:
                f.write(data)
        clean()
        signal.signal(signal.SIGTERM, previous)
    print("with the fix", flush=True)
    try:
        after = run_test(cmd, clone)
    finally:
        clean()
    ok = before[0] != 0 and after[0] == 0
    why = []
    if before[0] == 0:
        why.append(f"the {what} passes without the fix, so it does not reproduce the issue")
    if after[0] != 0:
        why.append(f"the {what} fails with the fix")
    verdict = "pass" if ok else "fail"
    block = [f"## Gate 1 - Reproduce (oss reproduce, {now()[:16].replace('T', ' ')} UTC)", ""]
    if check:
        block += ["Not a test: a check command for a config-only fix (no code path a unit test could reach).", ""]
    block += [f"Fix files put back to {source} ({base[:10]}): {', '.join(paths)}",
             f"{'Check' if check else 'Command'}: `{' '.join(cmd)}`", "",
             f"Without the fix: exit {before[0]}", "```", tail(before[1]), "```", "",
             f"With the fix: exit {after[0]}", "```", tail(after[1]), "```", "",
             f"Result: {verdict}" + (f" ({'; '.join(why)})" if why else ""), ""]
    if stray:
        block[-1:-1] = [f"Removed files the command left in the clone: {', '.join(stray)}"]
    path = os.path.join(HOME, "contributions", cid, "gauntlet.md")
    sep = "\n" if os.path.exists(path) and os.path.getsize(path) else ""
    with open(path, "a") as f:
        f.write(sep + "\n".join(block))
    print(f"without the fix: exit {before[0]}, with the fix: exit {after[0]}: {verdict}")
    for w in why:
        print(f"  {w}")
    if stray:
        print(f"removed files the command left in the clone: {', '.join(stray)}")
    print(f"appended to contributions/{cid}/gauntlet.md")
    if not ok:
        sys.exit(1)


# Untracked dependency dirs a worktree doesn't get from git; linked from the clone so the base runs with them.
DEP_DIRS = ("node_modules", ".venv", "venv", "vendor")


def dep_dirs(clone):
    """DEP_DIRS in the clone root, plus ignored venvs with other names (`.venv-agent`, `venv311`): on 2026-12-21
    vllm-project/semantic-router's pre-commit hooks needed `.venv-agent`, which the worktree didn't get."""
    found = [d for d in DEP_DIRS if os.path.isdir(os.path.join(clone, d))]
    extra = sorted(d for d in os.listdir(clone) if d not in DEP_DIRS and d.startswith((".venv", "venv"))
                   and os.path.isdir(os.path.join(clone, d)))
    if extra:
        r = subprocess.run(["git", "check-ignore", "--"] + extra, cwd=clone, text=True, capture_output=True)
        ignored = set(r.stdout.split())
        found += [d for d in extra if d in ignored]
    return found + nested_modules(clone)


def nested_modules(clone):
    """The ignored node_modules below the root: on 2026-12-30 fournarin/claymation kept three in
    skills/claymation/node_modules, the test file could not load in the worktree, and that read as "fails on the base
    too". One that links to a package of the clone itself (a pnpm workspace) is left out with a warning: the
    base would run with the branch's code of that package."""
    r = subprocess.run(["git", "ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--directory"],
                       cwd=clone, capture_output=True)
    dirs = [os.fsdecode(d).rstrip("/") for d in r.stdout.split(b"\0") if d.endswith(b"/node_modules/")]
    root, found = os.path.realpath(clone), []
    for d in sorted(dirs):
        top = os.path.join(clone, d)
        entries = [os.path.join(top, e) for e in os.listdir(top)]
        entries += [os.path.join(e, x) for e in entries if os.path.basename(e).startswith("@") and os.path.isdir(e)
                    for x in os.listdir(e)]
        real = [os.path.realpath(e) for e in entries if os.path.islink(e)]
        own = [e for e in real if e.startswith(root + os.sep) and "node_modules" not in os.path.relpath(e, root).split(os.sep)]
        if own:
            print(f"warning: {d} is not linked in the base's worktree, it points to {os.path.relpath(own[0], root)} of the "
                  "branch: a test there fails to load, which says nothing about the base", file=sys.stderr)
        else:
            found.append(d)
    return found


def go_overlay(clone, base, cmd, tmp):
    """The environment that makes `go test`, run in the clone, compile the base's version of the files the branch
    changed (go's -overlay flag), or None when only a worktree gives the base. Go's build cache depends on the
    directory, so a worktree compiles everything again: over 15 minutes for stackshy/cloudemu on 2026-12-29.
    Only when every changed file is a .go file outside testdata: a test reads any other file from the disk,
    where the overlay does not reach."""
    if not re.search(r"\bgo test\b", " ".join(cmd)) or "-overlay" in " ".join(cmd) + os.environ.get("GOFLAGS", ""):
        return None
    def git(*a):
        return subprocess.run(["git", *a], cwd=clone, capture_output=True)
    dirty = git("status", "--porcelain")
    diff = git("diff", "--name-status", "--no-renames", "-z", base, "HEAD")
    if dirty.returncode or dirty.stdout.strip() or diff.returncode:
        return None
    fields = [os.fsdecode(f) for f in diff.stdout.split(b"\0") if f]
    changed = list(zip(fields[1::2], fields[::2]))
    if not changed or any(not f.endswith(".go") or "testdata" in f.split("/") for f, _ in changed):
        return None
    replace = {}
    for n, (f, status) in enumerate(changed):
        target = ""  # a file the branch added does not exist on the base
        if status != "A":
            old = git("show", f"{base}:{f}")
            if old.returncode:
                return None
            target = os.path.join(tmp, f"{n}.go")
            with open(target, "wb") as out:
                out.write(old.stdout)
        replace[os.path.join(os.path.realpath(clone), f)] = target
    path = os.path.join(tmp, "overlay.json")
    with open(path, "w") as out:
        json.dump({"Replace": replace}, out)
    return dict(os.environ, GOFLAGS=f"{os.environ.get('GOFLAGS', '')} -overlay={path}".strip())


def cmd_baseline(args):
    """Tell pre-existing failures from ones the branch caused, without touching the clone: check out the base in
    a temporary `git worktree`, run each test there, and remove the worktree in a finally. On 2026-12-21 13
    Aletheore tests failed under `pytest -n auto` on master and on the branch, and checking that by hand meant
    a stash in the clone while the suite was still running in it."""
    tests_get_ctrl_c()
    usage = "usage: oss baseline <id> [--runs N] <test>... -- <command>"
    runs = 1
    if "--" in args and "--runs" in args[:args.index("--")]:
        j = args.index("--runs")
        if j + 1 >= len(args) or not args[j + 1].isdigit() or int(args[j + 1]) < 1:
            sys.exit(usage)
        runs = int(args[j + 1])
        args = args[:j] + args[j + 2:]
    if "--" not in args or args.index("--") < 2 or args.index("--") == len(args) - 1:
        sys.exit(usage)
    i = args.index("--")
    cid, tests, cmd = args[0], args[1:i], args[i + 1:]
    refuse_hidden_exit(cmd)
    meta = package_meta(cid)
    if meta is None:
        sys.exit(f"no package {cid} (contributions/{cid}/meta.json)")
    if not meta.get("clone") or not meta.get("base"):
        sys.exit(f"contributions/{cid}/meta.json has no clone and base")
    clone = os.path.join(HOME, meta["clone"])
    if not os.path.isdir(clone):
        sys.exit(f"the clone {meta['clone']} is missing")
    base = base_ref(clone, meta["base"])
    if not base:
        sys.exit(f"can't find {meta['base']} or origin/{meta['base']} in {meta['clone']}")

    def command(test):
        if any("{}" in c for c in cmd):
            return [c.replace("{}", test) for c in cmd]
        if len(cmd) == 1:
            return [f"{cmd[0]} {shlex.quote(test)}"]
        return cmd + [test]

    import signal
    import tempfile
    tmp = tempfile.mkdtemp(prefix="oss-baseline-")
    tree = os.path.join(tmp, os.path.basename(os.path.normpath(clone)))
    results = []
    previous = signal.signal(signal.SIGTERM, _interrupt)
    env = None
    try:
        env = go_overlay(clone, base, cmd, tmp)
        if env:
            tree = os.path.realpath(clone)
        else:
            r = subprocess.run(["git", "worktree", "add", "--detach", tree, base], cwd=clone, text=True,
                               capture_output=True)
            if r.returncode != 0:
                sys.exit(f"git worktree add failed: {r.stderr.strip()}")
        for d in [] if env else dep_dirs(clone):
            src = os.path.join(clone, d)
            if not os.path.exists(os.path.join(tree, d)) and os.path.isdir(os.path.dirname(os.path.join(tree, d))):
                os.symlink(os.path.realpath(src), os.path.join(tree, d))
        for t in tests:
            c = command(t)
            print(f"on {meta['base']} ({base[:10]}): {' '.join(c)}" + (f" ({runs} runs)" if runs > 1 else ""), flush=True)
            failed, code, out = 0, 0, ""
            for _ in range(runs):
                rc, o = run_test(c, tree, env)
                if rc in (126, 127):
                    # The shell's codes for "can't run it" and "command not found". 2026-12-29: the | of an unquoted
                    # test filter became a pipe, no test ran, and fluent/fluentd's gauntlet.md said "pre-existing".
                    sys.exit(f"the command did not run (exit {rc}), so nothing was compared or written: {tail(o, 3)}\n"
                             "quote what the shell reads in a test name, such as | or *")
                if rc != 0:
                    failed, code, out = failed + 1, rc, o
            results.append((t, code, out, failed))
    finally:
        if not env:  # with the overlay, tree is the clone itself
            subprocess.run(["git", "worktree", "remove", "--force", tree], cwd=clone, capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)
        subprocess.run(["git", "worktree", "prune"], cwd=clone, capture_output=True)
        signal.signal(signal.SIGTERM, previous)

    # A test that passes on the base may fail on the branch only under the load of the full suite (2026-12-23:
    # a rocketmq-rust timing test failed once in `cargo test` and passed alone on main and on the branch, and
    # this said "the branch broke it"). So it runs alone on the branch too, in the clone, the same number of times.
    alone = {}
    for t, _, _, failed in results:
        if failed == 0:
            c = command(t)
            print(f"on the branch, alone: {' '.join(c)}" + (f" ({runs} runs)" if runs > 1 else ""), flush=True)
            alone[t] = sum(1 for _ in range(runs) if run_test(c, clone)[0] != 0)

    # One passing run on the base proves little for a timing-dependent test (2026-12-22: a reader test of
    # study8677/awesome-architecture failed 2 of 8 runs on main, and one lucky run read as "the branch broke it").
    def verdict(failed, t=None):
        if failed == 0 and alone.get(t) == 0:
            return ("passes alone on the base and on the branch: it fails only in the full run, so it is "
                    "flaky under load, not broken by the branch (rerun the suite)")
        if failed == 0:
            return "passes on the base: the branch broke it" + ("" if runs > 1 else " (or it is flaky: try --runs 5)")
        if failed < runs:
            return f"flaky on the base too ({failed} of {runs} runs failed): pre-existing"
        return "fails on the base too: pre-existing"

    broke = [t for t, _, _, failed in results if failed == 0 and alone.get(t) != 0]
    block = [f"## Baseline (oss baseline, {now()[:16].replace('T', ' ')} UTC)", "",
             f"Tests that fail on the branch, run on {meta['base']} ({base[:10]}) "
             + ("with go's -overlay: the branch's .go files as they are on the base" if env else "in a temporary worktree"),
             f"Command: `{' '.join(cmd)}`", ""]
    for t, code, out, failed in results:
        block += [f"- `{t}`: exit {code}, {verdict(failed, t)}"]
        if failed:
            block += ["```", tail(out, 6), "```"]
    block += ["", f"Result: {len(results) - len(broke)} of {len(results)} not caused by the branch"
              + (f"; caused by the branch: {', '.join(broke)}" if broke else ""), ""]
    path = os.path.join(HOME, "contributions", cid, "gauntlet.md")
    sep = "\n" if os.path.exists(path) and os.path.getsize(path) else ""
    with open(path, "a") as f:
        f.write(sep + "\n".join(block))
    for t, _, _, failed in results:
        if failed == 0 and alone.get(t) == 0:
            print(f"  {t}: passes alone on the base and on the branch (flaky in the full run: rerun the suite)")
        elif failed == 0:
            print(f"  {t}: passes on the base (the branch broke it)" + ("" if runs > 1 else "; if it is timing-dependent, check with --runs 5"))
        elif failed < runs:
            print(f"  {t}: flaky on the base too ({failed} of {runs} runs failed)")
        else:
            print(f"  {t}: fails on the base too")
    print(f"{len(results) - len(broke)} of {len(results)} not caused by the branch; appended to contributions/{cid}/gauntlet.md")
    if broke:
        sys.exit(1)


def tests_get_ctrl_c():
    """Undo the ignored SIGINT a script's `&` leaves, which every child inherits: a test that waits for a Ctrl+C
    hangs. On 2026-12-26 OpenGigantic/hachi's suite, run next to another check, stuck at 98% twice."""
    if signal.getsignal(signal.SIGINT) == signal.SIG_IGN:
        signal.signal(signal.SIGINT, signal.default_int_handler)


def _clock(seconds):
    """Elapsed time for a suite run: 45 s, 13 min, 1.5 h."""
    if seconds < 90:
        return f"{seconds:.0f} s"
    if seconds < 5400:
        return f"{seconds / 60:.0f} min"
    return f"{seconds / 3600:.1f} h"


def _stop_group(proc):
    """Stop the suite and everything it started (test runners fork workers), TERM first, KILL after 10 s."""
    if proc.poll() is not None:
        return
    for sig, wait in ((signal.SIGTERM, 10), (signal.SIGKILL, 5)):
        try:
            os.killpg(proc.pid, sig)
        except ProcessLookupError:
            return
        try:
            proc.wait(timeout=wait)
            return
        except subprocess.TimeoutExpired:
            continue


SETUP_FAILURES = (
    # 2026-12-25: neomjs/neo's component tests failed on a missing headless Chromium, not on the change
    (re.compile(r"browserType\.launch: Executable doesn't exist"),
     "Playwright's browsers are not installed: run `npx playwright install` in the clone and rerun"),
    # 2026-12-29: one of fournarin/claymation's tests writes a WebP, and the only hint blamed the load
    (re.compile(r"Unknown encoder '([\w-]+)'"),
     "this machine's ffmpeg has no {} encoder: check with `oss baseline` that the test fails on the base too"),
)


def setup_hints(out):
    """Failures that come from the machine, not the change, with the fix."""
    found = [(hint, pattern.search(out)) for pattern, hint in SETUP_FAILURES]
    return [hint.format(*m.groups()) for hint, m in found if m]


# tsc prints "a/b.ts(3,5): error TS2305" (plain) or "a/b.ts:3:5 - error TS2305" (pretty)
TSC_ERROR = re.compile(r"^(?:[\w@/.-]+:\s+)?(\S+?\.[cm]?tsx?)(?:\(\d+,\d+\):|:\d+:\d+ -) error TS\d+", re.M)
ANSI = re.compile(r"\x1b\[[0-9;]*m")


def _newest(top):
    """The newest mtime of the files under top, 0 when there are none."""
    newest = 0
    for d, dirs, files in os.walk(top):
        dirs[:] = [x for x in dirs if x != "node_modules"]
        for f in files:
            try:
                newest = max(newest, os.stat(os.path.join(d, f)).st_mtime)
            except OSError:
                pass
    return newest


def stale_dists(clone, base, out):
    """Packages with a dist/ older than their src/, when tsc failed and the diff touches neither the files it
    complains about nor those packages. An old build in the clone, reused across runs, looks like a broken base."""
    failed = set(TSC_ERROR.findall(ANSI.sub("", out)))
    start = base_ref(clone, base) if failed else None
    if not start:
        return []

    def git(*cmd):
        r = subprocess.run(["git", *cmd], cwd=clone, text=True, capture_output=True)
        return r.stdout.splitlines() if r.returncode == 0 else []

    packages = {os.path.dirname(f) for f in git("ls-files", "package.json", "**/package.json")}

    def owner(path):
        d = os.path.dirname(path)
        while d and d not in packages:
            d = os.path.dirname(d)
        return d

    # committed, uncommitted and new files
    changed = git("diff", "--name-only", start) + git("ls-files", "--others", "--exclude-standard")
    touched = {owner(f) for f in changed}
    # tsc prints paths relative to the package it ran in, so match a file by its end
    tracked = git("ls-files")
    for f in failed:
        f = re.sub(r"^(\.\.?/)+", "", f)
        owners = {owner(t) for t in tracked if t == f or t.endswith("/" + f)}
        if owners and owners <= touched:
            return []
    stale = []
    for p in sorted(packages - touched):
        dist, src = os.path.join(clone, p, "dist"), os.path.join(clone, p, "src")
        built = _newest(dist) if os.path.isdir(dist) and os.path.isdir(src) else 0
        if built and _newest(src) > built:
            stale.append(p or ".")
    return stale


def machine_load():
    """The 1-minute load average per core, or 0 where the system has none (Windows)."""
    try:
        return os.getloadavg()[0] / (os.cpu_count() or 1)
    except (AttributeError, OSError):
        return 0.0


# Runs every argument as a shell command at the same time and prints each output under its own PART_LINE, in order.
PARTS_RUNNER = """
import subprocess, sys, tempfile
runs = []
for part in sys.argv[1:]:
    out = tempfile.TemporaryFile()
    runs.append((part, out, subprocess.Popen(part, shell=True, stdout=out, stderr=subprocess.STDOUT)))
bad = 0
for part, out, proc in runs:
    code = proc.wait()
    bad = bad or code
    out.seek(0)
    print(f"== part exit {code}: {part}", flush=True)
    sys.stdout.buffer.write(out.read().rstrip(b"\\n") + b"\\n")
    sys.stdout.flush()
sys.exit(bad if 0 <= bad < 256 else 1)
"""
PART_LINE = re.compile(r"^== part exit (-?\d+): ", re.M)


def suite_digest(out, parts):
    """What gauntlet.md keeps of a suite's output: its tail, or the tail of each part, longer for a failed one."""
    starts = list(PART_LINE.finditer(out)) if parts else []
    if not starts or len(starts) != len(parts):
        return tail(out, 15)
    ends = [m.start() for m in starts[1:]] + [len(out)]
    digest = []
    for m, end in zip(starts, ends):
        head, _, body = out[m.start():end].partition("\n")
        digest.append(head + "\n" + tail(body, 4 if m.group(1) == "0" else 15))
    return "\n".join(digest)


WORKER_POOL_RX = re.compile(r"\b(vitest|jest)\b")
WORKER_CAP_RX = re.compile(r"--(maxWorkers|max-workers|poolOptions)|--runInBand|(^|\s)-(i|w)\b", re.I)


def uncapped_pools(parts):
    """The parts that start one worker per core each. Three shards of prapaa-ai/agav side by side failed three tests
    with short time limits on 2026-12-31, and the same suite in one process passed in the same time."""
    pools = [p for p in parts if WORKER_POOL_RX.search(p) and not WORKER_CAP_RX.search(p)]
    return pools if len(pools) > 1 else []


# The summary lines of go test (subtests are indented and left out) and pytest.
FAILED_RX = re.compile(r"^(?:--- FAIL: (\S+)|FAILED (\S+::.+?)(?= - |$))", re.M)


def failed_tests(out):
    """The tests a suite's output names as failed, each once. Empty for a runner we don't read."""
    return list(dict.fromkeys(a or b.rstrip() for a, b in FAILED_RX.findall(out)))


def cmd_suite(args):
    """Gate 2 with an eye on the issue: run the suite in the background of this process and recheck the issue
    every OSS_SUITE_RECHECK seconds; stop early when someone else takes it. On 2026-12-21
    Aletheore/Aletheore#1982 was free before a 13-minute serial suite and had PR #2002 when it ended."""
    tests_get_ctrl_c()
    usage = "usage: oss suite <id> -- <command> [::: <command>]..."
    if "--" not in args:
        sys.exit(usage)
    i = args.index("--")
    head, cmd = args[:i], args[i + 1:]
    if len(head) != 1 or not cmd:
        sys.exit(usage)
    refuse_hidden_exit(cmd)
    cid = head[0]
    meta = package_meta(cid)
    if meta is None:
        sys.exit(f"no package {cid} (contributions/{cid}/meta.json)")
    if not meta.get("clone"):
        sys.exit(f"contributions/{cid}/meta.json has no clone")
    clone = os.path.join(HOME, meta["clone"])
    if not os.path.isdir(clone):
        sys.exit(f"the clone {meta['clone']} is missing")
    # Once our PR is open the race is over: its follow-ups need the whole suite, whoever mentions the issue.
    published = any(e["id"] == cid and e.get("pr_url") for e in load()["entries"])
    ref = None if published else package_issue_ref(cid)
    every = float(os.environ.get("OSS_SUITE_RECHECK", "300"))
    log_path = os.path.join(HOME, "contributions", cid, "suite.log")
    parts = []
    if ":::" in cmd:
        parts = [[]]
        for word in cmd:
            parts.append([]) if word == ":::" else parts[-1].append(word)
        if not all(parts):
            sys.exit(usage)
        parts = [p[0] if len(p) == 1 else shlex.join(p) for p in parts]
        cmd = [sys.executable, "-c", PARTS_RUNNER, *parts]
        if pools := uncapped_pools(parts):
            print(f"{len(pools)} parts start one worker per core each, which can fail tests with short time limits: "
                  f"add --maxWorkers={max(1, (os.cpu_count() or 1) // len(pools))} to each, or run them as one part",
                  flush=True)
    shown = " ::: ".join(parts) if parts else cmd[0] if len(cmd) == 1 else shlex.join(cmd)
    started = time.time()
    taken, checks, unreadable = None, 0, 0
    load_peak = machine_load()
    previous = signal.signal(signal.SIGTERM, _interrupt)
    with open(log_path, "w") as log:
        proc = subprocess.Popen(cmd[0] if len(cmd) == 1 else cmd, shell=len(cmd) == 1, cwd=clone, stdout=log,
                                stderr=subprocess.STDOUT, start_new_session=True)
        print(f"suite running in {meta['clone']} (pid {proc.pid}), output in contributions/{cid}/suite.log"
              + (f"; rechecking {ref} every {every:g} s" if ref else "")
              + ("; the PR is already open, so the issue is not rechecked" if published else ""), flush=True)
        try:
            next_check = started + every
            while proc.poll() is None:
                time.sleep(min(1.0, max(0.05, every / 10)))
                load_peak = max(load_peak, machine_load())
                if ref and time.time() >= next_check and proc.poll() is None:
                    next_check = time.time() + every
                    checks += 1
                    blockers = issue_blockers(ref)
                    if blockers is None:
                        unreadable += 1
                        print(f"  {_clock(time.time() - started)}: could not read {ref}, "
                              "the suite goes on", flush=True)
                    elif blockers:
                        taken = blockers
                        _stop_group(proc)
                    else:
                        print(f"  {_clock(time.time() - started)}: {ref} still free",
                              flush=True)
        except KeyboardInterrupt:
            _stop_group(proc)
            raise
        finally:
            signal.signal(signal.SIGTERM, previous)
    code = proc.returncode
    elapsed = _clock(time.time() - started)
    with open(log_path, errors="replace") as f:
        out = f.read()
    block = [f"## Gate 2 - Suite (oss suite, {now()[:16].replace('T', ' ')} UTC)", "",
             f"Command: `{shown}`", f"Ran {elapsed} in {meta['clone']}; full output in contributions/{cid}/suite.log"]
    if ref:
        block.append(f"Issue {ref} rechecked {checks} times while it ran"
                     + (f" ({unreadable} could not be read)" if unreadable else ""))
    if taken:
        block += ["", f"Stopped early: the issue was taken ({'; '.join(taken)})", ""]
    else:
        block += ["", "```", suite_digest(out, parts), "```", "",
                  f"Result: exit {code}, {'pass' if code == 0 else 'fail'}", ""]
        failed = failed_tests(out) if code else []
        if failed:
            block[-2:-2] = [f"Failed tests: {', '.join(f'`{t}`' for t in failed)}", ""]
        hints = setup_hints(out) if code else []
        if code and load_peak > float(os.environ.get("OSS_SUITE_LOAD", "1.5")):
            hints.append(f"the machine was busy (load up to {load_peak:.1f} per core), which fails tests with short "
                         "time limits: rerun with nothing next to it, or run the failures with `oss baseline`")
        stale = stale_dists(clone, meta.get("base") or "main", out) if code else []
        if stale:
            hints.append(f"tsc failed and dist/ is older than src/ in packages the diff doesn't touch "
                         f"({', '.join(stale)}): rebuild them and rerun before blaming the change")
        if hints:
            block[-1:-1] = [f"Probably setup, not the change: {h}" for h in hints]
    path = os.path.join(HOME, "contributions", cid, "gauntlet.md")
    sep = "\n" if os.path.exists(path) and os.path.getsize(path) else ""
    with open(path, "a") as f:
        f.write(sep + "\n".join(block))
    if taken:
        print(f"stopped after {elapsed}: {ref} was taken: {'; '.join(taken)}")
        sys.exit(3)
    print(suite_digest(out, parts))
    if failed:
        print(f"{len(failed)} failed: {', '.join(failed)}")
    for h in hints:
        print(f"probably setup, not the change: {h}")
    print(f"suite exit {code} after {elapsed}; appended to contributions/{cid}/gauntlet.md")
    if code:
        sys.exit(code if 0 < code < 256 else 1)


GATE_RX = re.compile(r"^## (Gate 2 - Suite|Baseline) \(oss .*?(?=^## |\Z)", re.M | re.S)


def not_in_baseline(suite, baselines):
    """The failed tests a suite block names that no baseline block after it cleared. A baseline takes a name, a
    file or a pattern, so either one may contain the other."""
    line = re.search(r"^Failed tests: (.*)$", suite, re.M)
    failed = re.findall(r"`([^`]+)`", line[1]) if line else []
    cleared = [t for b in baselines for t, verdict in re.findall(r"^- `(.+?)`: exit -?\d+, (.*)$", b, re.M)
               if "the branch broke it" not in verdict]
    return [f for f in failed
            if not any(t in f or f.split("::")[-1].split("[")[0] in t for t in cleared)]


def red_suite(d):
    """Why the last suite in a package's gauntlet.md stops it, or None: it failed and no `oss baseline` after it
    looked at the failures. A baseline that leaves out some of the failed tests is not enough: on 2027-01-01
    stackshy/cloudemu#2824 went out with three of its five failures compared and named in the PR. 2026-12-31: the linter of apache/iceberg-go#3071 was gone from /tmp, its part of the
    suite ended with exit 127, and the run read the other two parts and published."""
    try:
        with open(os.path.join(d, "gauntlet.md"), errors="replace") as f:
            runs = [m for m in GATE_RX.finditer(f.read())]
    except OSError:
        return None
    last = max((i for i, m in enumerate(runs) if m[1] != "Baseline"), default=None)
    if last is None:
        return None
    if last < len(runs) - 1:
        left = not_in_baseline(runs[last][0], [m[0] for m in runs[last + 1:]])
        return f"`oss baseline` did not clear every test that failed in the last suite: {', '.join(left)}" if left else None
    result = re.findall(r"^Result: exit (-?\d+), fail$", runs[-1][0], re.M)
    if not result:
        return None
    parts = [f"`{p}` (exit {code})" for code, p in re.findall(r"^== part exit (-?\d+): (.*)$", runs[-1][0], re.M)
             if code != "0"]
    return f"the last suite in gauntlet.md failed (exit {result[-1]})" + (f": {', '.join(parts)}" if parts else "")


def red_reason(args):
    """The text of `--red "why"`, or None."""
    if not args:
        return None
    if len(args) != 2 or args[0] != "--red" or not args[1].strip():
        sys.exit('the only option here is --red "why the red suite is fine"')
    return args[1].strip()


def stop_on_red_suite(d, red):
    """Exit when the last suite failed, unless `--red "why"` explains it; the reason goes to gauntlet.md."""
    problem = red_suite(d)
    if not problem:
        return
    if not red:
        sys.exit(f"{problem}. Run what failed again with `oss suite`, compare it with the base with `oss baseline`, "
                 'or say why it is fine with --red "why"')
    with open(os.path.join(d, "gauntlet.md"), "a") as f:
        f.write(f"\nPublished with a red suite: {red}\n")


def cmd_followup(led, cid, red=None):
    """Mark a shipped PR's follow-up as ready to publish, once the work is really there: followup.md
    written, the clone clean on the PR branch and at least one commit the fork's branch doesn't have.
    Until 2026-12-23 runs set the status by editing ledger.json by hand."""
    e = find(led, cid)
    if e.get("status") != "shipped" or not e.get("pr_url"):
        sys.exit(f"{cid} is {e.get('status')}: only a shipped PR takes a follow-up")
    reply = os.path.join(HOME, e["dir"], "followup.md")
    if not os.path.exists(reply) or not open(reply).read().strip():
        sys.exit(f"write {e['dir']}/followup.md first: the reply ship posts on the PR")
    problem = clone_problem(e)
    if problem:
        sys.exit(f"{problem}: commit the follow-up on {e.get('branch')} first")
    problem = author_problem(e)
    if problem:
        sys.exit(problem)
    clone = os.path.join(HOME, e["clone"])
    r = subprocess.run(["git", "rev-list", "--count", f"fork/{e['branch']}..HEAD"], cwd=clone, text=True,
                       capture_output=True)
    if r.returncode != 0:
        sys.exit(f"no fork/{e['branch']} in {e['clone']}: can't tell what the PR already has")
    if int(r.stdout.strip() or 0) == 0:
        sys.exit(f"{e['clone']} has no commit the PR doesn't have yet: nothing to follow up with")
    stop_on_red_suite(os.path.join(HOME, e["dir"]), red)
    e["status"] = "followup-ready"
    save(led)
    print(f"{cid} followup-ready: {r.stdout.strip()} new commit(s); publish with oss ship {cid}")


def cmd_skip(led, cid, reason):
    """A package started with `oss new` and dropped before `add` (2026-12-25: apache/hudi-rs#1584 was taken
    mid-suite) is registered straight as skipped, without the score `add` asks of a package that will ship."""
    e = next((x for x in led["entries"] if x["id"] == cid), None)
    if e is None:
        m = package_meta(cid)
        if m is None:
            sys.exit(f"no entry {cid} and no contributions/{cid}/meta.json")
        e = dict(m, created_at=now(), dir=os.path.join("contributions", cid))
        led["entries"].append(e)
    e.update(status="skipped", skip_reason=reason, skipped_at=now())
    save(led)
    print(f"{cid} skipped")


def command_help(command):
    """The entries of one command in the usage text ("" for a command that isn't there)."""
    commands = __doc__.split("\nEnvironment:")[0]
    entries = re.findall(r"^  oss .*\n(?:   .*\n)*", commands, re.M)
    return "".join(e for e in entries if e.split()[1] == command)


def main(argv):
    a = argv[1:]
    if not a:
        sys.exit(__doc__)
    # before anything runs: `oss cleanup --help` deleted forks. After a `--` it belongs to the test command.
    if {"-h", "--help"} & set(a[:a.index("--")] if "--" in a else a):
        return print((command_help(a[0]) or __doc__).rstrip("\n"))
    if a[0] == "init":
        return cmd_init(a[1:])
    if a[0] == "doctor":
        return cmd_doctor()
    led = load()
    c = a[0]
    if c == "status":
        cmd_status(led, "--json" in a, "--all" in a)
    elif c == "sync":
        cmd_sync(led)
        cmd_cleanup(led)
    elif c == "cleanup" and "--builds" in a:
        cmd_cleanup_builds(led, "--yes" in a)
    elif c == "cleanup":
        cmd_cleanup(led)
    elif c == "new" and len(a) > 1:
        cmd_new(a[1], a[2] if len(a) > 2 else None)
    elif c == "add" and len(a) > 1:
        cmd_add(led, a[1], red_reason(a[2:]))
    elif c == "show" and len(a) > 1:
        cmd_show(led, a[1])
    elif c == "ship" and len(a) > 1:
        cmd_ship(led, a[1], "--yes" in a)
    elif c == "ready" and len(a) > 1:
        cmd_ready(led, a[1], "--yes" in a, "--no-ci" in a)
    elif c == "repos" and len(a) > 1:
        cmd_repos(a[1:])
    elif c == "issue" and len(a) > 1:
        cmd_issue(a[1])
    elif c == "search":
        cmd_search(led, a[1:])
    elif c == "policy" and len(a) > 1:
        cmd_policy(a[1])
    elif c == "brake":
        cmd_brake(led)
    elif c == "stats":
        cmd_stats(led)
    elif c == "merged":
        cmd_merged(led, a[1:])
    elif c == "today":
        cmd_today(a[1:])
    elif c == "blocklist":
        cmd_blocklist(a[1:])
    elif c == "notes":
        cmd_notes(a[1:])
    elif c == "review" and len(a) > 1:
        cmd_review(led, a[1], "--all" in a)
    elif c == "ack" and len(a) > 1:
        cmd_ack(led, a[1], a[2] if len(a) > 2 else None)
    elif c == "baseline":
        cmd_baseline(a[1:])
    elif c == "reproduce":
        cmd_reproduce(a[1:])
    elif c == "suite":
        cmd_suite(a[1:])
    elif c == "followup" and len(a) > 1:
        cmd_followup(led, a[1], red_reason(a[2:]))
    elif c == "skip" and len(a) > 2:
        cmd_skip(led, a[1], a[2])
    else:
        sys.exit(__doc__)


def run():
    """Entry point of the `oss` command (bin/oss, `python -m oss_gauntlet`, pipx)."""
    main(sys.argv)


if __name__ == "__main__":
    run()
