# Roadmap

Each item is one change with its tests. Take them top to bottom unless a bug report says otherwise.

## Guard rails in code, not only in the prompt

- [x] `oss ship` enforces the per-repo cooldown (21 days, configurable with `OSS_COOLDOWN_DAYS`), lifted when our last PR there was merged
- [x] `oss ship` refuses a repo listed in `blocklist` (read `interests.yaml` without a YAML dependency, or accept `interests.json`)
- [x] `oss sync` rechecks `ready` packages: issue closed, assigned or with a linked PR → `skipped` with the reason
- [x] `oss sync` ignores bot comments (codecov, coderabbitai, `*[bot]`, `OSS_BOTS`) and says why a PR is flagged
- [x] `oss sync` doesn't flag a failing check that also fails on the base branch (a check that is red on main too isn't the PR's fault)
- [x] `oss sync` also reads failing commit statuses (`StatusContext`: `context`/`state`), not only check runs
- [x] `oss ack <id> ["note"]`: a flag that needs nothing stops showing (2026-12-20: sync flagged zanadir#922 and taiga-ui#15639 again at 19 h, though the 07 h run had read both and neither asked for a change)
- [x] A test that fails when `ROADMAP.md` loses its items (on 2026-12-18 a commit emptied it by accident and the next run found nothing to take)
- [x] `oss ship` rechecks the issue right before publishing (still open, unassigned, no linked PR)
- [x] `oss add` validates `meta.json` per type (`pr` needs branch, base, clone, title; `comment` needs issue and issue_url)
- [x] A cheap recheck of the issue between gates (`oss issue` after the build, before the cold review): on 2026-12-19 another PR for harehare/mq#3264 opened while our Rust build and gates ran (1.5 h), and the green package was thrown away
- [x] `oss ship` and `oss issue <id>` check that the clone is on the package branch with a clean tree (2026-12-20: nilaway's `make golden-test` checks out the base branch; stopping it left HEAD detached on main, a suite run tested main instead of the fix, and an amend landed on the wrong commit)
- [x] `oss doctor` / `oss add` read `needs_cla` against a list of CLAs Lauta signed (`cla_signed` in interests.yaml), so a repo whose CLA is already signed ships without waiting (2026-12-20: uber-go/nilaway#595 stayed `ready` only for the Uber CLA)
- [x] `"draft": true` in `meta.json` makes `oss ship` open the PR as a draft (2026-12-19: F3-Nation/f3-nation asks outside PRs to start as drafts)
- [x] `oss reproduce <id> <path>... -- <test command>`: stash only the fix files, run the test (must fail), restore them in a `finally`, run it again (must pass) and append both results to `gauntlet.md` (2026-12-21: a hand-written `git stash; test; git stash pop` chain was interrupted and left the fix stashed, and an earlier `git stash` of everything stashed the new test too, so the "fails without the fix" run proved nothing)
- [x] `oss suite <id> -- <command>`: run the suite in the background and recheck the issue every few minutes, stopping early when someone else opens a PR (2026-12-21: Aletheore/Aletheore#1982 was free before a 13-minute serial suite and had PR #2002 when it ended; a green package was thrown away)
- [x] `oss baseline <id> <test>... -- <command>`: run tests that failed on the package branch against the base in a temporary `git worktree` (never a stash in the clone) and say which failures exist there too (2026-12-21: 13 Aletheore tests failed under `pytest -n auto` on both master and the branch, and passed serially; checking that by hand meant a stash while the suite was still running)
- [x] `oss ship`: refuse a branch that clashes with a fork branch (`fix` blocks `fix/259-...`, since forks inherit upstream branches) before pushing, and suggest a name (2026-12-21: yorickshan/html2canvas-pro rejected the push with "directory file conflict" and `ship` only said the push failed)
- [x] `oss ship` of a follow-up fetches the fork's PR branch first and stops, pushing and posting nothing, when it has commits the clone lacks (2026-12-21: msoedov approved agentic_security#553, asked for a rebase and then merged main into our branch himself; our local merge hit a non-fast-forward push and `ship` only said the push failed)
- [x] `oss baseline`: also link the repo's own venvs with other names (`.venv-*`, ex. `.venv-agent` that vllm-project/semantic-router's pre-commit hooks need, 2026-12-21) into the temporary worktree, read from `.gitignore`d dirs at the clone root
- [x] `oss reproduce`: accept a non-test check for config-only fixes and say so in gauntlet.md (2026-12-21: the semantic-router#9523 `.gitignore` fix was reproduced with a hand-written `git check-ignore` shell line, which also left a stray file in the clone root)
- [x] `oss policy`: a ban on co-author trailers or on naming the tool (rule 5 needs both) ends with "blocklist the repo" and the exact `oss blocklist add` line, like the AI-restriction verdict (2026-12-21: ai-openshell/openshell and cadence-workflow/cadence only printed "read the lines above")
- [x] `oss sync` doesn't ask for a follow-up when the PR left a merge queue (Mergify's red "Rule: ... (queue)" check): it prints "left the merge queue", since only maintainers requeue (2026-12-22: vllm-project/semantic-router#9609, approved three times, was flagged at 07 h and again at 10 h for a queue timeout)
- [x] `oss sync` flags a shipped PR whose issue was closed by someone else's merged PR ("superseded by #N"), so the run doesn't wait on a PR that can't merge (2026-12-22: msoedov merged agentic_security#554 for the issue of our #553, and only a by-hand read of the PR noticed)
- [x] `oss baseline --runs N`: run each test N times on the base, and call a test that fails some runs "flaky on the base too" instead of "the branch broke it"; with one run, a pass suggests `--runs 5` (2026-12-22: a timing-dependent reader test of study8677/awesome-architecture failed 2 of 8 runs on main, and the one baseline run passed)
- [x] `oss status` lists package dirs under `contributions/` that no ledger entry points to (`unregistered` in `--json`), so a run picks up what an interrupted one left (2026-12-22: the 16 h run was restarted mid-gauntlet and left VUILabsAI/Luna-Translator#128 with gates 1-2 green and no ledger entry; the restart only found it through `git status`)
- [x] `scheduled/run_daily.sh` retries a run that failed without a report, after 2, 10 and 20 minutes (`OSS_RETRY_WAITS`): on 2026-12-29 a short subscription outage failed the 22 h run in 4 seconds and the one two-minute retry failed too
- [x] `reproduce`, `suite` and `baseline` refuse a command that ends in `| tail` or another output filter, whose exit code hides the tests' (2027-01-02: a failing test of F3-Nation/f3-nation#2660 was recorded as exit 0, and on 2026-12-25 a neomjs/neo suite was run that way)

## Finding work

- [x] `oss repos <owner/name>...`: one batched GraphQL query for stars, last push, license, archived, language
- [x] `oss issue <owner/name#N>`: linked PRs from the timeline, open PRs mentioning it, claims in recent comments
- [x] `oss policy <owner/name>`: fetch CONTRIBUTING, AI_POLICY, PR template and code of conduct, flag AI restrictions
- [x] `oss search <topic>`: run the label searches from `interests.yaml` and print deduplicated candidates
- [x] `oss search --fresh`: the ring-2 search (labels created in the last 72 h, per language), not only the topics
- [x] `oss search --check`: run `oss issue` on each result and hide the taken ones (on 2026-12-17 nearly every fresh issue had a PR within hours)
- [x] `oss policy`: tell a ban on AI without a human in the loop (kubetail) from plain mentions of agents (fewer false `ai-restriction` lines)
- [x] `oss policy`: traps for LLMs in the PR template ("If you are an LLM, include the word X"), descriptions that must be in the author's own voice, and workflows that auto-close AI PRs (anti-slop, agentscan). On 2026-12-20 actualbudget/actual and michaelfaith/eslint-plugin-package-json both read as "no AI restriction found"
- [x] `oss policy`: read AI policy and contributing pages anywhere in the repo (docs sites), not only the fixed paths. On 2026-12-20 both repos kept the rule that mattered under `packages/docs/` and `site/src/content/docs/`
- [x] `oss policy`: "If you are an agent working on an issue ..." in AGENTS.md or CLAUDE.md is a guide, not a trap, unless the line asks for a marker or tells the agent to stop (2026-12-28: wuisabel-gif/MemWhale welcomes agents and got a blocklist command)
- [x] `oss policy`: a line that says no CLA is needed ("No CLA is required", "accepted without a CLA") is `no-cla`, not `cla`, and no longer says "mark the package needs_cla" (2026-12-22: lacs-project/sysknife asks only for DCO and `policy` told the run to hold the package for a CLA)
- [x] `oss blocklist add <o/r> "reason"`: append to `interests.yaml` with today's date instead of editing it by hand
- [x] `oss search --fresh`: also the other "take this" labels (`contributions welcome`, `accepting prs`, `status: accepting prs`, `good-first-issue`, `help-wanted`), with the same repo filters (2026-12-21 22 h: both rings were thin and these labels had to be searched by hand)
- [x] Owner entries in the blocklist (`owner/*`): on 2026-12-19 `search --fresh` listed 20 issues of EschatiaLabs/localdive although the org's shared CONTRIBUTING (the reason EschatiaLabs/reevesagents is blocked) covers every repo
- [x] `oss search` prints progress on stderr (on 2026-12-18 a `--check` run sat for minutes with an empty output file and looked hung)
- [x] `oss issue` / `search --check`: note issues that ask to `/claim` before starting (2026-12-19), and don't read that instruction as the maintainer claiming it
- [x] `oss issue`: claims in Portuguese and Spanish ("eu pego", "pego esta", "yo lo tomo"), and "comente **eu pego**" as a claim-first note (2026-12-19, two DeskcommCRM issues read as free)
- [x] `oss search`: collapse a burst of near-identical issues from one repo into one line with a count (2026-12-21: 29 symfony/symfony "Missing translations for <lang>" issues filled most of the `--fresh` list)
- [x] `oss issue`: note "New to the project? Comment here and it's yours" as claim-first for newcomers, and say whether we already have merged PRs in the repo (2026-12-21, MustacheCase/zanadir#931)
- [x] `oss issue` / `search --check`: an issue a maintainer holds for someone ("@bob this one is yours first", "offered to him first", "reserved for @amy") is taken (2026-12-21, ChurchCRM/CRM#13939 read as free)
- [x] `oss search`: retry a search once when GitHub can't be reached (2026-12-21: one `--fresh` language search died on `dial tcp ... operation timed out` and its issues were silently missing from the list)
- [x] `oss search --check`: flag repos where fresh issues get PRs within the hour (several open PRs from different people created in the last hours), so a run prefers issues it can finish before someone else does (2026-12-21: Aletheore got 8 outside PRs between 13:10 and 13:20 UTC)
- [x] `oss issue` / `search --check`: a claim-first rule posted by a bot of the repo ("ask here to be assigned ... a PR for an issue that is not assigned is closed automatically") is a note too (2026-12-23: kornia/kornia-rs#1900 read as free; the rule was in a github-actions comment, not the issue)
- [x] `oss search`: tag issues we already sent a PR for (`[ours: merged #N]`), not hide them, since an umbrella issue takes one PR per item (2026-12-23: freescout-help-desk/freescout#5974 was listed again after our PR for it was merged, because the maintainer left the issue open)
- [x] `oss issue` / `search --check`: a "claimed" or "in progress" label with nobody assigned means taken (2026-12-25: three lacs-project/sysknife issues labeled `claimed` read as free)
- [x] `oss issue` / `search --check`: an open issue that a merged PR mentions may be fixed already: a note, and a `[maybe fixed]` tag in the list (2026-12-28: martian56/redcell#501 was cloned before the run saw that main had the fix)

## Reporting

- [x] `oss stats`: shipped, merged, closed, skipped, merge rate, median time to merge
- [x] `oss merged --markdown`: the table of merged PRs, ready for a profile README or a post
- [x] `oss merged --list [N]`: N bullets for a profile README, one PR per repo and titles without the `fix(x):` prefix (2026-12-29: the profile's "Recently merged" list was a week old and was rebuilt by hand)
- [x] `oss merged --readme <file>`: rewrite that list between `<!-- oss merged -->` markers, and leave the file alone when nothing changed, so a daily job can commit it without empty commits
- [x] `oss status --json`
- [x] `oss today`: commits and PRs the GitHub user made today, from `contributionsCollection`
- [x] `oss brake`: the volume brake of RULES.md (closed-unmerged in 7 days, merge rate over 14 days, open PRs no person answered) and the target of the run. Until 2026-12-20 every run worked it out by hand from the ledger, and `sync` didn't record whether a person ever replied
- [x] `oss today`: don't count private repos (2026-12-20: 4 commits in a private repo showed up as open source work)
- [x] `oss today`: PRs in an excluded repo show as one line and don't count, like its commits (2026-12-27: 48 PRs of one excluded repo buried the external ones, and the total said 74)
- [x] `oss brake`: read the complaints too. `sync` records comments and reviews from people that read like a complaint about spam, AI-made PRs or quality, and `brake` trips on one from the last 7 days and prints the words (2026-12-22: every run still printed "read the PR threads" and nobody did)
- [x] `oss brake`: say when the brake lifts if nothing else trips it (2026-12-28: it had been on since 2026-12-23 and every report only said that it was on)
- [x] `reproduce`, `baseline` and `suite`: output that isn't UTF-8 no longer crashes the gate; the bad bytes show as U+FFFD (2026-12-22: bield's Go tests on macOS print a file name with a `\xff` byte and all three died with a traceback)
- [x] `oss blocklist add`: quote a reason a YAML parser would misread (`: ` inside, a leading `[`, a trailing `:`), and read the quotes back (2026-12-23: a reason written as `reason: AI Usage Policy: ...` left the home's interests.yaml unreadable by any YAML parser)
- [x] `sync`: a Vercel deploy that waits for a maintainer to authorize the fork is not a failing check; it prints as a wait, not a follow-up (2026-12-23: all-contributors/app#823 was flagged "needs follow-up: failing Vercel", and the status only linked to Vercel's authorize page)
- [x] `oss followup <id>`: mark a shipped PR's follow-up ready only when `followup.md` is written, the clone is clean on the PR branch and has commits the fork doesn't (2026-12-23: the all-contributors#823 follow-up was set to `followup-ready` by editing ledger.json by hand)
- [x] `oss baseline`: a test that passes on the base also runs alone on the branch; passing there too reads as flaky under the full run's load, not as "the branch broke it" (2026-12-23: a rocketmq-rust timing test failed once in `cargo test -p rocketmq-transport` and passed alone on main and on the branch)
- [x] `sync`: name a maintainer request that clashes with RULES.md (force-push a reviewed PR, drop the Co-Authored-By trailer) as a decision for the owner, with the words, instead of a plain follow-up (2026-12-24: version-fox/vfox#1020 asked to amend the trailer away and force-push, and the flag only said "comments from linghengqian; changes requested")
- [x] `oss new <o/r#N> [slug]`: start a package (meta.json with repo, issue, title, base branch, clone and branch; an empty gauntlet.md) and print the clone and branch commands; refuses a closed issue, a PR or a package that exists (2026-12-23: every run wrote meta.json by hand before gate 1, and `reproduce` needs it)
- [x] `issue` and `search --check`: a merged PR whose body says it fixes the issue (`Fixes #N`, `closes #N`) takes it, even when GitHub left the issue open because the PR merged into a branch that isn't the default (2026-12-24: freescout#5980 was listed as free with "PR merged #6002 (mentions it)", and #6002 said "Fixes #5980")
- [x] `issue`: read present-tense claims ("I'm taking this one", "I am picking this up", "I'm on it") (2026-12-24: repowise#8219 was claimed two hours earlier with a plan and `search --check` listed it as free)
- [x] `issue` and `search --check`: an issue the maintainers say waits on other work ("start after #1298 and #1299 merge", "blocked by #12") is taken while any of those is open, with the words as a note (2026-12-24: RocketPy#1318 and #1319 were listed as free while #1299, which moves the code they touch, was still open)
- [x] `search`: tag issues in other repos of an owner that got a PR from us today, so one maintainer doesn't get several in a day (2026-12-24: brunnojob's patchscope, cifuse and devstart-lab all showed up after patchscope#42 shipped)
- [x] `oss add`: refuse a meta.json whose score is still empty, as `oss new` leaves it (2026-12-24: the first package started with `oss new` needed its score filled in by hand before `add`, and nothing said so)

## Setup

- [x] `oss init`: create a home with the templates, an empty ledger and `bin/oss`
- [x] `oss doctor`: check gh login and scopes, `claude` on PATH, a valid ledger, the skill installed
- [x] Linux: a systemd timer and a cron line next to the launchd example
- [x] Package for `pipx install` with an `oss` entry point
- [x] `oss ready <id>`: mark a draft PR ready for review once its CI is green (2026-12-19, F3-Nation asks the author to do it)
- [x] `oss doctor`: warn when the `bash` on PATH is older than 4 (2026-12-22: macOS bash 3.2 failed lacs-project/sysknife's changelog and DCO scripts on `mapfile` and `${var,,}`, which looked like red gates until bash 5 was installed)
- [x] `oss doctor`: warn on a blocklist line of interests.yaml that a reader would cut at ` #` or a YAML parser would reject, with the quoted fix (2026-12-23: a hand-written reason "cerro PR #8 ..." was read back as "cerro PR")

- [x] `oss new <owner/repo#N>`: write `meta.json`, the package folder and the branch before gate 1 (2026-12-23: every run rebuilt them by hand)
- [x] brake: a PR we closed ourselves doesn't trip it nor count in the merge rate; `sync` records who closed it (2026-12-25: closing vfox#1020 at the maintainer's request would have kept the brake on for another week, against RULES.md section 8)
- [x] `oss doctor`: warn when the GitHub primary email is public, since a maintainer's squash merge writes it on the commit (2026-12-25: LearningCircuit warned before squashing local-deep-research#11485)
- [x] `issue`: an issue a maintainer wrote for a named contributor ("@bob, here is the next one, as you asked", "I'll assign you") is reserved (2026-12-25: `search --check` listed Siddhant-K-code/agent-trace#931 as free)
- [x] `oss doctor`: end with "no problems, N warnings above" instead of "all good" when something warned (2026-12-25: "all good" under the public-email warning read as nothing left to do)
- [x] `oss suite`: name a failure that comes from the machine, not the change (Playwright's browsers not installed), with the fix (2026-12-25: neomjs/neo's component suite failed on a missing headless Chromium)
- [x] `oss doctor`: name the languages whose toolchain is not on PATH, and point at an installed one off PATH (2026-12-25: the run's shell had no ~/.cargo/bin, so rocketmq-rust's `cargo fmt --check` printed command not found)
- [x] `oss skip`: register a package that only `oss new` made straight as skipped, without the score `add` asks for (2026-12-25: apache/hudi-rs#1584 was taken mid-suite and needed a made-up score and `add` before it could be skipped)
- [x] `ship`: a follow-up puts pr.md back on the PR when the run edited it (2026-12-25: neomjs/neo#24932 bumped its `size-guard-growth:` line, which the repo's CI reads from the PR body, and the PR kept the old one)
- [x] `oss suite`: warn when a typecheck fails on a stale `dist/` of a package the diff doesn't touch (2026-12-23)
- [x] `sync`: a PR marked superseded whose maintainer left a comment after the other merge shows "maintainer asked" with the comment's first line, not just "superseded" (2026-12-24: EPSILON#40 sat two days flagged superseded while the maintainer was asking for a trimmed rebase)
- [x] `ship`: upload the screenshots a PR body links (`images/<file>` in the package) to a branch of their own on the fork (2026-12-26: ONEARMY/community-platform closes UI changes without screenshots, and gh can't attach files)
- [x] `search`: wait out GitHub's rate limit instead of dropping the call (2026-12-26: `search` and `search --fresh` side by side lost 11 searches to HTTP 403)
- [x] `sync`: flag a bot comment that says the PR will be closed for inactivity (2026-12-26: F3-Nation/f3-nation#2220 was a day from closing and sync skipped the notice as a bot report)
- [x] `ready --no-ci`: mark a draft ready when the repo starts an outside PR's CI only after that (2026-12-26: F3-Nation/f3-nation#2220 sat a week as a draft waiting for checks, and its bot was a day from closing it)
- [x] `search`: leave out Renovate's "Dependency Dashboard" and Snyk alerts (2026-12-26: 4 of the 20 topic results were one of them)
- [x] `issue`: a maintainer's last word that it's fixed ("Fixed in the `master` branch") takes the issue (2026-12-26: freescout#5937 waits open for the release and `issue` said free)
- [x] `sync`: flag a PR that conflicts with its base branch, and say so when it is already approved (2026-12-26: F3-Nation/f3-nation#2220 was approved and stuck on a conflict, and sync only showed the reviewer's comments)
- [x] `ack`: a second ack keeps the checks and requests the first one covers (2026-12-26: acking taiga-ui#15639 again with a better note dropped its known red E2E check, so the next `sync` would flag it)
- [x] `sync`: read the open PRs four at a time (2026-12-26: 10 open PRs took 14 s, one `gh` call after another, at the start of every run)
- [x] `notes`: keep what a run learned about working in a repo, and point to it from `sync` and `new` (2026-12-26: three runs in one day dug through old transcripts for how to start F3-Nation/f3-nation's test databases)
- [x] `sync`: name the files of a merge conflict, and the commits someone else pushed to the PR's branch (2026-12-26: F3-Nation/f3-nation#2220 conflicted for the third time that day, on the same line of coverage thresholds, and a maintainer had merged main into our branch in between)
- [x] `sync`: Qodo's review comments are a bot's (2026-12-26: F3-Nation/f3-nation#2220 asked for a follow-up over one, and they counted as a person's reply for the brake)
- [x] `suite`: a follow-up runs to the end, without rechecking the issue (2026-12-26: OpenGigantic/hachi#981's suite was stopped at 98% because three newer PRs mention its issue)
- [x] `sync`: ask again while GitHub works out whether a PR conflicts (2026-12-26: OpenGigantic/hachi#981 conflicted with main, and the first sync of the run showed only its failing checks)
- [x] `suite`, `baseline`, `reproduce`: tests get Ctrl+C even when a script starts them with `&` (2026-12-26: OpenGigantic/hachi's suite hung at 98% twice, on a test that sends itself a SIGINT)
- [x] `search --check`: read the issues and the repos' newest PRs four at a time (2026-12-27: a topic search took over five minutes, 73 issues one after another)
- [x] `search`: count the time a search took as part of the pause before the next one (2026-12-27: 66 searches of 1.4 s each waited 2.1 s more every time)
- [x] `policy`: a README line that describes an AI product is a product-mention, not a ban (2026-12-27: manifold-security/chicane's README came out with a ready-made blocklist command)
- [x] `new`: refuse an issue someone else took (2026-12-27: `issue` said chunkhound/chunkhound#803 was taken, and `new` in the same command line made the package anyway)
- [x] `suite`: a failure on a busy machine says how high the load went (2026-12-27: OpenGigantic/hachi#981's suite failed 3 tests next to two searches, and they passed alone)
- [x] `doctor`: warn when the disk is nearly full, with the number of clones in `work/` (2026-12-27: a run started builds with 3.8 GB free and 73 GB of old clones)
- [x] `policy`: a link to `CLAUDE.md` is not an AI restriction (2026-12-27: theBigGavin/marketingdashboard's PR template links its house rules next to "must not FAIL")
- [x] `status`: an interrupted package says which gates it recorded, whether a suite was cut off and what is wrong with its clone (2026-12-27: a reboot stopped a run mid-suite, and the next one read every file to learn what was left)
- [x] `sync`: ask GitHub which comment authors are apps, and drop a complaint an earlier sync took from one (2026-12-27: the ad under CodeScene's report on gopherium/gophenberg#851 says "AI-generated" and tripped the brake as two complaints)
- [x] `sync`: show the labels a person added to an open PR, with their description (2026-12-27: LearningCircuit/local-deep-research#11485 got `squash-email-pending`, a maintainer waiting on our answer, and sync said nothing)
- [x] `policy`: the Apache license header is not a CLA (2026-12-28: apache/iceberg-go only asks for DCO, and its header's "contributor license agreements" said to mark the package needs_cla)
- [x] `cleanup --builds`: list and delete cargo's build caches in the clones we are done with (2026-12-28: a run started with 2.3 GB free, and 43 GB were the target/ of four repos)
- [x] `issue`: an issue a maintainer offered to someone on another PR's thread is taken (2026-12-28: Siddhant-K-code/agent-trace#1017 read as free an hour after "it's yours if you want it" on the PR it came from)
- [x] `search`: ask for all the labels in one call (2026-12-28: 66 topic and 49 fresh searches, one per label, ran into the 30 calls a minute and took several minutes)
- [x] `ship`, `followup`, `issue`: refuse a new commit by user@machine.local (2026-12-28: theBigGavin/marketingdashboard#23 was open with one, from a clone where `user.email` was never set)
- [x] `sync`: show who approved an open PR (2026-12-28: four approved PRs looked like the ones nobody read, and every run asked GitHub for the reviews by hand)
- [x] `sync`: show the note of an ack next to its PR (2026-12-28: taiga-family/taiga-ui#15639's red check and the bot findings on gopherium/gophenberg#851 were read again by hand, though earlier runs had acked both)
- [x] `status`: count the finished entries instead of listing them, `--all` lists them (2026-12-28: 78 finished entries hid the 9 open PRs, and the output was cut in the middle)
- [x] `<command> --help`: print only that command's lines and run nothing (2026-12-28: `ack --help` looked for an entry called `--help`, and `sync --help` or `cleanup --help` would have run the command)
- [x] `sync`: say when someone else pushed to a PR's branch or rebased it (2026-12-28: the maintainer of gopherium/gophenberg#851 did both, and only their comment said so)
- [x] every command: save the ledger in one step and keep what another command saved meanwhile (2026-12-29: `today` crashed on half a `ledger.json` that `ack` was writing, and a long `sync` would have dropped the ack)
- [x] `policy`: catch "No AI-generated content is allowed in PR descriptions" and "reviewed by a human before being submitted" (2026-12-29: jfecher/ante's LLM policy came out as one line about very large PRs, and only reading the file showed the rest)
- [x] `suite`: name an encoder that ffmpeg lacks as setup (2026-12-29: fournarin/claymation's WebP test failed for it, and the only hint blamed a busy machine)
- [x] `cleanup`: keep a fork that holds the pictures of a PR (2026-12-29: `sync` deleted it minutes after fournarin/claymation#170 was merged, and the picture in the PR broke)
- [x] `reproduce`, `baseline`, `suite`: show a repeated line of the output once, with its count (2026-12-29: Ruby repeated one warning hundreds of times after the results of fluent/fluent-plugin-prometheus, and `gauntlet.md` got 12 copies of it instead of the test that failed)
- [x] `policy`: read the repo's agent skills about PRs, and catch "never run `gh pr create` without explicit approval" (2026-12-29: aws-powertools/powertools-lambda-typescript came out with no AI restriction, and its create-pr skill wants a person to approve every draft)
- [x] `baseline`: stop when the shell could not run the command (2026-12-29: the `|` of an unquoted test filter became a pipe, no test ran, and fluent/fluentd's `gauntlet.md` said the failures were pre-existing)
- [x] `baseline`: run `go test` in the clone with `-overlay` when the branch changed only .go files (2026-12-29: the worktree has another path, so Go compiled all of stackshy/cloudemu again, over 15 minutes for four tests)
- [x] `policy`: "DCO instead of a contributor license agreement" asks for no CLA (2026-12-29: corvus-gateway/corvus would have stayed `needs-cla`, waiting for a signature nobody asks for)
- [x] `policy`: read `AI-DECLARATION.md` (2026-12-29: the only file where corvus-gateway/corvus says how it takes AI-assisted PRs, and the run found it by listing the clone)
- [x] `reproduce`, `baseline`, `suite`: shorten a very long line of the output (2026-12-29: a failed `assert.match` put a whole source file of corvus-gateway/corvus in `gauntlet.md`, as one line)
- [x] `ship` of a follow-up: keep a PR body that someone else edited on GitHub (2026-12-30: an old `pr.md` replaced a paragraph the maintainer had added to fluent/fluent-plugin-prometheus#292)
- [x] `policy`: "wait for a maintainer to acknowledge before writing code" is claim-first (2026-12-30: apache/iceberg-go came out with only its DCO line)
- [x] `suite`: run parts separated by `:::` at the same time and record each one (2026-12-30: the checks and test shards of llmmanorg/llmman and martian56/redcell needed a script of their own, whose output hid the test that failed)
- [x] `policy`: "No trailers" in the commit rules bans the co-author line (2026-12-30: brekkylab/backlot came out with no AI restriction, and only reading its AGENTS.md showed it)
- [x] `policy`: read the pages CONTRIBUTING and AGENTS.md link to (2026-12-30: parthkhxndelwal/whats-rs bans naming the AI tool in docs/naming.md, and the repo came out with no AI restriction)
- [x] `issue`: "I can take this on" and "Thanks, I can do this" are claims (2026-12-30: griptape-ai/griptape#2527 and freescout-help-desk/freescout#6025 read as free)
- [x] `reproduce --followup`: put the fix back to what the open PR has (2026-12-30: the review fix of git-pkgs/forge#286 is in a file the PR adds, so against the base every test fails, and the run wrote a `go test -overlay` by hand)
- [x] `search --warm`: the repos that already merged us (2026-12-30: the two rings left one usable issue, and a script by hand over the ledger found fournarin/claymation#263 in seconds)
- [x] `search --warm`: print 8 lines per repo and count the rest (2026-12-30: h0x91b/dev-3.0 and wuisabel-gif/MemWhale filled the screen and hid the other 24 repos)
- [x] `baseline`: link the `node_modules` below the root too (2026-12-30: fournarin/claymation keeps three in skills/claymation, the test file could not load on the base, and `gauntlet.md` said the ffmpeg failure was pre-existing without testing it)
- [x] `today`: name the repos of ours whose default branch fails its CI (2026-12-30: 4d5a6f3 of this repo went red after the run that pushed it had finished, and the next one found it by chance)
- [x] `sync`: show the red checks a PR shares with its base branch (2026-12-30: fluent/fluentd#5892 had three red Windows jobs, `master` had the same three, and sync knew it but said nothing, so a run reported them as not investigated)
- [x] `policy`: a ban on the co-author trailer has to be about it (2026-12-31: three lines of F3-Nation/f3-nation about other things ended in "blocklist the repo", and it merges our PRs)
- [x] `suite`: warn when test parts side by side have no worker cap (2026-12-31: three vitest shards of prapaa-ai/agav took every core each, and three tests with short time limits failed)
- [x] `add`: take back a skipped package (2026-12-31: apache/iceberg-go#3062 was skipped while its claim waited, a maintainer assigned it to us, and the finished package was "already in the ledger")
- [x] `sync`: say when the issue of an interrupted package was taken (2026-12-31: a reboot stopped the run on vshulcz/deja-vu#7116, someone else opened a PR meanwhile, and `status` only said to finish the gauntlet)
- [x] `today`: a count per repo for the PRs in our own repos (2026-12-31: 54 of them hid the five opened elsewhere)
- [x] `ship` of a follow-up: update the PR body around the block a bot wrote in it (2026-12-31: CodeRabbit's summary kept the new `pr.md` of git-pkgs/forge#286 out, and joining the two by hand published the body without our text)
- [x] `add`, `followup`: refuse a package whose last suite failed (2026-12-31: the linter of apache/iceberg-go#3071 was gone from `/tmp`, that part ended with exit 127, and the run read only the parts that passed and published)
- [x] `sync`: show the commits other people added to a merged PR (2026-12-31: the maintainer of git-pkgs/forge#286 fixed a pagination bug in our branch, sync only said "merged", and the run found it with a query by hand)
- [x] `review`: what people wrote on a PR, the comments on the code included (2027-01-01: prapaa-ai/agav#1567 got a review with six of them, sync only named the reviewer, and the run read them with two API calls by hand)
- [x] `ship --yes`: print the gates and their results, not the test output (2027-01-01: the follow-up of prapaa-ai/agav#1567 printed 300 lines of old suite logs before the link)
- [x] `add`, `followup`: a baseline has to cover every test the last suite names as failed (2027-01-01: stackshy/cloudemu#2824 went out with three of its five failures compared, and its PR named only those)
- [x] `issue`, `search --check`: a comment that says the issue is done is a "maybe fixed" note (2027-01-02: brunnojob/reporelief#167 read as free under "This looks done already: #143 added")
- [x] `policy`: a PR template where the author "personally reviewed" every line of an AI-assisted PR needs a person (2027-01-02: SrivarsanK/Glide came out with only claim-first)
- [x] `issue`, `search --check`: an unticked "I can submit a PR" box is not an offer (2027-01-02: it hid every doc issue of mxsm/rocketmq-rust as offered by its own maintainer)
- [x] `issue`, `search --check`: "Could I take this?" and "happy to be assigned" are claims (2027-01-02: aws-samples/sample-collaborative-ai-dlc#1096 read as free under both)
- [x] `issue`, `search --check`: "the work goes on after #945 is merged" waits on #945 (2027-01-02: the report on OpenGigantic/hachi#956 said nothing about it)

## Tests

- [x] `ship` of a PR end to end with a fake git (fork, push, `gh pr create` arguments)
- [x] `ship` of a follow-up: push, comment, `followup.md` archived
- [x] `show` with a real temporary git repo
- [x] `tests/parallel.py`: the same tests, one process per class (2026-12-25: the serial suite took 79 s before every push)
- [x] `tests/parallel.py`: split the long classes in batches (2026-12-28: the last cores sat idle while `Sync` finished its 26 tests alone)
- [x] No test reads this machine's git config or makes up an identity (2026-12-30: a commit without one passed here and failed only in CI)
- [x] One fake `gh` and `git` for all tests, linked (2026-12-31: macOS checks each new executable on its first run, 0.25 s against 0.05 s, and every test wrote its own; four classes side by side went from 17 s to 11 s)

## Docs

- [x] `docs/gates.md`: each gate, what evidence it records, real examples of failures it caught
- [x] `docs/ledger.md`: the ledger schema and every status
- [x] FAQ: maintainers who don't want AI PRs, CLAs, repos without tests
