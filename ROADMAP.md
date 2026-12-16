# Roadmap

Each item is one change with its tests. Take them top to bottom unless a bug report says otherwise.

## Guard rails in code, not only in the prompt

- [ ] `oss ship` enforces the per-repo cooldown (21 days, configurable with `OSS_COOLDOWN_DAYS`), lifted when our last PR there was merged
- [ ] `oss ship` refuses a repo listed in `blocklist` (read `interests.yaml` without a YAML dependency, or accept `interests.json`)
- [ ] `oss sync` rechecks `ready` packages: issue closed, assigned or with a linked PR → `skipped` with the reason
- [ ] `oss ship` rechecks the issue right before publishing (still open, unassigned, no linked PR)
- [ ] `oss add` validates `meta.json` per type (`pr` needs branch, base, clone, title; `comment` needs issue and issue_url)

## Finding work

- [ ] `oss repos <owner/name>...`: one batched GraphQL query for stars, last push, license, archived, language
- [ ] `oss issue <owner/name#N>`: linked PRs from the timeline, open PRs mentioning it, claims in recent comments
- [ ] `oss policy <owner/name>`: fetch CONTRIBUTING, AI_POLICY, PR template and code of conduct, flag AI restrictions
- [ ] `oss search <topic>`: run the label searches from `interests.yaml` and print deduplicated candidates

## Reporting

- [ ] `oss stats`: shipped, merged, closed, skipped, merge rate, median time to merge
- [ ] `oss merged --markdown`: the table of merged PRs, ready for a profile README or a post
- [ ] `oss status --json`
- [ ] `oss today`: commits and PRs the GitHub user made today, from `contributionsCollection`

## Setup

- [ ] `oss init`: create a home with the templates, an empty ledger and `bin/oss`
- [ ] `oss doctor`: check gh login and scopes, `claude` on PATH, a valid ledger, the skill installed
- [ ] Linux: a systemd timer and a cron line next to the launchd example
- [ ] Package for `pipx install` with an `oss` entry point

## Tests

- [ ] `ship` of a PR end to end with a fake git (fork, push, `gh pr create` arguments)
- [ ] `ship` of a follow-up: push, comment, `followup.md` archived
- [ ] `show` with a real temporary git repo

## Docs

- [ ] `docs/gates.md`: each gate, what evidence it records, real examples of failures it caught
- [ ] `docs/ledger.md`: the ledger schema and every status
- [ ] FAQ: maintainers who don't want AI PRs, CLAs, repos without tests
