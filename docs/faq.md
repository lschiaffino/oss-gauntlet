# FAQ

Questions that came up in real runs, and what the gauntlet does about them.

## A maintainer doesn't want AI PRs. What happens?

The run never sends one. Before writing any code it runs `oss policy <owner/repo>`, which reads
CONTRIBUTING, AI_POLICY, AGENTS.md, the PR template, the code of conduct, the README and the
org's `.github` repo, and flags lines like these:

- `no-autonomous-ai`: AI work is fine only with a human in the loop. A scheduled run is
  autonomous, so this is a skip. (kubetail-org/kubetail, pyrefly-org/pyrefly)
- `ai-restriction`: AI or LLM contributions are banned or restricted, or agents may not open
  PRs. Skip. (beetbox/beets, p2r3/convert)
- `no-coauthor-trailer`: the repo bans `Co-Authored-By` lines for AI tools. The rules say every
  commit carries that trailer and every PR says it was made with Claude Code, so the two can't
  both hold. Skip, rather than hide the attribution. (elmohq/elmo, koharu-rs/koharu, Project-HAMi/HAMi)

Each of these goes in the `blocklist` in `interests.yaml` with the date and the reason
(`oss blocklist add owner/repo "reason"`), so later runs don't spend time on the same repo.
When the policy lives in the org's `.github` repo it covers every repo of that owner: add
`owner/*`. A flag is a prompt to read the line, not a verdict: an AGENTS.md that says "agents
must not edit dist/" is talking to the agent, not banning it. When in doubt, the rules say no.

If a repo closes one of our PRs without merging, it goes on the blocklist for 6 months
(`oss_gauntlet/template/RULES.md`), with no argument.

## The repo asks to claim the issue first

`oss policy` flags `claim-first` and `oss issue` notes it (`note claim first: ...`). The run
can't comment and wait for an answer within one run, so it moves on to the next candidate.
Someone else's claim ("I'm working on this", `/take`) in the last 30 days makes the issue
taken, and `oss ship` refuses to publish it.

## The repo needs a CLA

The package is built and gauntleted as usual, but `meta.json` gets `"needs_cla": true` and
the run leaves it `ready` instead of shipping. A CLA is a legal agreement in the owner's name,
so the owner signs it, not the run. Once signed, `oss ship <id>` publishes it and prints a
reminder to sign on the PR. Add the repo (or `owner/*`, when one CLA covers the org) to
`cla_signed` in interests.yaml: from then on `oss policy` says the CLA is already signed and
`oss add` clears `needs_cla`, so the next package there ships without waiting. A DCO is different: it only needs `git commit -s`, which the run
adds when CONTRIBUTING asks for it.

## The repo has no tests

Gate 1 still wants a test that fails without the change and passes with it. If the repo has
a test setup, the run adds the test there. If it has none at all, the run doesn't invent a
framework for the maintainer to adopt: the fix gets a reproduction (a command and its output
before and after) in `gauntlet.md` and in the PR body, and the PR says plainly that the repo
has no tests. For a change that can't fail a test, like a rename the maintainer asked for, the
test passes before and after and the gate records that it guards behavior, not a bug.

## The suite needs something we can't run

A database cluster, a cloud account, a phone, paid APIs or special hardware. Then gate 2 can't
pass, and a suite we can't run is a fail, not a pass with a footnote (argon-lab/argon#256
needed MongoDB with a replica set). The scoring gives these issues -3 so they rarely get picked.
Tests that also fail on the default branch are a different case: they're listed in
`gauntlet.md` with the reason and the PR says so.

## Someone opened a PR for the same issue while we worked

`oss issue <id>` checks the issue again (assignees, linked PRs, open PRs that mention it, new
claims), and `oss ship` runs the same check before publishing. If someone got there first, the
package is skipped with `oss skip <id> "reason"` and the ledger keeps the record.

## A CI check fails on a PR we opened

`oss sync` flags it. If the failure comes from our change, the run fixes it on the same branch
(no force-push), reruns the gauntlet and ships a follow-up. If it fails the same way on the
default branch, or comes from parts the PR doesn't touch, the report says so and nothing is
pushed.
