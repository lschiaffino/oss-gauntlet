# The six gates

Every package goes through the same six gates, up to four rounds. A gate that fails sends the
work back; a package still red after round 4 is dropped and the reason goes in the ledger.
Each gate writes one row to `contributions/<id>/gauntlet.md`: the gate, pass or fail, and the
evidence (commands and the tail of their output). `oss ship` refuses a package without that file.

## 1. Reproduce

**Passes when** the new test fails on the default branch and passes with the fix. For a
feature, the test exercises the new behavior.

**Evidence:** the test command run twice, with the fix files as on the base branch and with
them back, and the failure message from the first run. `oss reproduce <id> <fix files>... --
<test command>` does both runs, puts the fix back even when interrupted, and appends the
result to `gauntlet.md`. Name only the fix files: the new test has to stay in place.
A config-only fix (a `.gitignore` line, a tool setting) has no test to write: pass `--check`
with a command that proves it (ex. `git check-ignore -q path`), and `gauntlet.md` says it was
a check, not a test. Files the check leaves in the clone (ignored ones too) are removed after each run.
For a review change on an open PR, `--followup` puts the files back to what the PR already has
instead of the base branch.

**Caught:** a test that passes on the default branch proves nothing. A stronger form is a
mutation: on vshulcz/deja-vu#6801 the run removed the new empty-span filter, swapped an order
and added a newline to the export, and each change made a test fail.

## 2. Suite

**Passes when** the test command CI runs is green. The run reads `.github/workflows` and runs
each step in its own subshell, so a `cd` in one step can't break the next.

**Evidence:** the exact commands and the last lines of their output (counts of tests, skips).
Tests skipped because they also fail or hang on the default branch are listed with the reason,
and the PR says so.

**Caught:** argon-lab/argon#256 needed MongoDB with a replica set to run its API tests. The
run could not start it, so the gate stayed red and nothing shipped. A suite we can't run is a
fail, not a pass with a footnote.

## 3. Static

**Passes when** lint, typecheck and format checks are clean exactly as CI runs them, with no
new warnings. A repo with existing warnings is compared against the default branch: the
count must not grow.

**Evidence:** each command with its result, and the warning count next to the base's.

**Caught:** on vshulcz/deja-vu#6801, golangci-lint reported three `shadow` findings in the
new code. They were fixed before the cold review.

## 4. Minimal

**Passes when** `git diff --stat origin/<default>` holds only the files the change needs,
under the size budget (about 150 lines, 300 at most, tests included), with no unrelated
formatting and no lockfile churn.

**Evidence:** the diff stat, and when it helps, the files touched by similar merged PRs.

Right after this gate, `oss issue <id>` rechecks the issue. It exits 1 when someone else
took it while the build and the gates ran.

**Caught:** harehare/mq#3264. All six gates were green after a 1.5 h Rust build, but another
contributor had opened a PR meanwhile. The same happened on erkamyaman/rea-games#231 five
minutes before shipping. The recheck is cheap; finding out at `ship` costs the whole run.

## 5. Cold review

**Passes when** a fresh agent, given only the issue text, the diff and the repo path, answers
"yes" to "would you merge this as is?". It gets none of our reasoning, so it reads the change
the way a maintainer would.

**Evidence:** each round's verdict, every finding, and what was done about it (fixed, or why
not). A fix sends the package back through gates 1 to 4.

**Caught:** gopherium/gophenberg#387 took three rounds. Round 1: a theme with its own
`500.astro` would collide with the new route, a docs edit was not committed, and a claim in
the docs was false when the API is fully down. Round 2: a docs sentence was still overstated
and one error branch had no test. Round 3 said yes, and the PR was merged.

## 6. Policy

**Passes when** the repo's contributing rules are met: commit convention, changeset or
changelog entry, docs, sign-off, every section of the PR template. A CLA marks the package
`needs_cla` for a human to decide.

**Evidence:** the checklist from CONTRIBUTING and the PR template, item by item.

`oss policy <owner/name>` reads CONTRIBUTING, AI_POLICY, AGENTS.md, the PR template, the code
of conduct, the README and the org's `.github`, and flags rules against AI contributions or
co-author trailers. Those repos go to the blocklist with `oss blocklist add` before any work
starts, not at this gate.
