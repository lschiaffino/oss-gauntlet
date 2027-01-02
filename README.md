# oss-gauntlet

A daily loop where an AI agent finds an open source issue people asked for, fixes it, and
has to survive six gates before the pull request reaches a maintainer.

It runs on [Claude Code](https://claude.com/claude-code). In its first month it opened
11 pull requests and 10 were merged, none rejected. The write-up:
[A month of open source with an AI loop](https://lauta.blog/blog/open-source-loop).

## How a run works

1. **Follow up.** `bin/oss sync` reads every open PR, and skips `ready` packages whose issue
   was closed, assigned or got a linked PR meanwhile. Review comments or failing checks
   come first: the agent makes the changes, reruns the gates and replies.
2. **Find.** Search issues labeled `good first issue` or `help wanted` in the topics of
   `interests.yaml`, plus its seed repos.
3. **Filter.** Active repo, OSI license, nobody assigned, no linked PR, nobody claimed it,
   no rule against AI contributions, not touched by us recently.
4. **Score.** Clear spec, a maintainer who asked, a repo that merges outside PRs, stars.
   Below 6 points the day is skipped. A skipped day beats a bad PR.
5. **Build.** The failing test first, then the smallest fix that makes it pass.
6. **The gauntlet.** Up to four rounds through six gates, or the work is dropped.
7. **Ship.** `bin/oss ship` forks, pushes and opens the PR with the evidence attached.

## The six gates

| gate | passes when |
|---|---|
| Reproduce | the new test fails on the default branch and passes with the fix |
| Suite | the test command CI runs is green |
| Static | lint, types and format are clean, exactly as CI checks them |
| Minimal | the diff holds only the files the fix needs |
| Cold review | a fresh agent, given only the issue and the diff, would merge it as is |
| Policy | the repo's contributing rules are met: commit style, changelog, docs, template |

Every gate writes its evidence to `contributions/<id>/gauntlet.md`, and `bin/oss ship`
refuses to publish a package without it.
[`docs/gates.md`](docs/gates.md) has each gate's evidence and real failures it caught.
[`docs/ledger.md`](docs/ledger.md) has the ledger fields, every status and what reads them.
[`docs/faq.md`](docs/faq.md) covers AI policies, CLAs, claim-first repos, repos without tests and failing CI.

## Guard rails

The limits live in [`oss_gauntlet/template/RULES.md`](oss_gauntlet/template/RULES.md) and in `bin/oss` itself:

- at most 3 PRs waiting for review, and 1 per repo
- a 21-day cooldown per repo
- right before publishing, the issue must still be open, unassigned and without a linked PR
  by someone else
- a blocklist for repos that don't want AI contributions, and for repos that closed one of ours
  (`owner/*` blocks every repo of an owner whose shared policy bans them)
- every PR says it was made with an AI agent and lists the commands it was tested with
- forks are deleted once nothing of ours is open in that repo

## Setup

Needs Claude Code, the [GitHub CLI](https://cli.github.com) signed in, Python 3 and git.

```sh
git clone https://github.com/lschiaffino/oss-gauntlet ~/oss-gauntlet
~/oss-gauntlet/bin/oss init ~/gauntlet
ln -s ~/oss-gauntlet/skill/oss-gauntlet ~/.claude/skills/oss-gauntlet
```

Or install the CLI with pipx and keep only the skill from the clone:

```sh
pipx install git+https://github.com/lschiaffino/oss-gauntlet
oss init ~/gauntlet
```

`oss` finds its home in `OSS_HOME`, else the current directory when it has a `ledger.json`,
else the folder above the `bin/oss` it was called through.

`oss init` copies `RULES.md` and `interests.yaml` from `oss_gauntlet/template/`, writes an empty ledger,
creates `contributions/`, `work/` and `reports/`, and links `bin/oss` to the CLI. It never
overwrites a file that is already there, so it is safe to run again.

`oss doctor` checks the rest: gh signed in with the `repo` scope (and `delete_repo` for
cleanup), git and claude on PATH, a valid ledger, and the skill installed. It also warns
when the account's primary email is public: a maintainer who squash-merges your PR puts
that address on the commit, even though your own commits use the noreply one.

Edit `interests.yaml` with your topics, then run it once by hand inside the home folder:

```sh
claude "/oss-gauntlet"
```

To run it every day, point a scheduler at `scheduled/run_daily.sh` with `OSS_HOME` set:
launchd on macOS (`scheduled/oss-gauntlet.plist.example`), a systemd user timer on Linux
(`scheduled/oss-gauntlet.service.example` and `.timer.example`), or cron
(`scheduled/crontab.example`). Each file says where to copy it. To let the headless
run publish, allow `Bash(bin/oss ship:*)` in your Claude Code permissions. Without it, the
run leaves the package `ready` and writes the ship command in the report.
A run that fails without writing its report is retried after 2, 10 and 20 minutes;
set `OSS_RETRY_WAITS` (seconds, space-separated, empty for none) to change that.

Deleting forks needs one more scope: `gh auth refresh -h github.com -s delete_repo`.

## The CLI

```
oss init [dir]          create a gauntlet home (templates, empty ledger, bin/oss)
oss doctor              check gh scopes, git, claude, the ledger and the skill
oss status [--all]      list what is in flight (--all: everything) and the open-PR budget
oss sync                skip ready packages whose issue was taken, refresh shipped PRs,
                        then clean up forks
oss add <meta.json>     register a package that passed the gauntlet (or take back a skipped one)
oss show <id>           print a package: commits, diff stat, gauntlet, PR body
oss ship <id> [--yes]   fork, push and open the PR (or post the comment / follow-up);
                        uploads the screenshots pr.md links as images/<file>
oss review <id> [--all] what people wrote on a PR since our last push: comments, reviews, open threads
oss skip <id> "reason"  drop a package and record why
oss cleanup             delete forks of repos where nothing of ours is still open
oss cleanup --builds [--yes]
                        list (--yes: delete) cargo's build caches in the clones we are done with
oss repos <o/r>... [-]  stars, last push, license, language of many repos in one query
oss issue <o/r#N>       is the issue free? assignees, linked PRs, mentions, recent claims
oss policy <o/r>        flag AI restrictions, co-author trailer bans, claim-first, CLA, DCO
oss notes <o/r> [add "text"]
                        how to work in a repo, kept from one run to the next
oss search [topic]...   label searches of the interests.yaml topics, filtered by the repo rules
oss brake               the volume brake (closed-unmerged, merge rate, silent PRs) and today's target
oss merged [--markdown | --list [N]]
                        merged PRs, newest first; --list: N bullets, one per repo, for a profile README
                        (--readme <file>: write them between <!-- oss merged --> and <!-- /oss merged -->)
```

`oss repos` takes names, `owner/name#N` or GitHub URLs (and `-` for stdin), asks GitHub in
one GraphQL query per 50 repos, and flags archived repos, forks, no license, no push in 30
days, stars outside `OSS_MIN_STARS`-`OSS_MAX_STARS` (200-60000) and the blocklist.

`oss issue` reads the issue, its timeline and its last 100 comments in one query, plus the
open PRs whose body mentions `#N`. It ends with `free` or `taken:` and the reasons: closed,
assigned to someone else, an open PR by someone else, or a claim in the last 30 days
("I'm working on this", "can I take this?", `/take`, `/assign`), or an offer to send the PR
in the last 30 days, in the issue itself or a comment ("happy to send a PR", "I can open a PR",
"is a PR welcome?"): a maintainer's "go ahead" answers that person. Our own PRs and comments
never count.

`oss policy` reads CONTRIBUTING, AI_POLICY, AGENTS.md, CLAUDE.md, the PR template, the code
of conduct and the README, plus the org defaults in `<owner>/.github` and the pages of the repo
that CONTRIBUTING and AGENTS.md link to. It prints
every line that looks like a ban on AI or on `Co-Authored-By` trailers, a claim-first rule, a
CLA or a DCO, with file and line. It is a pointer to what to read, not a verdict.

`oss search` runs `good first issue` and `help wanted` searches for every `search_terms`
entry and every `seed_repos` repo of the topics in `interests.yaml` (all of them, or the ones
named), only issues updated in the last 14 days (`--days N`). It drops repos in the blocklist,
repos where we already have a package open, repos in cooldown and repos that fail the `oss repos`
rules, and prints the rest by stars. It waits `OSS_SEARCH_PAUSE` seconds (2.1) between search
calls so a full sweep stays under GitHub's 30 searches a minute.

`oss add` checks `meta.json` first: every package needs `id`, `type` and `repo`, a `pr` also
`branch`, `base`, `clone` and `title`, and a `comment` needs `issue` and `issue_url`.

Tests: `python3 -m unittest discover -s tests`, or `python3 tests/parallel.py` to run the same tests
side by side, a few per process (22 s instead of 79 s on an idle 8-core Mac when it ran one process per class).

## License

MIT
